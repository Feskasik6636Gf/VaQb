"""School corridor (day): lockers on both sides, bright window at the far end (sun travels down the corridor),
cross-hall near the camera (x -4..4, z 1.4..4.2) so wide shots from z 3.4 / x -2.5 stay inside.
Kids stand in x -1.6..1.6, z -8..-0.5 — keep that free."""
import math
import random

from .. import kit as K
from ..kit import box, cyl, mat, plane, sphere, tube
from . import common as C

XC, XH = 2.45, 4.0          # corridor half-width, cross-hall half-width
D0, D1, Z1, H = -10.0, 4.2, 1.4, 3.2
WIN = {"wall": "back", "at": 0.0, "w": 2.2, "y0": 1.0, "y1": 2.6}


def locker(i, color, door, rnd):
    """One locker, face at local +z, width 0.6."""
    body = mat(color, 0.45, var=0.05, var_scale=3, name="locker_" + color)
    dm = mat(door, 0.42, var=0.05, var_scale=4, name="locker_door_" + door)
    dark = mat("#2A3040", 0.5, name="locker_vent")
    metal = mat("#D9DCE2", 0.3, metal=0.8, name="locker_metal")
    objs = [box("locker", (0, 1.05, 0), (0.6, 1.9, 0.5), body, bevel=0.01),
            box("locker_door", (0, 1.05, 0.255), (0.54, 1.82, 0.02), dm, bevel=0.006)]
    for k in range(4):
        objs.append(box("locker_vent", (0, 1.72 + k * 0.05, 0.268), (0.3, 0.018, 0.008), dark, bevel=0))
        objs.append(box("locker_vent", (0, 0.36 + k * 0.05, 0.268), (0.3, 0.018, 0.008), dark, bevel=0))
    objs += [box("locker_handle", (0.19, 1.05, 0.28), (0.04, 0.18, 0.03), metal, bevel=0.008),
             box("locker_plate", (0, 1.52, 0.268), (0.14, 0.06, 0.006), mat("#F4F1EA", 0.6, name="locker_plate"), bevel=0)]
    if rnd.random() < 0.25:   # a sticker / note on some doors
        c = rnd.choice(C.PALETTE)
        objs.append(box("sticker", (rnd.uniform(-0.15, 0.1), rnd.uniform(1.1, 1.4), 0.268), (0.12, 0.12, 0.004), mat(c, 0.7, name="sticker_" + c), bevel=0, rz=rnd.uniform(-0.3, 0.3)))
    return objs


