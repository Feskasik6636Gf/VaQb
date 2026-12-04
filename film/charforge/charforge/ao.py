"""Baked contact shading (look v2).

Cycles bakes ambient occlusion of the *posed* character into a per-vertex colour attribute
`cf_ao`; the v2 toon shader reads it to darken / shift to shadow colour where surfaces meet
(hair over the forehead, chin over the neck, collars, armpits, under the skirt, soles on the floor).
Geometry is not touched. The outline hulls are hidden while baking so they do not occlude.
"""
from __future__ import annotations

import time

import bpy

from . import style


def bake_contact(ch, samples=48):
    t0 = time.time()
    sc = bpy.context.scene
    objs = [o for o in ch.objects.values() if o.type == "MESH"]
    if not objs:
        return 0.0
    prev = dict(engine=sc.render.engine, samples=getattr(sc.cycles, "samples", 16),
                dist=sc.world.light_settings.distance if sc.world else None)
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    if sc.world is None:
        sc.world = bpy.data.worlds.new("World")
    sc.world.light_settings.distance = style.look("ao_distance_h", 0.30) * ch.body.H
    hidden = []
    for o in bpy.context.scene.objects:          # every outline hull in the scene would occlude
        for name in ("Outline", "Smooth"):   # bake on the base mesh: one value per base vertex
            m = o.modifiers.get(name) if o.type == "MESH" else None
            if m and m.show_render:
                m.show_render = m.show_viewport = False
                hidden.append(m)
    for o in objs:
        attrs = o.data.color_attributes
        if "cf_ao" in attrs:
            attrs.remove(attrs["cf_ao"])
        a = attrs.new("cf_ao", "FLOAT_COLOR", "POINT")
        attrs.active_color = a
    try:
        if bpy.context.view_layer.objects.active and bpy.context.object and bpy.context.object.mode != "OBJECT":
            bpy.ops.object.mode_set(mode="OBJECT")
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.bake(type="AO", target="VERTEX_COLORS")
    finally:
        for m in hidden:
            m.show_render = m.show_viewport = True
        for o in objs:
            o.select_set(False)
        sc.render.engine = prev["engine"]
        sc.cycles.samples = prev["samples"]
        if prev["dist"] is not None:
            sc.world.light_settings.distance = prev["dist"]
    return round(time.time() - t0, 2)
