"""Grandma's dining room (evening): table with a white cloth and a birthday cake at (0, -2.6), pendant lamp above,
warm low sun through the back window at x 2.4, china cabinet, sideboard, family photos, garland.
People stand on the near side: hero (0.3..0.75, -1.0), grandma (1.9, -1.25) — chairs stay clear of that strip."""
import math
import random

from .. import kit as K
from ..kit import box, cyl, mat, plane, sphere, tube
from . import common as C

W, D0, D1, H = 9.0, -6.0, 3.6, 3.3
WIN = {"wall": "back", "at": 2.4, "w": 1.5, "y0": 1.3, "y1": 2.6}
TZ = -2.6


def table(tex_dir, rnd):
    wood = mat("#7C5A44", 0.5, var=0.08, var_scale=3, name="table_wood")
    cloth = mat("#FBF7EE", 0.85, var=0.03, var_scale=8, name="cloth")
    lace = mat("#F1E4CF", 0.85, name="cloth_lace")
    objs = [box("table_top", (0, 0.74, 0), (3.2, 0.05, 1.6), cloth, bevel=0.02, seg=3),
            box("cloth_drape", (0, 0.58, 0.81), (3.26, 0.32, 0.02), cloth, bevel=0.008),
            box("cloth_drape", (0, 0.58, -0.81), (3.26, 0.32, 0.02), cloth, bevel=0.008),
            box("cloth_drape", (1.61, 0.58, 0), (0.02, 0.32, 1.64), cloth, bevel=0.008),
            box("cloth_drape", (-1.61, 0.58, 0), (0.02, 0.32, 1.64), cloth, bevel=0.008),
            box("cloth_lace", (0, 0.43, 0.825), (3.26, 0.04, 0.012), lace, bevel=0),
            box("cloth_lace", (0, 0.43, -0.825), (3.26, 0.04, 0.012), lace, bevel=0),
            box("runner", (0, 0.77, 0), (2.6, 0.01, 0.42), mat("#C96F86", 0.85, name="runner_pink"), bevel=0)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            objs.append(box("table_leg", (sx * 1.45, 0.22, sz * 0.65), (0.08, 0.44, 0.08), wood, bevel=0.01))
    # cake with candles
    objs += [cyl("cake", (0, 0.92, 0), 0.36, 0.3, mat("#F7C7D6", 0.6, name="cake"), seg=40),
             cyl("cake_icing", (0, 1.09, 0), 0.37, 0.05, mat("#FFFFFF", 0.5, name="icing"), seg=40),
             cyl("cake_plate", (0, 0.785, 0), 0.45, 0.03, mat("#F4F1EA", 0.3, name="china"), seg=40)]
    for a in range(12):
        ang = a * math.pi / 6
        objs.append(sphere("berry", (math.cos(ang) * 0.3, 1.13, math.sin(ang) * 0.3), 0.035, mat("#E8574A", 0.4, name="berry"), seg=10))
    for x in (-0.15, 0.0, 0.15):
        objs.append(cyl("candle", (x, 1.2, 0.05), 0.02, 0.18, mat("#5CC6E8", 0.5, name="candle"), seg=10))
        objs.append(sphere("flame", (x, 1.33, 0.05), 0.03, mat("#FFC23D", 0.3, emit=25.0, name="flame"), scale=(1, 1.6, 1), seg=10))
    # plates, cups, teapot, fruit, vase
    china = mat("#F4F1EA", 0.3, name="china")
    for x, z in ((-1.1, 0.35), (1.1, 0.35), (-1.1, -0.4), (1.1, -0.4), (-0.4, -0.5), (0.5, 0.45)):
        objs.append(cyl("plate", (x, 0.79, z), 0.2, 0.02, china, seg=28))
        objs.append(cyl("plate_rim", (x, 0.802, z), 0.16, 0.004, mat("#7FA6D8", 0.4, name="plate_blue"), seg=28, bevel=0))
        objs.append(cyl("cup", (x + 0.24, 0.83, z - 0.12), 0.045, 0.08, china, seg=16))
    objs += [sphere("teapot", (0.9, 0.9, -0.1), 0.15, mat("#E8D9B8", 0.3, name="teapot"), scale=(1, 0.85, 1), seg=24),
             cyl("teapot_lid", (0.9, 1.03, -0.1), 0.06, 0.04, mat("#E8D9B8", 0.3, name="teapot"), seg=16),
             tube("teapot_spout", [(1.02, 0.9, -0.1), (1.12, 0.98, -0.1)], 0.025, mat("#E8D9B8", 0.3, name="teapot")),
             cyl("bowl", (-0.6, 0.83, -0.45), 0.2, 0.08, mat("#3F7FD9", 0.35, name="bowl"), r2=0.13, seg=24),
             sphere("fruit", (-0.65, 0.88, -0.45), 0.08, mat("#E8574A", 0.4, name="berry"), seg=14),
             sphere("fruit", (-0.52, 0.89, -0.5), 0.075, mat("#F2B233", 0.4, name="orange"), seg=14),
             sphere("fruit", (-0.6, 0.9, -0.35), 0.07, mat("#7ED17A", 0.4, name="apple_g"), seg=14),
             cyl("vase", (-1.3, 0.9, -0.55), 0.06, 0.26, mat("#46B37B", 0.3, name="vase"), r2=0.04, seg=16)]
    for q in range(5):
        a = q * 1.25
        objs.append(sphere("flower", (-1.3 + math.cos(a) * 0.07, 1.1 + 0.03 * (q % 2), -0.55 + math.sin(a) * 0.07), 0.05, mat(["#E26D9A", "#F2B233", "#FFFFFF"][q % 3], 0.6), seg=10))
    for x in (-0.6, 0.35):
        objs.append(cyl("jam", (x, 0.84, 0.28), 0.05, 0.1, mat("#B8323C", 0.2, name="jam"), seg=14))
        objs.append(cyl("jam_lid", (x, 0.9, 0.28), 0.052, 0.02, mat("#F4F1EA", 0.5, name="jam_lid"), seg=14))
    K.group(objs, (0, 0, TZ))
    # chairs: back side + ends; the near side stays free for the people in the film
    for x in (-0.9, 0.9):
        C.chair_wood(x, TZ - 1.05, rot=math.pi, color="#6B4A37", seat="#C96F86")
    C.chair_wood(-2.05, TZ, rot=-math.pi / 2, color="#6B4A37", seat="#C96F86")
    C.chair_wood(2.35, TZ - 0.1, rot=math.pi / 2 + 0.2, color="#6B4A37", seat="#C96F86")
    C.chair_wood(-1.1, TZ + 1.1, rot=0.15, color="#6B4A37", seat="#C96F86")


def cabinet(rnd):
    wood = mat("#8C5E3C", 0.45, var=0.08, var_scale=3, name="cab_wood")
    glass = mat("#D8ECF4", 0.1, name="cab_glass")
    objs = [box("china_cab", (0, 1.1, 0), (1.3, 2.2, 0.5), wood, bevel=0.012),
            box("china_cab_top", (0, 2.24, 0.01), (1.4, 0.08, 0.56), wood, bevel=0.012),
            box("china_cab_base", (0, 0.45, 0.255), (1.2, 0.7, 0.02), mat("#7C5236", 0.45, name="cab_dark"), bevel=0.006)]
    for s in (-1, 1):
        objs.append(box("china_cab_glass", (s * 0.3, 1.55, 0.255), (0.52, 1.1, 0.01), glass, bevel=0))
        objs.append(box("china_cab_frame", (s * 0.3, 1.55, 0.26), (0.56, 0.04, 0.012), wood, bevel=0))
    for y in (1.15, 1.55, 1.95):
        objs.append(box("china_shelf", (0, y, 0), (1.2, 0.02, 0.44), wood, bevel=0))
        for k in range(5):
            c = ["#F4F1EA", "#7FA6D8", "#E8D9B8"][k % 3]
            if k % 2:
                objs.append(cyl("china_plate", (-0.45 + k * 0.22, y + 0.12, -0.12), 0.1, 0.02, mat(c, 0.3, name="china_" + c), axis="z", seg=24))
            else:
                objs.append(cyl("china_cup", (-0.45 + k * 0.22, y + 0.06, 0.02), 0.05, 0.1, mat(c, 0.3, name="china_" + c), seg=16))
    for s in (-1, 1):
        objs.append(sphere("knob", (s * 0.12, 0.6, 0.28), 0.02, mat("#C9A64A", 0.3, metal=0.8, name="gold"), seg=8))
    K.group(objs, (-3.55, 0, D0 + 0.27))


def sideboard(rnd):
    wood = mat("#7C5236", 0.45, var=0.08, var_scale=3, name="sb_wood")
    xs = W / 2 - 0.27
    objs = [box("sideboard", (0, 0.45, 0), (0.5, 0.9, 1.8), wood, bevel=0.01),
            box("sideboard_top", (0, 0.92, 0), (0.54, 0.04, 1.84), mat("#8C5E3C", 0.4, name="sb_top"), bevel=0.008)]
    for k in range(3):
        objs.append(box("sideboard_door", (-0.255, 0.45, -0.6 + k * 0.6), (0.02, 0.7, 0.54), mat("#8C5E3C", 0.45, name="sb_door"), bevel=0.006))
        objs.append(sphere("knob", (-0.27, 0.6, -0.6 + k * 0.6 + 0.2), 0.018, mat("#C9A64A", 0.3, metal=0.8, name="gold"), seg=8))
    # radio, lamp, photos on top
    objs += [box("radio", (0.0, 1.07, -0.55), (0.3, 0.26, 0.5), mat("#B9874F", 0.5, name="radio"), bevel=0.04, seg=3),
             box("radio_grille", (-0.152, 1.07, -0.62), (0.01, 0.18, 0.26), mat("#E8D9B8", 0.6, name="radio_grille"), bevel=0),
             cyl("radio_knob", (-0.16, 1.07, -0.4), 0.025, 0.02, mat("#2E3350", 0.5), axis="x", seg=10),
             cyl("lamp_base", (0.0, 1.0, 0.55), 0.09, 0.1, mat("#46B37B", 0.3, name="vase"), seg=20),
             cyl("lamp_stem", (0.0, 1.2, 0.55), 0.015, 0.3, mat("#C9A64A", 0.3, metal=0.8, name="gold"), seg=8),
             cyl("lamp_shade", (0.0, 1.42, 0.55), 0.12, 0.22, mat("#F7D9A8", 0.7, emit=2.0, name="lampshade"), r2=0.2, seg=28)]
    for k in range(10):
        a = k * math.pi / 5
        objs.append(sphere("fringe", (math.cos(a) * 0.2, 1.3, 0.55 + math.sin(a) * 0.2), 0.015, mat("#C96F86", 0.7), seg=6))
    for k, (z, h) in enumerate(((-0.05, 0.22), (0.18, 0.16))):
        objs.append(box("photo_frame", (0.05, 0.94 + h / 2, z), (0.03, h, 0.17), mat("#C9A64A", 0.3, metal=0.7, name="gold"), bevel=0.005, rz=0.12))
    K.group(objs, (xs, 0, -2.4))


def photos(tex_dir):
    def family(seed, bg):
        def draw(img, d, font):
            r = random.Random(seed)
            d.rectangle([0, 0, img.width, img.height], fill=bg)
            n = r.randint(1, 3)
            for i in range(n):
                cx = img.width * (i + 1) / (n + 1)
                cy = img.height * 0.42
                rr = img.width / (n + 2) / 2.2
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(243, 211, 184))
                d.pieslice([cx - rr * 1.05, cy - rr * 1.15, cx + rr * 1.05, cy + rr * 0.5], 180, 360, fill=[(60, 50, 50), (200, 200, 210), (150, 90, 50)][i % 3])
                d.rounded_rectangle([cx - rr * 1.3, cy + rr * 1.1, cx + rr * 1.3, img.height], int(rr * 0.6), fill=[(63, 127, 217), (201, 111, 134), (70, 179, 123)][(i + seed) % 3])
        return draw
    bgs = [(247, 240, 222), (232, 222, 200), (240, 230, 214), (226, 236, 240)]
    spots = [(-1.2, 2.2, 0.7, 0.9), (-0.25, 2.35, 0.5, 0.6), (-0.25, 1.7, 0.5, 0.45), (0.65, 2.1, 0.55, 0.7)]
    for k, (x, y, w, h) in enumerate(spots):
        C.poster("photo%d" % k, (x, y, D0 + 0.03), w, h, family(k + 3, bgs[k % 4]), tex_dir, frame="#C9A24A")
    for k, (z, y) in enumerate(((-3.2, 2.2), (-1.6, 2.3))):
        C.poster("photo_r%d" % k, (W / 2 - 0.02, y, z), 0.5, 0.6, family(k + 9, bgs[(k + 1) % 4]), tex_dir, facing="-x", frame="#C9A24A")

    def sampler(img, d, font):
        d.rectangle([0, 0, img.width, img.height], fill=(250, 244, 230))
        f = font(70, "Caveat")
        t = "Дом, милый дом"
        tw = d.textlength(t, font=f)
        d.text(((img.width - tw) / 2, img.height * 0.35), t, font=f, fill=(184, 50, 60), stroke_width=1, stroke_fill=(184, 50, 60))
        for x in range(30, img.width - 20, 40):
            d.ellipse([x, 20, x + 18, 38], fill=(70, 179, 123))
            d.ellipse([x, img.height - 38, x + 18, img.height - 20], fill=(70, 179, 123))
    C.poster("sampler", (-W / 2 + 0.02, 2.0, -2.6), 1.0, 0.6, sampler, tex_dir, facing="x", frame="#8C5E3C")


