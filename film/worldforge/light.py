"""Lights for baking: sky (world colour), sun through the windows, window portals, ceiling area lights."""
import math

import bpy
from mathutils import Vector

from .kit import P, srgb


def setup(info, samples=128):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 1
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    for m in bpy.data.materials:      # time of day: e.g. ceiling panels off at night (moods.py "emit")
        for pre, k in info.get("emit_scale", {}).items():
            if m.name == pre or m.name.startswith(pre + "."):
                b = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
                if b:
                    b.inputs["Emission Strength"].default_value *= k
    w = bpy.data.worlds.new("sky") if not bpy.data.worlds else bpy.data.worlds[0]
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = srgb(info["sky"]["color"])
    bg.inputs["Strength"].default_value = info["sky"]["strength"]
    s = info["sun"]
    d = Vector(P(*s["dir"])).normalized()
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = s["strength"]
    sun.data.color = srgb(s["color"])[:3]
    sun.data.angle = math.radians(s.get("angle", 3))
    sun.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(sun)
    if s.get("strength", 0) <= 0:
        sun.data.energy = 0.0
    for wnd in norm_windows(info.get("windows", [])):     # portals: sky light comes in through the windows (less noise)
        pl = bpy.data.objects.new("portal", bpy.data.lights.new("portal", "AREA"))
        pl.data.cycles.is_portal = True
        pl.data.shape = "RECTANGLE"
        n = Vector(wnd["n"])
        horiz = abs(n.x) > 0.5
        pl.data.size = wnd["w"]
        pl.data.size_y = wnd["h"]
        c = Vector(wnd["c"]) - n * 0.12
        pl.location = P(*c)
        d = Vector(P(*n))
        pl.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(pl)
    for q in info.get("points", []):
        o = bpy.data.objects.new("pt", bpy.data.lights.new("pt", "POINT"))
        o.data.energy = q["w"]
        o.data.color = srgb(q.get("color", "#FFE2B8"))[:3]
        o.data.shadow_soft_size = q.get("r", 0.1)
        o.location = P(*q["p"])
        sc.collection.objects.link(o)
    for q in info.get("spots", []):
        o = bpy.data.objects.new("spot", bpy.data.lights.new("spot", "SPOT"))
        o.data.energy = q["w"]
        o.data.color = srgb(q.get("color", "#F4F6FF"))[:3]
        o.data.spot_size = math.radians(q.get("angle", 50))
        o.data.spot_blend = 0.4
        o.data.shadow_soft_size = q.get("r", 0.5)
        o.location = P(*q["p"])
        o.rotation_euler = (Vector(P(*q["target"])) - Vector(P(*q["p"]))).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(o)
    for q in info.get("areas", []):
        o = bpy.data.objects.new("area", bpy.data.lights.new("area", "AREA"))
        o.data.shape = "RECTANGLE"
        o.data.size, o.data.size_y = q.get("size", [1, 1])
        o.data.energy = q["w"]
        o.data.color = srgb(q.get("color", "#FFF1DC"))[:3]
        o.location = P(*q["p"])
        o.rotation_euler = (Vector(P(*q["target"])) - Vector(P(*q["p"]))).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(o)
    for (x, y, z) in info.get("lamps", []):
        a = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "AREA"))
        a.data.shape = "RECTANGLE"
        a.data.size, a.data.size_y = 1.1, 0.5
        a.data.energy = info.get("lamp_w", 70)
        a.data.color = srgb("#FFF1DC")[:3]
        a.location = P(x, y, z)
        sc.collection.objects.link(a)       # area lights point down (-Z) by default
    return sun


def norm_windows(ws):
    """Windows as {c: centre, n: inward normal, w, h}; the old classroom form {x, z, w, y0, y1} is a right-wall window."""
    out = []
    for w in ws:
        if "c" in w:
            out.append(w)
        else:
            out.append({"c": [w["x"], (w["y0"] + w["y1"]) / 2, w["z"]], "n": [-1, 0, 0], "w": w["w"], "h": w["y1"] - w["y0"]})
    return out


def camera(pos, look, fov_v=46, w=1280, h=720):
    sc = bpy.context.scene
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle = math.radians(fov_v)
    cam.location = P(*pos)
    cam.rotation_euler = (Vector(P(*look)) - Vector(P(*pos))).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = w, h
    return cam
