"""Stadium (night, floodlights): field toward the camera, 7 stand rows behind it (the live crowd sits on them:
row r top at y 0.675 + 0.55r, z -9 - 0.8r, 34 m wide), baked far crowd on the upper rows, light masts at x ±13,
screen frame at (0, 9, -15) — the picture on it stays live in Three. Night sky backdrop drawn in Three."""
import math
import random

from .. import kit as K
from ..kit import box, cyl, mat, plane, sphere, tube
from . import common as C

X0, X1, Z0, Z1, TOP = -18.0, 18.0, -21.0, 10.0, 20.0
ROWS, FAR = 7, 5


def field():
    g1 = mat("#3F8F45", 0.85, var=0.08, var_scale=4, name="grass")
    g2 = mat("#4A9C4E", 0.85, var=0.08, var_scale=4, name="grass2")
    z = -7.6
    k = 0
    while z < Z1:
        box("grass", (0, -0.05, z + 1.0), (X1 - X0, 0.1, 2.0), g1 if k % 2 else g2, bevel=0)
        z += 2.0
        k += 1
    box("grass", (0, -0.05, -7.6 - 0.5), (X1 - X0, 0.1, 1.0), mat("#B85A48", 0.8, var=0.06, name="track"), bevel=0)
    wl = mat("#F4F6F0", 0.7, name="grass_line")
    box("grass_line", (0, 0.004, -7.3), (30, 0.01, 0.1), wl, bevel=0)
    for x in (-15, 15):
        box("grass_line", (x, 0.004, 1.35), (0.1, 0.01, 17.3), wl, bevel=0)
    box("grass_line", (0, 0.004, 3.0), (30, 0.01, 0.1), wl, bevel=0)
    pts = [(math.cos(a) * 3.0, 0.01, 3.0 + math.sin(a) * 3.0) for a in [i * math.pi / 24 for i in range(-24, 1)]]
    tube("grass_line", pts, 0.05, wl, seg=6)
    # goal-box on the left
    box("grass_line", (-15 + 2.5, 0.004, -2.0), (0.1, 0.01, 6.0), wl, bevel=0)
    box("grass_line", (-15 + 1.25, 0.004, -5.0), (2.5, 0.01, 0.1), wl, bevel=0)
    box("grass_line", (-15 + 1.25, 0.004, 1.0), (2.5, 0.01, 0.1), wl, bevel=0)
    # goal
    gm = mat("#F4F6F0", 0.35, name="goal")
    tube("goal", [(-15.0, 0, -3.2), (-15.0, 2.0, -3.2), (-15.0, 2.0, -0.8), (-15.0, 0, -0.8)], 0.06, gm)
    tube("goal", [(-15.0, 2.0, -3.2), (-16.2, 1.2, -3.2), (-16.2, 0, -3.2)], 0.03, gm)
    tube("goal", [(-15.0, 2.0, -0.8), (-16.2, 1.2, -0.8), (-16.2, 0, -0.8)], 0.03, gm)
    sphere("ball", (-2.0, 0.11, 0.0), 0.11, mat("#F4F6F0", 0.4, name="ball_w"))


