"""School assembly hall (day): stage with red curtains and the banner "ДЕНЬ ШКОЛЫ" at the back (z -16..-13, top 1.0),
tall windows in both side walls (sun through the left ones), doors, clock and posters on the far wall (z 7.5),
bunting and balloons. The crowd stands in x -7.8..7.8, z -6..4 — that floor stays empty; chairs only along the walls."""
import math
import random

from .. import kit as K
from ..kit import box, cyl, mat, plane, sphere, tube
from . import common as C

W, D0, D1, H = 22.0, -16.0, 7.5, 6.0
WZ = (-10.0, -4.5, 1.0, 5.5)
WINS = [{"wall": side, "at": z, "w": 2.2, "y0": 1.5, "y1": 4.8} for side in ("left", "right") for z in WZ]


def stage(tex_dir):
    wood = mat("#7C5A44", 0.5, var=0.08, var_scale=3, name="stage_wood")
    top = K.planks_mat("#A9744E", "#7C5236", width=0.18, length=2.0, name="stage_floor")
    red = mat("#B8323C", 0.8, var=0.06, var_scale=4, name="curtain")
    red2 = mat("#9A2630", 0.8, var=0.06, var_scale=4, name="curtain2")
    gold = mat("#E0B24A", 0.35, metal=0.6, name="gold_trim")
    box("stage", (0, 0.5, -14.5), (12, 1.0, 3.0), top, bevel=0.01)
    box("stage_front", (0, 0.5, -12.99), (12.04, 1.0, 0.04), wood, bevel=0.005)
    box("stage_trim", (0, 0.98, -12.97), (12.06, 0.06, 0.06), gold, bevel=0.01)
    for k in range(6):
        box("stage_panel", (-5 + k * 2, 0.5, -12.96), (1.7, 0.7, 0.02), mat("#8C6448", 0.5, name="stage_panel"), bevel=0.006)
    for s in (-1, 1):   # steps
        for q in range(3):
            h = 0.33 * (3 - q)
            box("stage_step", (s * 4.8, h / 2, -12.85 + q * 0.3), (1.4, h, 0.3), wood, bevel=0.008)
    # back curtain with folds
    x = -6.0
    k = 0
    while x <= 6.0:
        cyl("curtain", (x, 3.5, -15.85 + 0.06 * (k % 2)), 0.13, 5.0, red if k % 2 else red2, seg=10, bevel=0)
        x += 0.24
        k += 1
    # side curtains bunched
    for s in (-1, 1):
        for q in range(5):
            cyl("curtain", (s * (5.2 + q * 0.16), 3.55, -13.4 - 0.08 * (q % 2)), 0.15, 5.1, red if q % 2 else red2, seg=10, bevel=0)
        box("curtain_tie", (s * 5.5, 2.2, -13.2), (0.8, 0.1, 0.1), gold, bevel=0.03)
    box("valance", (0, 5.75, -13.25), (12.4, 0.5, 0.15), red2, bevel=0.02)
    box("valance_trim", (0, 5.48, -13.17), (12.4, 0.05, 0.05), gold, bevel=0.01)
    box("proscenium", (0, 6.0 - 0.0, -13.05), (13.0, 0.1, 0.3), wood, bevel=0)
    for s in (-1, 1):
        box("proscenium", (s * 6.4, 3.0, -13.05), (0.4, 6.0, 0.3), mat("#E9DCC6", 0.8, name="wall"), bevel=0)

    def banner(img, d, font):
        d.rectangle([0, 0, img.width, img.height], fill=(46, 51, 80))
        f = font(150, "Nunito")
        t = "ДЕНЬ ШКОЛЫ"
        tw = d.textlength(t, font=f)
        d.text(((img.width - tw) / 2, 22), t, font=f, fill=(242, 178, 51), stroke_width=4, stroke_fill=(242, 178, 51))
        for x in range(30, img.width, 120):
            d.ellipse([x, 8, x + 14, 22], fill=(242, 178, 51))
    C.poster("banner", (0, 4.75, -15.55), 6.0, 0.8, banner, tex_dir, frame="#E0B24A", res=300)
    # lectern, mic, flowers, flags
    lw = mat("#6B4A37", 0.45, var=0.08, name="lectern")
    objs = [box("lectern", (0, 0.6, 0), (0.7, 1.2, 0.5), lw, bevel=0.015),
            box("lectern_top", (0, 1.22, 0.05), (0.8, 0.06, 0.6), lw, bevel=0.01, rx=0.25),
            box("lectern_badge", (0, 0.75, 0.26), (0.36, 0.36, 0.02), gold, bevel=0.01)]
    K.group(objs, (3.2, 1.0, -14.2), 0.0)
    mic = mat("#2E3350", 0.4, metal=0.5, name="mic")
    cyl("mic_base", (-1.0, 1.02, -13.8), 0.14, 0.03, mic, seg=16)
    tube("mic_stand", [(-1.0, 1.03, -13.8), (-1.0, 2.45, -13.8), (-1.0, 2.55, -13.65)], 0.015, mic)
    sphere("mic_head", (-1.0, 2.58, -13.6), 0.04, mic, scale=(1, 1.3, 1), seg=12)
    for x in (-5.4, -2.4, 2.0, 5.4):
        C.plant((x, 1.0, -13.35), 0.9, pot="#E0B24A")
    flag_c = ["#E8574A", "#3F7FD9", "#F4F1EA"]
    for k, x in enumerate((-4.5, -3.8)):
        tube("flagpole", [(x, 1.0, -15.4), (x, 3.4, -15.4)], 0.025, gold)
        box("flag", (x + 0.35, 3.05, -15.4), (0.65, 0.5, 0.02), mat(flag_c[k], 0.7, name="hall_flag" + flag_c[k]), bevel=0)


