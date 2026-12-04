"""Time-of-day light presets (measured on the reference video, docs/04_competitor_camera_light_edit.md §7).

A room file describes its own daylight. A mood re-lights the same room: the sun keeps its azimuth (so it still comes
in through the windows) but gets a new height, colour and strength; the sky, ceiling lights and lamps follow.
    blender -b -P cli/build_world.py -- bedroom OUT --mood night      -> OUT/bedroom_night/
`target` is what a frame of this mood must measure in the film (tools/world_grade.py): median luminance, mean
saturation, warmth (mean R-B). Night is dark and blue, sunset orange-pink with long shadows — never a grey haze.
"""
import math

MOODS = {
    "day": {
        "lightmap_med": 0.36,      # auto exposure of the bake (median texel, sRGB)
        "outside": "day",
        "target": {"med": (0.38, 0.50), "sat": (0.34, 0.55), "warm": (-0.06, 0.12)},
    },
    "morning": {
        "lightmap_med": 0.34,      # auto exposure of the bake (median texel, sRGB)
        "sun": {"color": "#FFC48A", "elev": 18, "k": 0.9}, "sky": {"color": "#C9C2E8", "k": 0.7},
        "areas": 0.5, "points": 0.6, "outside": "morning",
        "target": {"med": (0.36, 0.48), "sat": (0.36, 0.55), "warm": (0.0, 0.09)},
    },
    "sunset": {
        "lightmap_med": 0.22,      # auto exposure of the bake (median texel, sRGB)
        "sun": {"color": "#FF7A3A", "elev": 18, "elev_out": 7, "k": 1.2, "min": 6.5, "side": True},
        "sky": {"color": "#6E5FA8", "k": 0.5},     # cool violet shadows against the orange sun (warm/cool contrast)
        "areas": 0.12, "points": 0.9, "point_color": "#FFB46A", "outside": "evening", "emit": {"lamp": 0.15},
        "target": {"med": (0.24, 0.38), "sat": (0.52, 0.72), "warm": (0.09, 0.22)},
    },
    "evening": {
        "lightmap_med": 0.27,      # auto exposure of the bake (median texel, sRGB)
        "sun": {"color": "#FF9F5A", "elev": 10, "k": 0.55}, "sky": {"color": "#5A62A0", "k": 0.4},
        "areas": 0.35, "area_color": "#FFC890", "points": 1.2, "point_color": "#FFC27A", "outside": "evening",
        "target": {"med": (0.28, 0.42), "sat": (0.45, 0.62), "warm": (0.04, 0.12)},
    },
    "night": {   # moonlight through the windows + warm practicals; ceiling lights off
        "lightmap_med": 0.13,      # auto exposure of the bake (median texel, sRGB)
        "sun": {"color": "#7F9BFF", "elev": 35, "k": 0.0, "min": 7.0, "angle": 1.5}, "sky": {"color": "#2A3A86", "k": 3.0},
        "areas": 0.0, "points": 0.8, "point_color": "#FFB060", "outside": "night", "night_lamp": True,
        "emit": {"lamp": 0.0},          # ceiling panels are switched off at night (material name prefix -> emission scale)
        "target": {"med": (0.16, 0.30), "sat": (0.42, 0.65), "warm": (-0.18, -0.06)},
    },
}


def apply(info, mood):
    """Re-light a room's info dict for `mood` (in place). Returns info."""
    if mood in (None, ""):
        info.setdefault("mood", "day")       # a room may declare its own time of day (dining: evening, stadium: night)
        return info
    if mood == "day":
        info["mood"] = "day"
        return info
    M = MOODS[mood]
    s = dict(info.get("sun", {"dir": [0.3, -0.5, 0.8], "strength": 0}))
    d = s.get("dir", [0.3, -0.5, 0.8])
    h = math.hypot(d[0], d[2]) or 1.0
    hx, hz = d[0] / h, d[2] / h
    outdoor = not info.get("windows")
    if "sun" in M and outdoor and M["sun"].get("side"):
        # outdoors a low sun from the side (across the view axis -z) draws long shadows; from behind the camera it is flat
        hx, hz = (1.0 if hx >= 0 else -1.0) * 0.92, -0.39
    if "sun" in M:
        e = math.radians(M["sun"].get("elev_out", M["sun"]["elev"]) if outdoor else M["sun"]["elev"])
        s["dir"] = [round(hx * math.cos(e), 4), round(-math.sin(e), 4), round(hz * math.cos(e), 4)]
        s["color"] = M["sun"]["color"]
        s["strength"] = max(s.get("strength", 0) * M["sun"]["k"], M["sun"].get("min", 0)) if info.get("windows") or s.get("strength", 0) > 0 else 0
        s["angle"] = M["sun"].get("angle", 2.0 if mood != "sunset" else 1.2)    # low sun: sharper, longer shadows
    info["sun"] = s
    if "sky" in M:
        info["sky"] = {"color": M["sky"]["color"], "strength": round(info.get("sky", {}).get("strength", 0.8) * M["sky"]["k"], 3)}
    for a in info.get("areas", []):
        a["w"] = round(a["w"] * M.get("areas", 1.0), 2)
        if "area_color" in M:
            a["color"] = M["area_color"]
    info["areas"] = [a for a in info.get("areas", []) if a["w"] > 0.5]
    for p in info.get("points", []):
        p["w"] = round(p["w"] * M.get("points", 1.0), 2)
        if "point_color" in M:
            p["color"] = M["point_color"]
    if M.get("night_lamp") and not info.get("points"):
        # rooms lit only by ceiling panels get one warm practical so the night has a light source in frame
        x0, _, z0, x1, H, z1 = info["bounds"]
        info["points"] = [{"p": [x0 + (x1 - x0) * 0.25, 1.1, z0 + (z1 - z0) * 0.3], "w": 35, "color": M["point_color"], "r": 0.12}]
    if M.get("emit"):
        info["emit_scale"] = M["emit"]
    if mood == "night":
        info["lamp_w"] = 0
        info["lamps"] = []
    info["outside"] = M["outside"] if info.get("outside", "none") != "none" else "none"
    if info.get("backdrop"):
        info["backdrop"] = {**info["backdrop"], "kind": "night" if mood == "night" else ("evening" if mood in ("sunset", "evening") else info["backdrop"].get("kind", "day"))}
    info["mood"] = mood
    info["name"] = f"{info['name']}_{mood}"
    return info
