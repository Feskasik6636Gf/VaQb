"""Bake a built location into one GLB with a single light-baked texture atlas (Cycles GI, soft shadows, AO).

Steps: apply modifiers -> drop faces outside the room -> lightmap UVs (area-proportional, ceiling at lower density)
-> Cycles COMBINED bake (no glossy: view-independent) into a float atlas -> OIDN denoise -> filmic tone map -> JPEG
-> one mesh, one unlit-ready material -> model.glb + world.json (sun, windows, seats ... for the Three.js player).
"""
import json
import math
import os
import time

import bmesh
import bpy
import numpy as np
from mathutils import Vector

from . import kit as K

LOW_DENSITY = {"ceiling": 0.3, "lamp": 0.5}


def _select(objs, active=None):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active or (objs[0] if objs else None)


def statics():
    return [o for o in bpy.context.scene.objects if o.type in ("MESH", "CURVE") and o.get("wf_tag", "static") == "static"]


def prepare(info):
    objs = statics()
    _select(objs)
    bpy.ops.object.convert(target="MESH")            # applies bevels, curves -> meshes
    objs = statics()
    x0, y0, z0, x1, y1, z1 = info["bounds"]
    corners = [Vector(K.P(x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    lo = Vector([min(c[i] for c in corners) for i in range(3)])
    hi = Vector([max(c[i] for c in corners) for i in range(3)])
    tol = 0.06
    n_del = 0
    for o in objs:
        me = o.data
        bm = bmesh.new()
        bm.from_mesh(me)
        M = o.matrix_world
        dead = []
        for f in bm.faces:
            c = M @ f.calc_center_median()
            if any(c[i] < lo[i] - tol or c[i] > hi[i] + tol for i in range(3)):
                dead.append(f)
        if dead:
            bmesh.ops.delete(bm, geom=dead, context="FACES")
            n_del += len(dead)
        bm.to_mesh(me)
        bm.free()
        if "lm" not in me.uv_layers:
            me.uv_layers.new(name="lm")
        if "UVMap" not in me.uv_layers:
            me.uv_layers.new(name="UVMap")
        me.uv_layers.active = me.uv_layers["lm"]
        me.uv_layers["UVMap"].active_render = True
    objs = [o for o in objs if len(o.data.polygons)]
    K.stamp_object_coords(objs)
    dens = {**LOW_DENSITY, **info.get("low_density", {})}     # per-room: e.g. {"ground": 0.5, "house": 0.6}
    for o in objs:
        me = o.data
        at = me.attributes.new("wf_dens", "FLOAT", "FACE")
        base = o.name.rsplit("_", 1)[0]
        k = next((v for kk, v in dens.items() if base == kk or base.startswith(kk + "_")), 1.0)   # "house" covers house_win ...
        at.data.foreach_set("value", [k] * len(me.polygons))
    print(f"[bake] {len(objs)} objects, removed {n_del} outside faces")
    _select(objs)
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = info["name"]
    o.data.uv_layers.active = o.data.uv_layers["lm"]
    o.data.uv_layers["UVMap"].active_render = True
    return [o]


def lightmap_uv(objs, margin=0.0025):
    _select(objs)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=margin, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    # lower texel density where it matters less (ceiling, lamps, wall behind the camera)
    for o in objs:
        me = o.data
        dens = [1.0] * len(me.polygons)
        me.attributes["wf_dens"].data.foreach_get("value", dens)
        uv = me.uv_layers["lm"].data
        for p, k in zip(me.polygons, dens):
            if k != 1.0:
                for li in p.loop_indices:
                    uv[li].uv = uv[li].uv * k
    _select(objs)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, margin_method="FRACTION", margin=margin, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")


def bake(objs, size, samples, out_dir):
    sc = bpy.context.scene
    sc.cycles.samples = samples
    sc.cycles.use_denoising = False
    img = bpy.data.images.new("lightmap", size, size, alpha=False, float_buffer=True)
    for m in {s.material for o in objs for s in o.material_slots if s.material}:
        nt = m.node_tree
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = img
        n.name = "wf_bake"
        for x in nt.nodes:
            x.select = False
        n.select = True
        nt.nodes.active = n
    b = sc.render.bake
    b.use_pass_direct = b.use_pass_indirect = True
    b.use_pass_diffuse = b.use_pass_emit = b.use_pass_transmission = True
    b.use_pass_glossy = False
    b.margin = 6
    b.margin_type = "EXTEND"
    b.use_clear = True
    _select(objs)
    t = time.time()
    bpy.ops.object.bake(type="COMBINED")
    print(f"[bake] {size}px x {samples}spp: {time.time() - t:.0f}s")
    raw = os.path.join(out_dir, "lightmap_raw.exr")
    img.filepath_raw = raw
    img.file_format = "OPEN_EXR"
    img.save()
    return img, raw


def denoise(raw, size):
    sc = bpy.data.scenes.new("denoise")
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    sc.render.engine = "BLENDER_WORKBENCH"
    cam = bpy.data.objects.new("dn_cam", bpy.data.cameras.new("dn_cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.use_nodes = True
    nt = sc.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    a = nt.nodes.new("CompositorNodeImage")
    a.image = bpy.data.images.load(raw, check_existing=False)
    d = nt.nodes.new("CompositorNodeDenoise")
    d.use_hdr = True
    c = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(a.outputs["Image"], d.inputs["Image"])
    nt.links.new(d.outputs["Image"], c.inputs["Image"])
    sc.render.image_settings.file_format = "OPEN_EXR"
    sc.render.image_settings.color_depth = "32"
    out = raw.replace("_raw.exr", "_dn.exr")
    sc.render.filepath = out
    sc.render.use_compositing = True
    t = time.time()
    bpy.ops.render.render(write_still=True, scene=sc.name)
    print(f"[bake] denoise {time.time() - t:.0f}s")
    return out


CLIP_MAX = 0.03      # max share of near-white texels in a lightmap (see tools/world_grade.py for the in-film check)


def _tm(c, contrast, sat):
    a, b_, c2, d, e = 2.51, 0.03, 2.43, 0.59, 0.14
    t = np.clip((c * (a * c + b_)) / (c * (c2 * c + d) + e), 0, 1)
    lum = (t * [0.2126, 0.7152, 0.0722]).sum(-1, keepdims=True)
    t = np.clip(lum + (t - lum) * sat, 0, 1)
    t = np.clip(0.5 + (t - 0.5) * contrast, 0, 1)
    return np.where(t <= 0.0031308, 12.92 * t, 1.055 * np.power(t, 1 / 2.4) - 0.055)


def tonemap(exr, out_jpg, exposure=0.0, contrast=1.0, sat=1.0, size_out=None, target_med=None):
    """target_med: auto exposure — the median texel brightness (sRGB) of the time of day (moods.py "lightmap_med").
    A bright room is darkened and a moonlit one lifted to its level, so the film starts near its target."""
    from PIL import Image
    im = bpy.data.images.load(exr, check_existing=False)
    w, h = im.size
    px = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(px)
    base = px.reshape(h, w, 4)[::-1, :, :3]
    used = (base.sum(-1) > 1e-4)                  # only real texels (not the empty atlas gaps)
    if target_med and used.any():
        sub, su = base[::4, ::4], used[::4, ::4]
        lo, hi = -4.0, 4.0
        for _ in range(18):
            mid = (lo + hi) / 2
            m = float(np.median((_tm(sub[su] * 2.0 ** mid, contrast, sat) * [0.2126, 0.7152, 0.0722]).sum(-1)))
            lo, hi = (mid, hi) if m < target_med else (lo, mid)
        print(f"[bake] auto exposure: median {target_med:.2f} -> exposure {mid:+.2f} (room file said {exposure:+.2f})")
        exposure = mid
    for _ in range(8):
        srgb = _tm(base * (2.0 ** exposure), contrast, sat)     # filmic (ACES fitted) — soft highlights, never pure white
        # clip guard: a washed-out lightmap (too many near-white texels) loses colour in the film — darken until it fits
        hot = float(((srgb * [0.2126, 0.7152, 0.0722]).sum(-1) > 0.92)[used].mean()) if used.any() else 0.0
        if hot <= CLIP_MAX:
            break
        print(f"[bake] clip guard: {hot * 100:.1f}% texels near white at exposure {exposure:+.2f} -> {exposure - 0.15:+.2f}")
        exposure -= 0.15
    tonemap.used = exposure
    img = Image.fromarray((srgb * 255 + 0.5).astype(np.uint8))
    if size_out and size_out != w:
        img = img.resize((size_out, size_out), Image.LANCZOS)
    img.save(out_jpg, quality=90, optimize=True)
    return out_jpg


def export(objs, jpg, out_dir, info):
    o = objs[0]
    me = o.data
    for a in [a for a in me.attributes if a.name.startswith("wf_")]:
        me.attributes.remove(a)
    for uvl in [u for u in me.uv_layers if u.name != "lm"]:
        me.uv_layers.remove(uvl)
    me.materials.clear()
    import shutil
    shutil.copy(jpg, os.path.join(out_dir, "lightmap.jpg"))
    _select([o])
    glb = os.path.join(out_dir, "model.glb")
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                              export_texcoords=True, export_normals=False, export_materials="NONE", export_extras=False)
    with open(os.path.join(out_dir, "world.json"), "w") as f:
        json.dump(info, f, indent=1)
    print(f"[bake] {glb}: {os.path.getsize(glb) / 1e6:.2f} MB, {len(me.polygons)} faces")
    return glb
