"""Character spec(s) -> web pack for the Three.js player (what-if-world skill and any Remotion/Three.js scene).

  blender -b --factory-startup -P cli/export_web.py -- OUT_DIR spec.json [spec2.json ...] [--subdiv 1] [--face 512]

For every spec writes OUT_DIR/<id>/:
  model.glb      bind pose ("rest"), armature + skin weights, the exact flat-look geometry (subdivision applied);
                 the ink outline is drawn by the player (inverted hull, width "outline_w" in char.json)
  char.json      materials (base colour, shadow tint, role, pattern), bone list, heights, outline colour
  face/<emo>.png, face/<emo>_blink.png, face/<emo>_talk.png   drawn face decals (same painter as the renders)
Nothing in the existing characters changes: this only reads what builder.build() makes.
"""
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import bpy  # noqa: E402

from charforge import builder, face as fc, style  # noqa: E402

# player emotions -> charforge expression (+ overrides)
EMOS = {
    "neutral": "neutral", "happy": "happy", "laugh": "laughing", "surprised": "surprised", "sad": "sad",
    "angry": "angry", "shy": "embarrassed", "smug": "smug", "worried": "nervous",
    "awe": {"preset": "surprised", "mouth": "open_smile", "mouth_w": 0.12, "fx": ["blush"]},
    "joy": "joy", "determined": "determined", "sleepy": "sleepy", "crying": "crying", "thinking": "thinking",
}
OPEN_MOUTH_HAPPY = ("happy", "laugh", "smug", "shy", "awe", "joy")


def _expr(e):
    return dict(fc.resolve_expression(e))


def faces(ident, out_dir, size):
    os.makedirs(out_dir, exist_ok=True)
    names = []
    for key, e in EMOS.items():
        base = _expr(e)
        variants = {"": base,
                    "_blink": dict(base, eyes="closed_calm" if base.get("eyes") not in ("happy", "closed_sad", "closed_calm") else base["eyes"]),
                    "_talk": dict(base, mouth="open_smile" if key in OPEN_MOUTH_HAPPY else "open_o",
                                  mouth_w=max(base.get("mouth_w", 0.1), 0.12 if key in OPEN_MOUTH_HAPPY else 0.07))}
        for suf, ex in variants.items():
            img = fc.draw_face(ident, ex)
            if size and img.size[0] != size:
                img = img.resize((size, size))
            img.save(os.path.join(out_dir, f"{key}{suf}.png"), optimize=True)
        names.append(key)
    return names


def export(spec_path, out_root, subdiv=1, face_size=512):
    spec = builder.load_spec(spec_path)
    cid = os.path.splitext(os.path.basename(spec_path))[0]
    spec["pose"] = "rest"
    spec["pose_fix"] = False
    spec["expression"] = "neutral"
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    ch = builder.build(spec, name=cid)
    out = os.path.join(out_root, cid)
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out)

    meshes = [o for o in ch.objects.values() if o.type == "MESH"]
    for o in meshes:
        for m in o.modifiers:
            if m.type == "SUBSURF":
                m.levels = subdiv
        ol = [m for m in o.modifiers if m.type == "SOLIDIFY" and m.name == "Outline"]
        if not ol:
            o["cf_no_ink"] = 1             # e.g. glasses in the flat look: the dark frame is the line itself
        for m in ol:
            o.modifiers.remove(m)          # the player draws the same inverted-hull ink itself (half the file size)
    # materials -> extras
    mats = {}
    for o in meshes:
        for slot in o.material_slots:
            m = slot.material
            if m is None or m.name in mats:
                continue
            if "cf_spec" in m:
                mats[m.name] = json.loads(m["cf_spec"])
            elif m.name.startswith("CF_Outline"):
                mats[m.name] = {"role": "ink"}
            else:
                mats[m.name] = {"role": "ink_line", "color": list(style.color(style.OUTLINE))}

    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes + [ch.rig]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = ch.rig
    glb = os.path.join(out, "model.glb")
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True,
                              export_skins=True, export_animations=False, export_yup=True, export_texcoords=True,
                              export_normals=True, export_materials="EXPORT", export_image_format="NONE",
                              export_extras=True, export_def_bones=False, export_morph=False)
    mn, mx = ch.bbox()
    j = ch.body.j
    info = {
        "id": cid, "name": spec.get("name", cid), "spec": os.path.basename(spec_path),
        "height": float(mx[2] - mn[2]), "top": float(mx[2]), "floor": float(mn[2]), "H": float(ch.body.H),
        "head_center": [float(v) for v in j["head"]], "head_r": float(ch.body.d["head_r"]),
        "hip_z": float(j["hips"][2]),
        "outline": style.look("outline_col") or style.OUTLINE,
        "outline_w": float(ch.body.d["outline"]),
        "light_dir": list(style.look("light_dir")), "gloss_dir": list(style.look("gloss_dir")),
        "look": {k: style.look(k) for k in ("shade_thr", "shade_thr_skin", "shade_soft", "shadow_val", "shadow_sat",
                                           "shadow_tint_k", "gloss", "gloss_band", "gloss_soft", "gloss_white")},
        "materials": mats,
        "faces": faces(ch.meta["identity"], os.path.join(out, "face"), face_size),
        "face_material": next((n for n, m in mats.items() if (m.get("pattern") or {}).get("type") == "image" or m.get("role") == "face"), None),
    }
    with open(os.path.join(out, "char.json"), "w") as f:
        json.dump(info, f, indent=1)
    print(f"[export_web] {cid}: {os.path.getsize(glb) / 1e6:.2f} MB, height {info['height']:.3f}")
    return out


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    subdiv, face = 1, 512
    if "--subdiv" in argv:
        i = argv.index("--subdiv"); subdiv = int(argv[i + 1]); del argv[i:i + 2]
    if "--face" in argv:
        i = argv.index("--face"); face = int(argv[i + 1]); del argv[i:i + 2]
    out_root, specs = argv[0], argv[1:]
    style.set_look("flat")
    os.makedirs(out_root, exist_ok=True)
    index = []
    for sp in specs:
        export(sp, out_root, subdiv, face)
        index.append(os.path.splitext(os.path.basename(sp))[0])
    idx_path = os.path.join(out_root, "index.json")
    old = json.load(open(idx_path)) if os.path.exists(idx_path) else []
    json.dump(sorted(set(old) | set(index)), open(idx_path, "w"), indent=1)


if __name__ == "__main__":
    main()