def far_wall(tex_dir):
    for s in (-1, 1):
        x = s * 7.0
        box("door_frame", (x, 1.3, D1 - 0.03), (1.9, 2.6, 0.06), mat("#F4EAD9", 0.5, name="door_frame"), bevel=0.01)
        for q in (-1, 1):
            box("door", (x + q * 0.42, 1.25, D1 - 0.06), (0.8, 2.45, 0.05), mat("#7C5A44", 0.5, var=0.06, name="door_hall"), bevel=0.01)
            box("door_glass", (x + q * 0.42, 1.75, D1 - 0.09), (0.4, 0.8, 0.01), mat("#CFE8F2", 0.15, name="door_glass"), bevel=0)
            box("door_bar", (x + q * 0.42, 1.1, D1 - 0.11), (0.6, 0.05, 0.04), mat("#D9DCE2", 0.3, metal=0.8, name="steel"), bevel=0.01)
        box("exit_sign", (x, 2.85, D1 - 0.05), (0.6, 0.22, 0.06), mat("#46B37B", 0.4, emit=2.0, name="exit"), bevel=0.01)
    C.clock((0, 4.5, D1 - 0.02), facing="-z", r=0.45)

    def poster_txt(t, bg, fg):
        def draw(img, d, font):
            d.rectangle([0, 0, img.width, img.height], fill=bg)
            sz = 140
            while d.textlength(t, font=font(sz, "Nunito")) > img.width - 60:
                sz -= 6
            f = font(sz, "Nunito")
            tw = d.textlength(t, font=f)
            d.text(((img.width - tw) / 2, (img.height - sz) / 2 - 10), t, font=f, fill=fg, stroke_width=3, stroke_fill=fg)
        return draw
    C.poster("team", (0, 3.2, D1 - 0.03), 4.0, 0.9, poster_txt("МЫ — КОМАНДА!", (232, 87, 74), (255, 247, 232)), tex_dir, facing="-z", frame="#F4F1EA", res=250)

    def emblem(img, d, font):
        d.rectangle([0, 0, img.width, img.height], fill=(244, 236, 220))
        d.ellipse([40, 40, img.width - 40, img.height - 40], fill=(63, 127, 217))
        d.ellipse([90, 90, img.width - 90, img.height - 90], fill=(244, 236, 220))
        f = font(150, "Nunito")
        tw = d.textlength("17", font=f)
        d.text(((img.width - tw) / 2, img.height / 2 - 95), "17", font=f, fill=(63, 127, 217), stroke_width=3, stroke_fill=(63, 127, 217))
    for s in (-1, 1):
        C.poster("emblem%d" % (s + 1), (s * 3.6, 3.9, D1 - 0.03), 1.1, 1.1, emblem, tex_dir, facing="-z", frame="#E0B24A", res=300)
    # radiators under the side windows + on the far wall
    rad = mat("#F4F1EA", 0.45, name="radiator")
    for side in (-1, 1):
        for z in WZ:
            for k in range(10):
                box("radiator", (side * (W / 2 - 0.12), 0.6, z - 0.7 + k * 0.155), (0.1, 0.6, 0.1), rad, bevel=0.03, seg=3)


