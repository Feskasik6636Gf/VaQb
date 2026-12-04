"""worldforge kit: rounded props and soft materials for the 'competitor' world look.

All public functions take SKILL coordinates (x right, y up, z toward the camera; floor y=0, metres)
and convert to Blender (x, -z, y). glTF export (+Y up) maps them back exactly.
Every mesh is a static part of the location: bake.py joins them, bakes light into one atlas and exports a GLB.
"""
import math
import os

import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
_mats = {}
_n = [0]


def P(x, y, z):
    return Vector((x, -z, y))


def S(sx, sy, sz):
    return Vector((sx, sz, sy))


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c) + (1.0,)


def reset():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.lights, bpy.data.curves, bpy.data.cameras):
        for d in list(coll):
            coll.remove(d)
    _mats.clear()


def _link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


# ---------------- materials ----------------
def _objco(nt):
    """Object-space coordinates that survive joining: stamped per vertex as attribute 'wf_obj' (stamp_object_coords)."""
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_type = "GEOMETRY"
    a.attribute_name = "wf_obj"
    return a


def stamp_object_coords(objs):
    for o in objs:
        me = o.data
        if me is None or not hasattr(me, "vertices"):
            continue
        at = me.attributes.get("wf_obj") or me.attributes.new("wf_obj", "FLOAT_VECTOR", "POINT")
        co = [0.0] * (3 * len(me.vertices))
        me.vertices.foreach_get("co", co)
        at.data.foreach_set("vector", co)


def _node_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    return m, nt, b


