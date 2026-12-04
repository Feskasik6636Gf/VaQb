"""MeshData -> Blender object with materials, armature binding and ink outline."""
from __future__ import annotations

import bpy
import numpy as np

from . import shading, style
from .geom import MeshData, ink_noise


def mesh_object(md: MeshData, name, materials, rig=None, outline=0.005, thicken=0.0,
                ink_seed=0, collection=None, smooth=True, ink_range=(0.62, 1.0), tag=None):
    md.finalize()
    if thicken:
        from .geom import thicken_open
        md = thicken_open(md.copy(), thicken)
        thicken = 0.0
    me = bpy.data.meshes.new(name)
    me.from_pydata(md.verts.tolist(), [], [list(map(int, f)) for f in md.faces])
    me.validate(clean_customdata=False)
    me.update()
    if len(me.polygons) != len(md.faces):
        raise RuntimeError(f"{name}: polygon count changed during validate ({len(md.faces)} -> {len(me.polygons)})")
    # materials
    for m in materials:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", np.asarray(md.mat, dtype=np.int32))
    if smooth:
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), dtype=bool))
    # uv
    uvl = me.uv_layers.new(name="UVMap")
    flat = []
    for f, uv in zip(md.faces, md.uv):
        if uv is None:
            flat += [0.0, 0.0] * len(f)
        else:
            for u, v in uv:
                flat += [u, v]
    uvl.data.foreach_set("uv", np.asarray(flat, dtype=np.float32))

    obj = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(obj)
    if tag:
        obj["cf_part"] = tag

    # vertex groups (bone weights)
    for g, w in md.groups.items():
        vg = obj.vertex_groups.new(name=g)
        w = np.asarray(w)
        nz = np.nonzero(w > 1e-4)[0]
        for i in nz:
            vg.add([int(i)], float(w[i]), "REPLACE")

    if rig is not None:
        obj.parent = rig
        mod = obj.modifiers.new("Armature", "ARMATURE")
        mod.object = rig
        mod.use_deform_preserve_volume = True

    if thicken:
        s = obj.modifiers.new("Thicken", "SOLIDIFY")
        s.thickness = thicken
        s.offset = -1
        s.use_rim = True
        s.use_even_offset = True

    sub = style.look("subdiv", 0) if smooth else 0
    if sub:
        # render-only smoothing: viewport level 0 keeps the evaluated mesh (QA, collide, AO bake) == base mesh
        sd = obj.modifiers.new("Smooth", "SUBSURF")
        sd.levels = 0
        sd.render_levels = sub
        sd.uv_smooth = "PRESERVE_BOUNDARIES"
        sd.boundary_smooth = "PRESERVE_CORNERS"
        sd.quality = 3

    if outline:
        nmat = len(materials)
        ol = shading.outline_material()
        for _ in range(nmat):
            me.materials.append(ol)
        ink = obj.vertex_groups.new(name="ink")
        vals = ink_noise(md.verts, seed=ink_seed, lo=ink_range[0], hi=ink_range[1])
        for i, v in enumerate(vals):
            ink.add([i], float(v), "REPLACE")
        s = obj.modifiers.new("Outline", "SOLIDIFY")
        s.thickness = outline
        s.offset = 1.0
        s.use_flip_normals = True
        s.use_rim = False
        s.use_even_offset = False
        s.use_quality_normals = True
        s.material_offset = nmat
        s.vertex_group = "ink"
        s.thickness_vertex_group = ink_range[0]
    return obj
