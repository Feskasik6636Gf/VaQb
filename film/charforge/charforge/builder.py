"""Character spec (JSON) -> rigged, shaded Blender character."""
from __future__ import annotations

import copy
import json
import os
import tempfile

import bpy
import numpy as np

from . import accessories as acc
from . import body as bd
from . import clothing as cl
from . import face as fc
from . import hair as hr
from . import poses as ps
from . import shading as sh
from . import skeleton as sk
from . import style
from .blender_io import mesh_object
from .geom import orient_outward

DEFAULT_SPEC = {
    "name": "Character",
    "seed": 1,
    "body": {"build": "average"},
    "skin": "porcelain",
    "face": {},
    "expression": None,
    "hair": {"style": "messy", "color": "chestnut"},
    "outfit": {
        "top": {"type": "tshirt", "color": "blue"},
        "outer": None,
        "bottom": {"type": "pants", "color": "charcoal"},
        "shoes": {"type": "sneaker", "color": "white", "accent": "blue"},
    },
    "accessories": [],
    "pose": "idle",
}


def merge(a, b):
    out = copy.deepcopy(a)
    for k, v in (b or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


class Character:
    def __init__(self, spec, body, rig, objects, collection, meta):
        self.spec, self.body, self.rig, self.objects, self.collection, self.meta = spec, body, rig, objects, collection, meta

    def bbox(self, posed=True):
        dg = bpy.context.evaluated_depsgraph_get()
        mins, maxs = [], []
        for o in self.objects.values():
            if o.type != "MESH":
                continue
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            co = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3)
            M = np.array(o.matrix_world)
            co = co @ M[:3, :3].T + M[:3, 3]
            mins.append(co.min(0)); maxs.append(co.max(0))
            ev.to_mesh_clear()
        return np.min(mins, 0), np.max(maxs, 0)


class MaterialBank:
    def __init__(self, prefix):
        self.prefix = prefix
        self.cache = {}

    def get(self, spec):
        """spec: ('ink',..) | (rgb, pattern|None, shadow_tint|None) | ('face', rgb, image)"""
        if spec[0] == "ink":
            return sh.ink_material()
        key = repr(spec)
        if key in self.cache:
            return self.cache[key]
        col, pat, tint = spec
        fn = None
        if pat:
            t = pat["type"]
            if t == "stripes":
                fn = sh.stripes_fn(col, pat["color2"], pat.get("freq", 7), pat.get("width", 0.5))
            elif t == "strands":
                k = pat.get("strokes", style.look("strands"))
                dark = pat["dark"] if k is None else tuple(c + (d - c) * k for c, d in zip(col, pat["dark"]))
                fn = sh.strand_fn(col, dark, density=pat.get("density", 9.0), seed=pat.get("seed", 0.0))
            elif t == "ribs":
                fn = sh.ribs_fn(col, tuple(c * pat.get("dark", 0.8) for c in col), count=pat.get("count", 36.0),
                                axis=pat.get("axis", "X"))
            elif t == "image":
                fn = sh.image_over_fn(col, pat["image"])
        ptype = pat["type"] if pat else None
        role = {"image": "face", "strands": "hair"}.get(ptype, "skin" if tint is not None else "cloth")
        m = sh.toon(f"{self.prefix}_{len(self.cache)}", col, shadow_tint=tint, base_socket_fn=fn, role=role)
        m["cf_spec"] = json.dumps({"color": list(col[:3]), "tint": list(tint) if tint else None, "role": role,
                                   "pattern": {k: (list(v) if isinstance(v, tuple) else v) for k, v in (pat or {}).items()
                                               if k != "image"} or None})
        self.cache[key] = m
        return m


