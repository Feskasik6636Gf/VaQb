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
    for wnd in info.get("windows", []):     # portals: sky light comes in through the windows (less noise)
        pl = bpy.data.objects.new("portal", bpy.data.lights.new("portal", "AREA"))
        pl.data.cycles.is_portal = True
        pl.data.shape = "RECTANGLE"
        pl.data.size = wnd["w"]
        pl.data.size_y = wnd["y1"] - wnd["y0"]
        pl.location = P(wnd["x"] + 0.12, (wnd["y0"] + wnd["y1"]) / 2, wnd["z"])
        pl.rotation_euler = Vector((-1, 0, 0)).to_track_quat("-Z", "Y").to_euler()   # facing into the room (-x)
        sc.collection.objects.link(pl)
    for (x, y, z) in info.get("lamps", []):
        a = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "AREA"))
        a.data.shape = "RECTANGLE"
        a.data.size, a.data.size_y = 1.1, 0.5
        a.data.energy = info.get("lamp_w", 70)
        a.data.color = srgb("#FFF1DC")[:3]
        a.location = P(x, y, z)
        sc.collection.objects.link(a)       # area lights point down (-Z) by default
    return sun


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