def stands(rnd):
    s1, s2 = mat("#384A8C", 0.7, var=0.05, var_scale=2, name="stand"), mat("#2F3D78", 0.7, var=0.05, var_scale=2, name="stand2")
    edge = mat("#C9CEDC", 0.5, name="stand_edge")
    n = ROWS + FAR
    for r in range(n):
        top = 0.675 + r * 0.55
        z = -9 - r * 0.8
        box("stand", (0, top / 2, z), (34, top, 0.8), s1 if r % 2 == 0 else s2, bevel=0)
        box("stand_edge", (0, top - 0.02, z + 0.39), (34, 0.04, 0.04), edge, bevel=0)
    zb = -9 - (n - 1) * 0.8 - 0.4
    ytop = 0.675 + (n - 1) * 0.55
    box("stand_back", (0, (ytop + 2.0) / 2, zb - 0.15), (34, ytop + 2.0, 0.3), s2, bevel=0)
    for sx in (-1, 1):   # side walls
        box("stand_side", (sx * 17.1, (ytop + 0.6) / 2, (-8.6 + zb) / 2), (0.3, ytop + 0.6, -8.6 - zb), s2, bevel=0)
    # aisles (stairs) every 8 m
    am = mat("#C9CEDC", 0.6, name="aisle")
    for x in (-12, -4, 4, 12):
        for r in range(n):
            top = 0.675 + r * 0.55
            box("stand_aisle", (x, top + 0.006, -9 - r * 0.8), (1.0, 0.012, 0.78), am, bevel=0)
    # front railing
    rail = mat("#D9DCE2", 0.3, metal=0.7, name="rail")
    tube("rail", [(-16.8, 1.6, -8.55), (16.8, 1.6, -8.55)], 0.035, rail)
    for x in range(-16, 17, 2):
        tube("rail_post", [(x, 0.7, -8.55), (x, 1.6, -8.55)], 0.025, rail)
    # baked far crowd on the upper rows (the live crowd sits on rows 0..6)
    cols = ["#E8574A", "#3F7FD9", "#F2B233", "#46B37B", "#F4F1EA", "#9B6BD3", "#F08A3C", "#E26D9A", "#3FB6A8"]
    skin = [mat(c, 0.6, name="far_skin" + c) for c in ("#F3D3B8", "#E0B48F", "#B98260", "#7A5236")]
    hair = [mat(c, 0.6, name="far_hair" + c) for c in ("#2E2A30", "#6B4430", "#C98B3C", "#1C1C22")]
    body = [mat(c, 0.7, name="far_body" + c) for c in cols]
    for r in range(ROWS, n):
        top = 0.675 + r * 0.55
        z = -9 - r * 0.8
        x = -16.3
        while x < 16.3:
            if all(abs(x - a) > 0.65 for a in (-12, -4, 4, 12)) and rnd.random() < 0.85:
                bx = x + rnd.uniform(-0.12, 0.12)
                box("far_body", (bx, top + 0.3, z + 0.05), (0.42, 0.6, 0.3), rnd.choice(body), bevel=0.1, seg=2)
                sphere("far_head", (bx, top + 0.78, z + 0.05), 0.15, rnd.choice(skin), seg=12)
                sphere("far_hair", (bx, top + 0.85, z + 0.0), 0.15, rnd.choice(hair), scale=(1, 0.7, 1), seg=10)
                if rnd.random() < 0.25:   # arm up / scarf
                    box("far_arm", (bx + 0.24, top + 0.85, z + 0.05), (0.1, 0.5, 0.1), rnd.choice(body), bevel=0.04, rz=0.3)
            x += 0.62
    # flags on the back wall
    for k, x in enumerate(range(-15, 16, 5)):
        c = cols[k % len(cols)]
        box("flag_pole", (x, ytop + 2.6, zb), (0.05, 1.6, 0.05), rail, bevel=0)
        box("flag", (x + 0.45, ytop + 3.0, zb), (0.85, 0.55, 0.02), mat(c, 0.8, name="flag_" + c), bevel=0)


def ads(tex_dir):
    def strip(img, d, font):
        texts = [("ШКОЛА №17", (232, 87, 74)), ("СПОРТ!", (63, 127, 217)), ("ГОЛ", (242, 178, 51)), ("ВПЕРЁД", (70, 179, 123)),
                 ("ЛИГА", (155, 107, 211)), ("ФИНАЛ", (240, 138, 60))]
        n = len(texts)
        sw = img.width // n
        for i, (t, c) in enumerate(texts):
            d.rectangle([i * sw, 0, (i + 1) * sw, img.height], fill=c)
            f = font(120, "Nunito")
            tw = d.textlength(t, font=f)
            d.text((i * sw + (sw - tw) / 2, 20), t, font=f, fill=(255, 255, 255), stroke_width=3, stroke_fill=(255, 255, 255))
    path = K.paint("ads", 3600, 180, strip, tex_dir)
    m = K.image_mat(path, 0.5, name="ads", emit=0.6)
    box("ads_back", (0, 0.45, -8.05), (32, 0.9, 0.12), mat("#1E2238", 0.6, name="ads_back"), bevel=0.01)
    plane("ads", (0, 0.45, -7.98), 31.6, 0.8, m, facing="z")