def pendulum_clock():
    wood = mat("#6B4A37", 0.45, var=0.08, name="clock_wood")
    objs = [box("gclock", (0, 0.95, 0), (0.5, 1.9, 0.32), wood, bevel=0.015),
            box("gclock_top", (0, 1.95, 0), (0.58, 0.14, 0.36), wood, bevel=0.02),
            box("gclock_glass", (0, 0.95, 0.165), (0.3, 0.7, 0.01), mat("#D8ECF4", 0.1, name="cab_glass"), bevel=0),
            cyl("gclock_bob", (0, 0.75, 0.13), 0.07, 0.015, mat("#C9A64A", 0.3, metal=0.8, name="gold"), axis="z", seg=20),
            box("gclock_rod", (0, 1.0, 0.13), (0.015, 0.45, 0.01), mat("#C9A64A", 0.3, metal=0.8, name="gold"), bevel=0)]
    K.group(objs, (-W / 2 + 0.22, 0, -0.6), math.pi / 2)
    C.clock((-W / 2 + 0.39, 1.62, -0.6), facing="x", r=0.16)


def build(tex_dir):
    K.reset()
    rnd = random.Random(4)
    wall = mat("#F2D9C4", 0.85, var=0.05, var_scale=1.5, name="wall")
    floor = K.planks_mat("#A9744E", "#7C5236", width=0.14, length=1.2, name="floor")
    ceil = mat("#F6E9DC", 0.9, name="ceiling")
    xa, xb = C.shell(W, D0, D1, H, wall, floor, ceil, windows=[WIN])
    C.wainscot(xa, xb, D0, D1, 0.9, mat("#B98A5E", 0.55, var=0.06, var_scale=3, name="wainscot"), rail="#8C5E3C", skirt="#6B4A37")
    wi = C.window_frames(WIN, xa, xb, D0, D1, frame="#F4F1EA", curtains="#C96F86")
    # lace half-curtain
    box("lace", (WIN["at"], 1.65, D0 + 0.1), (1.5, 0.6, 0.01), mat("#FBF7EE", 0.9, name="cloth"), bevel=0)
    C.plant((WIN["at"] - 0.45, 1.3, D0 + 0.13), 0.5, pot="#E8D9B8")
    C.plant((WIN["at"] + 0.45, 1.3, D0 + 0.13), 0.45)
    table(tex_dir, rnd)
    cabinet(rnd)
    sideboard(rnd)
    photos(tex_dir)
    pendulum_clock()
    C.rug((0, 0, TZ + 0.3), 4.6, 3.4, "#B8323C", border="#F2B233")
    lamp = C.pendant(0, H, TZ, drop=0.95, shade="#F2B233", r=0.32, emit=12.0)
    C.garland((-4.0, 3.05, D0 + 0.08), (0.8, 3.05, D0 + 0.08), n=16, sag=0.3, emit=8.0)
    C.plant((-W / 2 + 0.45, 0, -4.4), 1.3, big=True)
    C.plant((W / 2 - 0.45, 0, -5.4), 1.2, big=True, pot="#3F7FD9")
    C.door((xb, 0, 1.2), facing="-x", w=0.95, color="#B97A4E", frame="#F4EAD9")
    # cat basket + knitting by the near-left corner
    cyl("basket", (-3.4, 0.1, 1.5), 0.32, 0.2, mat("#C9A06A", 0.8, var=0.1, var_scale=12, name="basket"), seg=24)
    sphere("yarn", (-3.3, 0.25, 1.4), 0.1, mat("#E26D9A", 0.9, name="yarn"), seg=14)
    sphere("yarn", (-3.5, 0.24, 1.6), 0.09, mat("#3FB6A8", 0.9, name="yarn2"), seg=14)
    return {
        "name": "dining", "mood": "evening", "tone": {"exposure": 0.0, "contrast": 1.08, "sat": 1.12}, "bounds": [xa, 0, D0, xb, H, D1],
        "sun": {"dir": [-0.28, -0.26, 0.92], "color": "#FF9F5A", "strength": 5.0, "angle": 3.0},
        "sky": {"color": "#7C6EA8", "strength": 0.3},
        "windows": [wi], "lamps": [], "outside": "evening",
        "points": [{"p": [lamp[0], lamp[1] + 0.05, TZ], "w": 140, "color": "#FFC98A", "r": 0.12},
                   {"p": [W / 2 - 0.27, 1.4, -1.85], "w": 18, "color": "#FFD9A0", "r": 0.1},
                   {"p": [0, 1.4, TZ + 0.05], "w": 3, "color": "#FFB060", "r": 0.05}],
        "areas": [{"p": [0, H - 0.1, 0.2], "target": [0, 0, 0.2], "size": [3.0, 3.0], "w": 120, "color": "#FFE2C0"}],
    }