def build(spec_in: dict, location=(0, 0, 0), name=None, workdir=None) -> Character:
    spec = merge(DEFAULT_SPEC, spec_in)
    name = name or spec.get("name", "Character")
    workdir = workdir or tempfile.mkdtemp(prefix="cf_")
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    body_spec = dict(spec["body"])
    if spec["outfit"].get("outer") and spec["outfit"]["outer"].get("type") != "vest":
        body_spec.setdefault("sleeve_allow", 1.16 + 0.12 + 0.028 / max(style.PROPORTIONS["arm_r"][0], 1e-3) * 0.5)
    b = sk.make_body(body_spec)
    H = b.H
    rig = sk.build_armature(b, name=f"{name}_rig")
    bpy.context.scene.collection.objects.unlink(rig)
    coll.objects.link(rig)
    mb = MaterialBank(name)
    ol = b.d["outline"]
    objs = {}
    seed = int(spec.get("seed", 1))

    def add(part_name, md, mats, outline=True, thicken=0.0, ink_range=(0.62, 1.0)):
        materials = [mb.get(m) for m in mats]
        ink_range = style.look("ink_range") or ink_range
        o = mesh_object(md, f"{name}_{part_name}", materials, rig, ol if outline else 0.0, thicken=thicken,
                        ink_seed=seed * 31 + len(objs), collection=coll, ink_range=ink_range, tag=part_name)
        objs[part_name] = o
        return o

    skin = style.color(spec.get("skin", "porcelain"))
    skin_spec = (skin, None, (0.80, 0.80, 0.92))
    pose = ps.resolve_pose(spec.get("pose", "idle"))
    expr_name = spec.get("expression") or pose.get("expression", "neutral")
    expr = fc.resolve_expression(expr_name)

    # ---- head & face ----
    ident = dict(spec.get("face", {}))
    ident.setdefault("hair_color", style.HAIR_COLORS.get(spec["hair"].get("color", "chestnut"),
                                                         spec["hair"].get("color", "#5E3B28")))
    img = fc.draw_face(ident, expr)
    path = os.path.join(workdir, f"{name}_face.png")
    img.save(path)
    bimg = bpy.data.images.load(path, check_existing=False)
    bimg.alpha_mode = "STRAIGHT"
    add("head", bd.head(b), [(skin, {"type": "image", "image": bimg}, (0.80, 0.80, 0.92))])
    add("neck", bd.neck(b), [skin_spec])

    out = spec["outfit"]
    top, outer, bottom, shoes = out.get("top"), out.get("outer"), out.get("bottom"), out.get("shoes")

    # ---- tops ----
    sleeve_cover = 0.0
    shell = cl.Shell(b)
    top_info = None
    if top:
        tspec = dict(top)
        if outer and outer.get("type") not in ("vest",):
            tspec["sleeves"] = 0.0           # hidden under the outer layer's sleeves
            tspec["cuffs"] = False
        parts, top_info = cl.top_garment(b, tspec, layer=0)
        for p in parts:
            add("top", p["md"], p["mats"], thicken=p["thicken"])
        sleeve_cover = max(sleeve_cover, top_info["sleeve_len"]) if not outer else sleeve_cover
        shell = top_info["shell"]
        if outer and outer.get("type") == "vest":
            sleeve_cover = top_info["sleeve_len"]
    else:
        add("torso", bd.bare_torso(b), [skin_spec])
    if outer:
        parts, oinfo = cl.top_garment(b, outer, layer=1)
        for p in parts:
            add("outer", p["md"], p["mats"], thicken=p["thicken"])
        if outer.get("type") != "vest":
            sleeve_cover = max(sleeve_cover, oinfo["sleeve_len"], top_info["sleeve_len"] if top_info else 0)
        shell_outer = oinfo["shell"]
    else:
        shell_outer = shell

    # ---- arms / hands ----
    hands = pose.get("hands", ("relaxed", "relaxed"))
    for i, side in enumerate(("L", "R")):
        if sleeve_cover < 0.97:
            add(f"arm.{side}", bd.bare_arm(b, side, t0=max(0.0, sleeve_cover - 0.10)), [skin_spec])
        add(f"hand.{side}", bd.hand(b, side, hands[i], 0, 1), [skin_spec, ("ink", None, None)])

    # ---- bottoms / legs ----
    bare_from = 0.0
    if bottom:
        parts, binfo = cl.bottom_garment(b, bottom, shell.hem, shell)
        for p in parts:
            add(p["name"], p["md"], p["mats"], thicken=p["thicken"])
        bare_from = binfo.get("bare_leg_from", 2.0)
    for side in ("L", "R"):
        if bare_from < 1.0:
            add(f"leg.{side}", bd.bare_leg(b, side, t0=max(0.0, bare_from)), [skin_spec])

    # ---- shoes ----
    if shoes:
        sc = style.color(shoes.get("color", "white"))
        so = style.color(shoes.get("sole", "white" if shoes.get("color") != "white" else "grey"))
        acc_c = style.color(shoes.get("accent", "blue"))
        kind = shoes.get("type", "sneaker")
        stripe = {"type": "stripes", "color2": acc_c, "freq": 1.0, "width": 0.62} if False else None
        for side in ("L", "R"):
            add(f"shoe.{side}", bd.shoe(b, side, kind, 0, 1, 2), [(sc, None, None), (so, None, None), ("ink", None, None)])

    # ---- headwear (affects hair) ----
    hat = None
    hair_spec = spec.get("hair") or {"style": "bald"}
    hat_spec = next((a for a in spec.get("accessories", []) if a.get("type") in ("beanie", "cap")), None)
    if hat_spec:
        hc = style.color(hat_spec.get("color", "red"))
        if hat_spec["type"] == "beanie":
            hm, hat, meta = acc.beanie(b, hat_spec, hair_spec.get("volume", 1.0), hair_spec.get("style", "bald"))
            add("hat", hm, [(hc, {"type": "ribs", "dark": 0.84, "count": 40.0, "axis": "X"}, None)])
        else:
            hm, hat, meta = acc.ball_cap(b, hat_spec, hair_style=hair_spec.get("style", "bald"))
            add("hat", hm, [(hc, None, None), (style.color(hat_spec.get("color2", hat_spec.get("color", "red"))), None, None)])

    # ---- hair ----
    hair_md = None
    if hair_spec.get("style", "bald") != "bald":
        hspec = dict(hair_spec)
        hspec.setdefault("seed", seed)
        has_bag = any(a.get("type") == "backpack" for a in spec.get("accessories", []))
        # a folded hood sits right behind the nape: keep the back hairline above it so a nod back
        # (singing, cheering) never pushes hair into the hood roll
        outfit = spec.get("outfit", {})
        if any((g or {}).get("type") == "hoodie" and (g or {}).get("hood", True)
               for g in (outfit.get("top"), outfit.get("outer"))):
            hspec.setdefault("nape", -50)
        hair_md, hf = hr.build_hair(b, hspec, hat=hat, shell=shell_outer,
                                    back_clear=(0.34 * H if has_bag else None))
        if hair_md is not None:
            hcol = style.color(hair_spec.get("color", "chestnut"))
            dark = style.shade_variant(hcol, dv=-0.38, ds=0.1)
            tie = style.color(hair_spec.get("tie_color", "red"))
            hpat = {"type": "strands", "dark": dark, "density": hair_spec.get("stroke_density", 3.2), "seed": seed * 0.37}
            if "strokes" in hair_spec:            # how strongly the drawn strand lines show (0..1)
                hpat["strokes"] = float(hair_spec["strokes"])
            add("hair", hair_md, [(hcol, hpat, None),
                                  (tie, None, None)])

    # ---- other accessories ----
    for a in spec.get("accessories", []):
        t = a.get("type")
        c = style.color(a.get("color", "black"))
        c2 = style.color(a.get("color2", "white"))
        if t in ("beanie", "cap"):
            continue
        if t == "glasses":
            add("glasses", acc.glasses(b, ident, a), [(c, None, None)], ink_range=(0.8, 1.0),
                outline=not style.look("flat"))   # flat look: the dark frame is the line itself
        elif t == "headphones":
            add("headphones", acc.headphones(b, a, hair_md, around_neck=a.get("around_neck", False)), [(c, None, None)])
        elif t == "hair_clip":
            m = acc.hair_clip(b, hair_md, side=a.get("side", 1))
            if m is not None:
                add("hair_clip", m, [(c, None, None)])
        elif t == "watch":
            side = a.get("side", "L")
            r = b.d["arm_r"] * (1.16 if sleeve_cover > 0.9 else 1.0)
            if sleeve_cover > 0.9:
                r = b.d["arm_r"] * 1.16 + 0.035 * H
            add("watch", acc.watch(b, side, r), [(c, None, None), (c2, None, None)])
        elif t == "backpack":
            add("backpack", acc.backpack(b, shell_outer, a), [(c, None, None), (c2, None, None)])
        elif t == "scarf":
            add("scarf", acc.scarf(b, shell_outer, a), [(c, {"type": "stripes", "color2": c2, "freq": 6, "width": 0.5} if a.get("striped") else None, None)])
        elif t == "necklace":
            add("necklace", acc.necklace(b, shell_outer, a), [(c, None, None)], ink_range=(0.7, 1.0))

    # ---- prop ----
    prop = spec.get("prop") or pose.get("prop")
    if prop:
        kind, side = (prop["type"], prop.get("hand", "R")) if isinstance(prop, dict) else prop
        pc = style.color((prop.get("color") if isinstance(prop, dict) else None) or ("black" if kind in ("phone", "mic") else "red"))
        add(f"prop_{kind}", acc.prop(b, kind, side), [(pc, None, None), (style.color("grey"), None, None)])

    # ---- pose ----
    bones = dict(pose.get("bones", {}))
    if pose.get("ik"):
        from . import ik as ikm
        for side, cfg in pose["ik"].items():
            tgt = ikm.landmark(b, shell_outer, cfg["target"], side) + np.asarray(cfg.get("offset", [0, 0, 0])) * \
                np.array([1 if side == "L" else -1, 1, 1]) * H
            bones.update(ikm.solve_arm(b, side, tgt, cfg.get("pole", [1 if side == "L" else -1, 0.5, -0.5])))
    if bones.get("root_loc") == "sit":
        bones["root_loc"] = [0, 0, -b.d["leg_len"] * 0.5 + 0.02 * H]
    sk.apply_pose(rig, bones)
    # ground snap: the lowest shoe sole rests exactly on the floor (z = 0)
    shoes_o = [o for k, o in objs.items() if k.startswith("shoe.")]
    if shoes_o and spec.get("ground_snap", True):
        ch_tmp = Character(spec, b, rig, {k: o for k, o in objs.items() if k.startswith("shoe.")}, coll, {})
        # thick-ink looks: measure the sole itself, not the outline hull under it
        hide = [o.modifiers["Outline"] for o in shoes_o if "Outline" in o.modifiers] \
            if spec.get("snap_ignore_outline", bool(style.look("flat"))) else []
        for m in hide:
            m.show_viewport = False
        bpy.context.view_layer.update()
        mn, _ = ch_tmp.bbox()
        for m in hide:
            m.show_viewport = True
        rl = list(bones.get("root_loc", [0, 0, 0]))
        rl[2] -= float(mn[2])
        bones["root_loc"] = rl
        sk.apply_pose(rig, bones)
    rig.location = location
    meta = {"expression": expr_name, "pose": spec.get("pose"), "workdir": workdir, "materials": mb.cache,
            "mat_specs": {m.name: k for k, m in mb.cache.items()},
            "face_image": bimg, "face_path": path, "identity": ident}
    ch = Character(spec, b, rig, objs, coll, meta)
    if spec.get("pose_fix", True):
        from . import collide
        meta["hair_pose_fix"] = collide.resolve_hair(ch, pose_name=str(spec.get("pose")))
        # neck-worn pieces: a nodding head pushes them down / forward instead of sinking into them
        for k in ("headphones", "scarf"):
            if k in objs and objs[k].vertex_groups.get("head") is None:
                meta[f"{k}_pose_fix"] = collide.resolve(ch, k, ["head"], margin_h=0.008,
                                                        pose_name=str(spec.get("pose")))
    if style.look("ao_distance_h") and spec.get("contact_shading", True):
        # v2 look: bake soft contact shading (after posing and pose fixes) into a vertex attribute
        from . import ao
        meta["ao_seconds"] = ao.bake_contact(ch)
    return ch


def set_expression(ch: Character, expression):
    """Swap the face decal in place (no rebuild): preset name or {preset, ...overrides}."""
    img = fc.draw_face(ch.meta["identity"], fc.resolve_expression(expression))
    old = ch.meta["face_image"]
    base, ext = os.path.splitext(ch.meta["face_path"])
    ch.meta["_face_n"] = ch.meta.get("_face_n", 0) + 1
    path = f"{base}_{ch.meta['_face_n']}{ext}"
    img.save(path)
    new = bpy.data.images.load(path, check_existing=False)
    new.alpha_mode = old.alpha_mode
    # renderers cache image pixels: point every texture node at a fresh datablock
    for mat in bpy.data.materials:
        if mat.use_nodes:
            for n in mat.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image == old:
                    n.image = new
    bpy.data.images.remove(old)
    if ch.meta.get("_face_tmp") and os.path.exists(ch.meta["_face_tmp"]):
        os.remove(ch.meta["_face_tmp"])
    ch.meta["_face_tmp"] = path
    ch.meta["face_image"] = new
    ch.meta["expression"] = expression


def load_spec(path):
    with open(path) as f:
        return json.load(f)