def mat(color, rough=0.62, metal=0.0, name=None, var=0.0, var_scale=6.0, emit=0.0):
    """Plain painted/plastic/wood material. var>0 adds a soft low-frequency colour variation (dirt, paint)."""
    key = (color, rough, metal, var, var_scale, emit, name)
    if key in _mats:
        return _mats[key]
    m, nt, b = _node_mat(name or f"m_{color.strip('#')}")
    c = srgb(color)
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = c
        b.inputs["Emission Strength"].default_value = emit
    if var:
        tc = _objco(nt)
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = var_scale
        nz.inputs["Detail"].default_value = 3
        nt.links.new(tc.outputs["Vector"], nz.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs[6].default_value = tuple(v * (1 - var) for v in c[:3]) + (1,)
        mix.inputs[7].default_value = tuple(min(1, v * (1 + var * 0.6)) for v in c[:3]) + (1,)
        nt.links.new(nz.outputs["Fac"], mix.inputs["Factor"])
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    _mats[key] = m
    return m


def tiles_mat(c1, c2, mortar, size=0.5, rough=0.4, name="tiles", var=0.06):
    """Floor tiles / linoleum squares in local XY (object coords, metres)."""
    m, nt, b = _node_mat(name)
    b.inputs["Roughness"].default_value = rough
    tc = _objco(nt)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = size
    br.inputs["Row Height"].default_value = size
    br.inputs["Mortar Size"].default_value = 0.006
    br.inputs["Mortar Smooth"].default_value = 0.3
    br.inputs["Bias"].default_value = 0.0
    br.inputs["Color1"].default_value = srgb(c1)
    br.inputs["Color2"].default_value = srgb(c2)
    br.inputs["Mortar"].default_value = srgb(mortar)
    nt.links.new(tc.outputs["Vector"], br.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.2
    nt.links.new(tc.outputs["Vector"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = var
    nt.links.new(br.outputs["Color"], mix.inputs[6])
    nt.links.new(nz.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m


def planks_mat(base, dark, width=0.16, length=1.2, rough=0.45, name="planks"):
    """Wooden floor: staggered planks with grain."""
    m, nt, b = _node_mat(name)
    b.inputs["Roughness"].default_value = rough
    tc = _objco(nt)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.37
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = length
    br.inputs["Row Height"].default_value = width
    br.inputs["Mortar Size"].default_value = 0.003
    br.inputs["Color1"].default_value = srgb(base)
    br.inputs["Color2"].default_value = tuple(0.5 * (a + b2) for a, b2 in zip(srgb(base), srgb(dark)))
    br.inputs["Mortar"].default_value = srgb(dark)
    nt.links.new(tc.outputs["Vector"], br.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = 3.0
    wv.inputs["Distortion"].default_value = 6.0
    wv.inputs["Detail"].default_value = 2.0
    nt.links.new(tc.outputs["Vector"], wv.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.10
    nt.links.new(br.outputs["Color"], mix.inputs[6])
    nt.links.new(wv.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m


def image_mat(path, rough=0.7, name=None, emit=0.0):
    m, nt, b = _node_mat(name or os.path.basename(path))
    img = bpy.data.images.load(path, check_existing=True)
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = img
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "UVMap"
    nt.links.new(uv.outputs["UV"], tx.inputs["Vector"])
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if emit:
        nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    return m


# ---------------- geometry ----------------
def _obj(name, me, m, bevel=0.0, seg=2, tag="static"):
    _n[0] += 1
    o = bpy.data.objects.new(f"{name}_{_n[0]}", me)
    if m is not None:
        o.data.materials.append(m)
    if bevel > 0:
        md = o.modifiers.new("bevel", "BEVEL")
        md.width = bevel
        md.segments = seg
        md.limit_method = "ANGLE"
        md.harden_normals = False
    o["wf_tag"] = tag
    return _link(o)


def box(name, p, s, m, bevel=0.012, rot=0.0, seg=2, rx=0.0, rz=0.0, tag="static"):
    """Axis box centred at skill point p, size s (skill axes), rotated rot about vertical (rad)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=S(*s), verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    me.uv_layers.new(name="UVMap")
    _box_uv(me)
    o = _obj(name, me, m, min(bevel, 0.45 * min(s)), seg, tag)
    o.location = P(*p)
    o.rotation_euler = Euler((rx, -rz, rot))
    return o


def _box_uv(me):
    """Per-face 0..1 UVs (images on fronts)."""
    uv = me.uv_layers["UVMap"].data
    for poly in me.polygons:
        n = poly.normal
        vs = [me.vertices[me.loops[li].vertex_index].co for li in poly.loop_indices]
        ax = max(range(3), key=lambda i: abs(n[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][ax]
        lo = [min(v[a] for v in vs), min(v[b] for v in vs)]
        hi = [max(v[a] for v in vs), max(v[b] for v in vs)]
        for li, v in zip(poly.loop_indices, vs):
            u = (v[a] - lo[0]) / max(hi[0] - lo[0], 1e-6)
            w = (v[b] - lo[1]) / max(hi[1] - lo[1], 1e-6)
            if (ax == 0 and n[0] < 0) or (ax == 1 and n[1] > 0):
                u = 1 - u
            uv[li].uv = (u, w)


def cyl(name, p, r, h, m, seg=20, r2=None, axis="y", bevel=0.006, rot=0.0, tag="static"):
    """Cylinder centred at p; axis 'y' (vertical), 'x' or 'z' (skill axes)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    bm.to_mesh(me)
    bm.free()
    me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        poly.use_smooth = abs(poly.normal.z) < 0.5
    o = _obj(name, me, m, min(bevel, 0.3 * r), 2, tag)
    o.location = P(*p)
    if axis == "x":
        o.rotation_euler = Euler((0, math.pi / 2, rot))
    elif axis == "z":
        o.rotation_euler = Euler((math.pi / 2, 0, rot))
    else:
        o.rotation_euler = Euler((0, 0, rot))
    return o


def sphere(name, p, r, m, scale=(1, 1, 1), seg=24, tag="static"):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    bm.to_mesh(me)
    bm.free()
    me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        poly.use_smooth = True
    o = _obj(name, me, m, 0, 2, tag)
    o.location = P(*p)
    o.scale = S(*scale)
    return o


def plane(name, p, w, h, m, facing="z", rot=0.0, tag="static"):
    """Rectangle w x h centred at p facing +z (wall decal), '-z', '+x', '-x' or 'y' (floor/up)."""
    me = bpy.data.meshes.new(name)
    hw, hh = w / 2, h / 2
    me.from_pydata([(-hw, 0, -hh), (hw, 0, -hh), (hw, 0, hh), (-hw, 0, hh)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(name="UVMap")
    for li, uvc in zip(range(4), [(0, 0), (1, 0), (1, 1), (0, 1)]):
        me.uv_layers["UVMap"].data[li].uv = uvc
    # local plane faces -Y in Blender (= +z skill)
    o = _obj(name, me, m, 0, 2, tag)
    me.polygons[0].normal  # noqa
    if me.polygons[0].normal.y > 0:
        me.flip_normals()
    o.location = P(*p)
    yaw = {"z": 0.0, "-z": math.pi, "x": math.pi / 2, "-x": -math.pi / 2}
    if facing == "y":
        o.rotation_euler = Euler((-math.pi / 2, 0, rot))
    else:
        o.rotation_euler = Euler((0, 0, yaw[facing] + rot))
    return o


def tube(name, pts, r, m, seg=10, tag="static"):
    """Round tube through skill points (metal legs, frames)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = max(1, seg // 4)
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, q in enumerate(pts):
        v = P(*q)
        sp.points[i].co = (v.x, v.y, v.z, 1)
    o = bpy.data.objects.new(name, cu)
    _link(o)
    if m is not None:
        o.data.materials.append(m)
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.selected_objects:
        x.select_set(False)
    o.select_set(True)
    bpy.ops.object.convert(target="MESH")
    o = bpy.context.view_layer.objects.active
    if not o.data.uv_layers:
        o.data.uv_layers.new(name="UVMap")
    o["wf_tag"] = tag
    return o


def group(objs, p=(0, 0, 0), rot=0.0):
    """Move a list of objects (built around the origin) to p and turn them about the vertical by rot."""
    M = Matrix.Translation(P(*p)) @ Matrix.Rotation(rot, 4, "Z")
    bpy.context.view_layer.update()
    for o in objs:
        o.matrix_world = M @ o.matrix_world
    return objs


# ---------------- painted images (posters, boards) ----------------
def paint(name, w, h, draw, out_dir):
    """PIL canvas -> PNG for image_mat. draw(img, d, font(size, kind))."""
    from PIL import Image, ImageDraw, ImageFont

    def font(size, kind="Nunito"):
        return ImageFont.truetype(os.path.join(ASSETS, kind + ".ttf"), size)

    img = Image.new("RGB", (w, h), "white")
    d = ImageDraw.Draw(img)
    draw(img, d, font)
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, name + ".png")
    img.save(path)
    return path