def chairs_along_walls():
    for side in (-1, 1):
        for z in [-11.5 + k * 0.62 for k in range(9)] + [-1.5 + k * 0.62 for k in range(5)]:
            C.chair_wood(side * 10.2, z, rot=-side * math.pi / 2, color="#8C5E3C", seat="#3F7FD9")


def balloons(p, rnd):
    cols = ["#E8574A", "#F2B233", "#3F7FD9", "#46B37B", "#E26D9A", "#9B6BD3"]
    for k in range(7):
        dx, dy, dz = rnd.uniform(-0.45, 0.45), rnd.uniform(0, 0.9), rnd.uniform(-0.3, 0.3)
        c = cols[k % len(cols)]
        q = (p[0] + dx, p[1] + dy, p[2] + dz)
        sphere("balloon", q, 0.26, mat(c, 0.25, name="balloon_" + c), scale=(1, 1.18, 1), seg=20)
        tube("balloon_string", [(q[0], q[1] - 0.3, q[2]), (p[0], 1.0, p[2])], 0.004, mat("#F4F1EA", 0.6, name="cord_w"), seg=4)
    cyl("balloon_weight", (p[0], 0.1, p[2]), 0.1, 0.2, mat("#E0B24A", 0.4, metal=0.5, name="gold_trim"), seg=12)


def build(tex_dir):
    K.reset()
    rnd = random.Random(17)
    wall = mat("#E9DCC6", 0.85, var=0.04, var_scale=1.5, name="wall")
    floor = K.planks_mat("#C9945F", "#9C6B44", width=0.12, length=2.2, name="floor")
    ceil = mat("#F1E9DA", 0.9, name="ceiling")
    xa, xb = C.shell(W, D0, D1, H, wall, floor, ceil, windows=WINS)
    C.wainscot(xa, xb, D0, D1, 1.2, mat("#A9744E", 0.55, var=0.06, var_scale=3, name="wainscot"), rail="#8C5E3C", skirt="#6B4A37",
               walls=("left", "right", "front"))
    wins = [C.window_frames(w, xa, xb, D0, D1, frame="#F7F5F0", split=0.72, curtains="#F2B233") for w in WINS]
    # ceiling beams + lights
    beam = mat("#E2D6C2", 0.8, name="ceiling_beam")
    for z in (-12.0, -6.0, 0.0, 6.0):
        box("ceiling_beam", (0, H - 0.2, z), (W, 0.4, 0.4), beam, bevel=0)
    lamps = []
    for x in (-6.0, 0.0, 6.0):
        for z in (-9.0, -3.0, 3.0):
            lamps.append(C.ceiling_panel(x, H, z, w=1.4, d=0.7, emit=5.0))
    stage(tex_dir)
    far_wall(tex_dir)
    chairs_along_walls()
    for z in (-8.0, -3.5, 1.5, 5.0):
        C.bunting((xa + 0.1, 4.9, z), (xb - 0.1, 4.9, z + 0.3), n=28, sag=0.55)
    for p in ((-9.8, 1.2, 6.6), (9.8, 1.2, 6.6), (-6.8, 1.2, -12.4), (6.8, 1.2, -12.4)):
        balloons(p, rnd)
    C.plant((-10.3, 0, -12.6), 1.6, big=True)
    C.plant((10.3, 0, -12.6), 1.6, big=True)
    # piano at stage left (on the floor)
    pm = mat("#23242E", 0.25, name="piano")
    objs = [box("piano", (0, 0.65, 0), (1.5, 1.3, 0.6), pm, bevel=0.02),
            box("piano_keys", (0, 0.78, 0.4), (1.4, 0.06, 0.22), mat("#F4F1EA", 0.4, name="keys"), bevel=0.005),
            box("piano_stool", (0, 0.25, 0.9), (0.6, 0.5, 0.35), pm, bevel=0.02)]
    K.group(objs, (-8.8, 0, -11.2), math.pi / 2)
    return {
        "name": "hall", "tone": {"exposure": -0.3, "contrast": 1.1, "sat": 1.15}, "bounds": [xa, 0, D0, xb, H, D1],
        "sun": {"dir": [0.78, -0.5, 0.36], "color": "#FFCF96", "strength": 7.0, "angle": 2.5},
        "sky": {"color": "#C9DAEE", "strength": 0.75},
        "windows": wins, "lamps": [], "outside": "day",
        "areas": [{"p": [l[0], H - 0.15, l[2]], "target": [l[0], 0, l[2]], "size": [1.3, 0.6], "w": 160, "color": "#FFF1DC"} for l in lamps],
        "low_density": {"ceiling": 0.3, "ceiling_beam": 0.3, "curtain": 0.6},
    }