def masts():
    pole = mat("#8C95B5", 0.4, metal=0.5, name="mast")
    panel = mat("#FFFFFF", 0.3, emit=12.0, name="flood")
    for x in (-13, 13):
        cyl("mast", (x, 6.5, -14), 0.18, 13, pole, r2=0.12, seg=14)
        box("mast_head", (x, 13.2, -13.85), (3.0, 1.6, 0.3), mat("#3A4060", 0.5, name="mast_head"), bevel=0.02)
        for i in range(4):
            for j in range(2):
                cyl("flood", (x - 1.1 + i * 0.73, 12.85 + j * 0.7, -13.66), 0.26, 0.06, panel, axis="z", seg=20, bevel=0)


def screen():
    fr = mat("#1E2238", 0.5, name="screen_frame")
    box("screen_frame", (0, 9.0, -15.2), (10.6, 6.2, 0.3), fr, bevel=0.03)
    box("screen_face", (0, 9.0, -15.04), (10.0, 5.6, 0.02), mat("#1C2550", 0.3, emit=0.3, name="screen_face"), bevel=0)
    box("screen_pole", (-3.5, 3.4, -15.3), (0.5, 6.8, 0.5), mat("#3A4060", 0.5, name="mast_head"), bevel=0.02)
    box("screen_pole", (3.5, 3.4, -15.3), (0.5, 6.8, 0.5), mat("#3A4060", 0.5, name="mast_head"), bevel=0.02)


def build(tex_dir):
    K.reset()
    rnd = random.Random(5)
    field()
    stands(rnd)
    ads(tex_dir)
    masts()
    screen()
    # bench + coach area on the right side
    for x in (9.5, 11.5):
        box("dugout", (x, 0.45, -6.9), (1.8, 0.9, 0.5), mat("#2F5FA8", 0.6, name="dugout"), bevel=0.02)
        box("dugout_roof", (x, 1.5, -6.8), (1.9, 0.06, 0.9), mat("#CFE8F2", 0.2, name="dugout_roof"), bevel=0.01)
    spots = []
    for x in (-13, 13):
        spots.append({"p": [x, 12.8, -13.2], "target": [x * 0.2, 0, -2.0], "w": 50000, "color": "#F4F6FF", "angle": 70, "r": 1.0})
        spots.append({"p": [x * 0.8, 14, 12], "target": [0, 1.5, -9], "w": 18000, "color": "#FFF2DE", "angle": 60, "r": 1.0})
    return {
        "name": "stadium", "mood": "night", "lightmap_med": 0.24,   # floodlit pitch: brighter than a moonlit room
        "target": {"med": [0.30, 0.52], "sat": [0.40, 0.65], "warm": [-0.20, 0.0]},   # own film target (tools/world_grade.py)
        "tone": {"exposure": -0.1, "contrast": 1.1, "sat": 1.15}, "bounds": [X0, 0, Z0, X1, TOP, Z1],
        "sun": {"dir": [0, -1, 0], "color": "#FFFFFF", "strength": 0},
        "sky": {"color": "#1C2347", "strength": 0.25},
        "windows": [], "lamps": [], "outside": "none",
        "backdrop": {"kind": "night", "z": -24.0},
        "spots": spots,
        "low_density": {"grass": 0.3, "far": 0.6, "stand": 0.7},
    }