def locker_run(side, z_from, n, rnd, scheme):
    """n lockers along the wall x = side*XC, starting at z_from going -z, facing the corridor."""
    x = side * (XC - 0.26)
    rot = -side * math.pi / 2
    for i in range(n):
        body, door = scheme[(i // 4) % len(scheme)]
        K.group(locker(i, body, door, rnd), (x, 0, z_from - i * 0.61), rot)
    # plinth + top cap for the run
    z0, z1 = z_from - (n - 1) * 0.61 - 0.3, z_from + 0.3
    box("locker_plinth", (x, 0.05, (z0 + z1) / 2), (0.5, 0.1, z1 - z0), mat("#3A3D46", 0.6, name="plinth"), bevel=0.005)
    box("locker_cap", (x - side * 0.01, 2.03, (z0 + z1) / 2), (0.54, 0.05, z1 - z0 + 0.02), mat("#E9E3D6", 0.5, name="locker_cap"), bevel=0.008)


def walls(wall, floor, ceil, stripe):
    zc = (D0 + D1) / 2
    box("floor", (0, -0.05, zc), (2 * XH, 0.1, D1 - D0), floor, bevel=0)
    box("ceiling", (0, H + 0.05, zc), (2 * XH, 0.1, D1 - D0), ceil, bevel=0)
    t = 0.16
    C._wall("wall_back", "x", D0, -XC - t, XC + t, H, t, [(WIN["at"], WIN["w"], WIN["y0"], WIN["y1"])], wall, inward=+1)
    C._wall("wall_front", "x", D1, -XH - t, XH + t, H, t, [], wall, inward=-1)
    for s in (-1, 1):
        C._wall("wall_side", "z", s * XC, D0, Z1, H, t, [], wall, inward=-s)
        C._wall("wall_side", "z", s * XH, Z1, D1, H, t, [], wall, inward=-s)
        # wall between corridor and cross-hall (facing +z)
        box("wall_cross", (s * (XC + XH) / 2, H / 2, Z1 - t / 2), (XH - XC + t, H, t), wall, bevel=0)
        # colour band above lockers
        box("stripe", (s * (XC - 0.005), 2.22, (D0 + Z1) / 2), (0.01, 0.12, Z1 - D0), stripe, bevel=0)
        box("stripe", (s * (XH - 0.005), 2.22, (Z1 + D1) / 2), (0.01, 0.12, D1 - Z1), stripe, bevel=0)
        box("stripe", (s * (XC + XH) / 2, 2.22, Z1 + 0.005), (XH - XC, 0.12, 0.01), stripe, bevel=0)
    box("stripe", (0, 2.22, D0 + 0.005), (2 * XC, 0.12, 0.01), stripe, bevel=0)
    box("stripe", (0, 2.22, D1 - 0.005), (2 * XH, 0.12, 0.01), stripe, bevel=0)
    # skirting
    sk = mat("#3E5F58", 0.6, name="skirt")
    for s in (-1, 1):
        box("skirt", (s * (XH - 0.01), 0.06, (Z1 + D1) / 2), (0.02, 0.12, D1 - Z1), sk, bevel=0)
        box("skirt", (s * (XC + XH) / 2, 0.06, Z1 + 0.01), (XH - XC, 0.12, 0.02), sk, bevel=0)
    box("skirt", (0, 0.06, D1 - 0.01), (2 * XH, 0.12, 0.02), sk, bevel=0)


def trophy_case(p):
    wood = mat("#B9874F", 0.45, var=0.06, name="trophy_wood")
    glass = mat("#CFE8F2", 0.15, name="trophy_glass")
    gold = mat("#F2B233", 0.25, metal=0.85, name="gold")
    objs = [box("case", (0, 0.45, 0), (0.45, 0.9, 1.3), wood, bevel=0.01),
            box("case_back", (0.2, 1.45, 0), (0.05, 1.1, 1.3), wood, bevel=0.005),
            box("case_top", (0, 2.02, 0), (0.47, 0.05, 1.32), wood, bevel=0.008),
            box("case_shelf", (0, 1.45, 0), (0.4, 0.03, 1.26), glass, bevel=0)]
    for zz in (-0.64, 0.64):
        objs.append(box("case_post", (0, 1.45, zz), (0.45, 1.1, 0.03), wood, bevel=0.004))
    for k, zz in enumerate((-0.4, 0, 0.4)):
        objs.append(cyl("cup", (0.02, 1.02 + 0.06, zz), 0.05, 0.14, gold, r2=0.1, seg=20))
        objs.append(cyl("cup_base", (0.02, 0.94, zz), 0.07, 0.06, mat("#3A3D46", 0.5), seg=16))
        objs.append(cyl("cup2", (0.02, 1.52 + 0.06 * (k % 2), zz + 0.15), 0.04, 0.1 + 0.04 * (k % 2), gold, r2=0.08, seg=20))
    objs.append(sphere("ball_trophy", (0.02, 1.62, -0.22), 0.07, gold))
    objs.append(box("medal_board", (0.17, 1.75, 0.05), (0.02, 0.3, 0.6), mat("#2E3350", 0.6), bevel=0.004))
    K.group(objs, p)


def bench(p, rot=0.0):
    wood = mat("#8C5E3C", 0.5, var=0.08, var_scale=3, name="bench_wood")
    leg = mat("#3A3D46", 0.4, metal=0.5, name="bench_leg")
    objs = []
    for k in range(3):
        objs.append(box("bench_slat", (-0.12 + k * 0.12, 0.44, 0), (0.1, 0.04, 1.6), wood, bevel=0.008))
    for zz in (-0.65, 0.65):
        objs.append(box("bench_leg", (0, 0.21, zz), (0.34, 0.42, 0.05), leg, bevel=0.006))
    objs.append(box("bag", (0.02, 0.62, 0.3), (0.3, 0.32, 0.18), mat("#E8574A", 0.75, name="bag_red"), bevel=0.06, seg=4, rot=0.3))
    K.group(objs, p, rot)


def posters(tex_dir):
    def club(text, bg, fg, sub=None):
        def draw(img, d, font):
            d.rectangle([0, 0, img.width, img.height], fill=bg)
            d.rounded_rectangle([20, 20, img.width - 20, img.height - 20], 18, outline=fg, width=6)
            sz = 90
            while d.textlength(text, font=font(sz, "Nunito")) > img.width - 70:
                sz -= 4
            f = font(sz, "Nunito")
            tw = d.textlength(text, font=f)
            d.text(((img.width - tw) / 2, img.height * 0.36), text, font=f, fill=fg, stroke_width=2, stroke_fill=fg)
            if sub:
                f2 = font(40)
                tw = d.textlength(sub, font=f2)
                d.text(((img.width - tw) / 2, img.height * 0.6), sub, font=f2, fill=fg)
        return draw

    def banner(img, d, font):
        d.rectangle([0, 0, img.width, img.height], fill=(232, 87, 74))
        f = font(150, "Nunito")
        t = "ШКОЛА №17"
        tw = d.textlength(t, font=f)
        d.text(((img.width - tw) / 2, 18), t, font=f, fill=(255, 247, 232), stroke_width=3, stroke_fill=(255, 247, 232))

    C.poster("school", (0, 2.92, D0 + 0.03), 2.4, 0.42, banner, tex_dir, frame="#B8443A")
    items = [("КРУЖОК", (242, 178, 51), (46, 51, 80), "по средам"), ("ТИХО!", (232, 87, 74), (255, 255, 255), None),
             ("ОЛИМП.", (255, 255, 255), (63, 127, 217), "математика"), ("ХОР", (159, 227, 210), (46, 51, 80), "в 15:00")]
    for i, (zz, side) in enumerate([(0.4, -1), (-2.1, 1), (-4.5, -1), (-6.9, 1)]):
        t, bg, fg, sub = items[i]
        C.poster("club%d" % i, (side * (XC - 0.02), 2.62, zz), 0.56, 0.7, club(t, bg, fg, sub), tex_dir,
                 facing="x" if side < 0 else "-x", frame="#F4F1EA")

    def board(img, d, font):
        d.rectangle([0, 0, img.width, img.height], fill=(200, 150, 96))
        cols = [(255, 255, 255), (255, 232, 140), (159, 227, 210), (255, 196, 196), (190, 214, 255)]
        k = 0
        for x in range(30, img.width - 120, 150):
            for y in range(30, img.height - 130, 160):
                c = cols[k % len(cols)]
                d.rectangle([x, y + (k % 3) * 8, x + 120, y + 130], fill=c)
                for ln in range(4):
                    d.line([x + 14, y + 30 + ln * 22, x + 100, y + 30 + ln * 22], fill=(120, 120, 130), width=4)
                d.ellipse([x + 52, y - 4, x + 68, y + 12], fill=(232, 87, 74))
                k += 1
    for s in (-1, 1):
        C.poster("board%d" % (s + 1), (s * (XC + XH) / 2, 1.55, Z1 + 0.02), 1.2, 0.9, board, tex_dir, frame="#8C5E3C")


def build(tex_dir):
    K.reset()
    rnd = random.Random(7)
    wall = mat("#F0E6D2", 0.85, var=0.04, var_scale=1.5, name="wall")
    floor = K.tiles_mat("#E6E2DA", "#D6CFC2", "#B9B2A6", size=0.5, name="floor")
    ceil = mat("#F7F4EE", 0.9, name="ceiling")
    walls(wall, floor, ceil, mat("#F2B233", 0.6, name="stripe"))
    C.window_frames(WIN, -XC, XC, D0, D1)
    wi = C.window_info(WIN, -XC, XC, D0, D1)
    mustard, teal = ("#D9A23C", "#E7B24A"), ("#3E9C8F", "#46AC9E")
    locker_run(-1, 0.6, 6, rnd, [mustard, teal])
    C.door((-XC, 0, -3.65), facing="x", w=1.0, color="#B97A4E")
    locker_run(-1, -4.6, 6, rnd, [teal, mustard])
    locker_run(1, 0.6, 8, rnd, [teal, mustard])
    C.door((XC, 0, -4.95), facing="-x", w=1.0, color="#B97A4E")
    locker_run(1, -5.95, 3, rnd, [mustard])
    trophy_case((XC - 0.3, 0, -8.6))
    rad = mat("#F4F1EA", 0.45, name="radiator")
    for k in range(9):
        box("radiator", (-0.6 + k * 0.15, 0.55, D0 + 0.12), (0.1, 0.6, 0.1), rad, bevel=0.03, seg=3)
    bench((-1.72, 0, -9.1))
    C.plant((-1.9, 0, -7.9), 1.3, big=True)
    box("extinguisher_box", (XC - 0.06, 1.0, -7.45), (0.1, 0.6, 0.3), mat("#F4F1EA", 0.5), bevel=0.01)
    cyl("extinguisher", (XC - 0.15, 0.55, -7.45), 0.08, 0.5, mat("#E8574A", 0.35, name="red_gloss"), seg=20)
    posters(tex_dir)
    # floor runner + door mats
    box("runner", (0, 0.004, -4.2), (1.2, 0.008, 11.0), mat("#D2C9B8", 0.8, var=0.05, var_scale=8, name="runner"), bevel=0)
    # ceiling lights along the corridor + two in the cross-hall
    lamps = [C.ceiling_panel(0, H, z, w=0.54, d=1.14, emit=5.0) for z in (1.0, -2.0, -5.0, -8.0)]
    lamps += [C.ceiling_panel(s * 3.2, H, 2.8, w=0.54, d=1.14, emit=5.0) for s in (-1, 1)]
    # bunting across the corridor
    for z in (-1.0, -6.0):
        C.bunting((-XC + 0.05, 2.75, z), (XC - 0.05, 2.75, z + 0.4), n=12, sag=0.22)
    # cross-hall: water fountain, plant, wall clock
    fm = mat("#D9DCE2", 0.3, metal=0.7, name="fountain")
    box("fountain", (3.6, 0.85, 2.4), (0.45, 0.12, 0.4), fm, bevel=0.03, seg=3)
    box("fountain_post", (3.75, 0.42, 2.4), (0.12, 0.8, 0.22), fm, bevel=0.01)
    C.plant((-3.5, 0, 2.0), 1.4, big=True)
    C.clock((-3.2, 2.55, Z1 + 0.01), r=0.2)
    sky, sky_s = C.sky_tint("day")
    return {
        "name": "corridor", "tone": {"exposure": -0.35, "contrast": 1.12, "sat": 1.18}, "bounds": [-XH, 0, D0, XH, H, D1],
        "sun": {"dir": [0.22, -0.4, 0.89], "color": "#FFC98E", "strength": 8.0, "angle": 2.5},
        "sky": {"color": sky, "strength": sky_s},
        "windows": [wi], "lamps": [], "outside": "day",
        "areas": [{"p": [l[0], H - 0.15, l[2]], "target": [l[0], 0, l[2]], "size": [0.5, 1.1], "w": 70, "color": "#FFF4E2"} for l in lamps],
    }
