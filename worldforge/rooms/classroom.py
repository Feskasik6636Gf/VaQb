"""Classroom: same layout as the skill's Classroom (desks x=-3.3+2.2k, z=-4.2+1.9r; board on the back wall z=-8;
windows on the right wall), rebuilt with real props: metal-frame desks, plastic chairs, radiators, shelves, plants."""
import math
import os
import random

from .. import kit as K
from ..kit import box, cyl, plane, sphere, tube, mat

W, D0, D1, H = 11.0, -8.0, 3.2, 3.6          # x -5.5..5.5, z -8..3.2
WIN_Z = (-6.0, -3.4, -0.8)                    # window centres on the right wall
WIN_W, SILL, WIN_TOP = 1.9, 0.92, 2.75


def desk_positions():
    return [(-3.3 + k * 2.2, -4.2 + r * 1.9) for r in range(3) for k in range(4)]


def seats():
    out = []
    for x, z in desk_positions():
        for s in (-0.38, 0.38):
            out.append({"x": round(x + s, 3), "z": round(z + 0.62, 3), "rotY": math.pi, "seat_y": 0.45})
    return out


def shell(tex_dir):
    wall = mat("#F0E6D2", 0.85, var=0.05, var_scale=1.5, name="wall")
    wains = mat("#5E9E8E", 0.6, var=0.04, var_scale=2.0, name="wainscot")
    trim = mat("#F6F2EA", 0.5, name="trim")
    floor = K.tiles_mat("#D9D2C3", "#CFC6B5", "#A79E8E", size=0.5, rough=0.35, name="floor")
    ceil = K.tiles_mat("#F4F2EC", "#F1EFE8", "#CFCBC2", size=0.6, rough=0.9, name="ceiling", var=0.02)
    t = 0.16
    x0, x1 = -W / 2, W / 2
    L = D1 - D0
    zc = (D0 + D1) / 2
    box("floor", (0, -0.05, zc), (W, 0.1, L), floor, bevel=0)
    box("ceiling", (0, H + 0.05, zc), (W, 0.1, L), ceil, bevel=0)
    box("wall_back", (0, H / 2, D0 - t / 2), (W + 2 * t, H, t), wall, bevel=0)
    box("wall_front", (0, H / 2, D1 + t / 2), (W + 2 * t, H, t), wall, bevel=0)
    box("wall_left", (x0 - t / 2, H / 2, zc), (t, H, L), wall, bevel=0)
    # right wall with window openings
    zs = sorted(WIN_Z)
    edges = [D0] + [e for z in zs for e in (z - WIN_W / 2, z + WIN_W / 2)] + [D1]
    for i in range(0, len(edges), 2):
        a, b = edges[i], edges[i + 1]
        box("wall_right_pier", (x1 + t / 2, H / 2, (a + b) / 2), (t, H, b - a), wall, bevel=0)
    for z in zs:
        box("wall_right_low", (x1 + t / 2, SILL / 2, z), (t, SILL, WIN_W), wall, bevel=0)
        box("wall_right_top", (x1 + t / 2, (WIN_TOP + H) / 2, z), (t, H - WIN_TOP, WIN_W), wall, bevel=0)
    # wainscot panels + rail + skirting on all walls (skip window openings above sill — they start at 0.92)
    hw = 1.05
    box("wains_back", (0, hw / 2, D0 + 0.012), (W, hw, 0.024), wains, bevel=0.004)
    box("wains_front", (0, hw / 2, D1 - 0.012), (W, hw, 0.024), wains, bevel=0.004)
    box("wains_left", (x0 + 0.012, hw / 2, zc), (0.024, hw, L), wains, bevel=0.004)
    box("wains_right", (x1 - 0.012, hw / 2 - 0.07, zc), (0.024, hw - 0.14, L), wains, bevel=0.004)
    for (p, s) in [((0, hw, D0 + 0.03), (W, 0.05, 0.05)), ((0, hw, D1 - 0.03), (W, 0.05, 0.05)),
                   ((x0 + 0.03, hw, zc), (0.05, 0.05, L))]:
        box("rail", p, s, trim, bevel=0.01)
    for (p, s) in [((0, 0.05, D0 + 0.03), (W, 0.1, 0.03)), ((0, 0.05, D1 - 0.03), (W, 0.1, 0.03)),
                   ((x0 + 0.03, 0.05, zc), (0.03, 0.1, L)), ((x1 - 0.03, 0.05, zc), (0.03, 0.1, L))]:
        box("skirting", p, s, mat("#3E5F58", 0.5, name="skirt"), bevel=0.005)
    # windows: frames, mullions, sills, radiators
    frame = mat("#F7F5F0", 0.4, name="window_frame")
    rad = mat("#EDEBE6", 0.45, name="radiator")
    for z in zs:
        hgt = WIN_TOP - SILL
        yc = (WIN_TOP + SILL) / 2
        for dz in (-WIN_W / 2, 0, WIN_W / 2):
            box("win_v", (x1 + 0.02, yc, z + dz), (0.09, hgt, 0.07), frame, bevel=0.01)
        for y in (SILL, SILL + hgt * 0.68, WIN_TOP):
            box("win_h", (x1 + 0.02, y, z), (0.09, 0.07, WIN_W), frame, bevel=0.01)
        box("sill", (x1 - 0.08, SILL - 0.02, z), (0.3, 0.05, WIN_W + 0.2), frame, bevel=0.012)
        # radiator: fins
        n = 14
        for i in range(n):
            box("rad_fin", (x1 - 0.12, 0.47, z - 0.6 + i * (1.2 / (n - 1))), (0.08, 0.5, 0.055), rad, bevel=0.018, seg=3)
        tube("rad_pipe", [(x1 - 0.12, 0.2, z - 0.66), (x1 - 0.12, 0.2, z + 0.66)], 0.018, rad)
        tube("rad_pipe", [(x1 - 0.12, 0.74, z - 0.66), (x1 - 0.12, 0.74, z + 0.66)], 0.018, rad)
    # ceiling light panels (emissive) + projector
    panel = mat("#FFF8EA", 0.3, emit=6.0, name="lamp")
    rim = mat("#D8D8DA", 0.4, metal=0.2, name="lamp_rim")
    lamps = []
    for x in (-2.4, 0.8, 3.6):
        for z in (-5.5, -2.5, 0.5):
            box("lamp_rim", (x, H - 0.03, z), (1.24, 0.05, 0.64), rim, bevel=0.01)
            box("lamp", (x, H - 0.058, z), (1.14, 0.012, 0.54), panel, bevel=0)
            lamps.append((x, H - 0.1, z))
    return lamps


def board(tex_dir):
    def draw(img, d, font):
        d.rectangle([0, 0, img.width, img.height], fill=(46, 74, 66))
        rnd = random.Random(4)
        for _ in range(900):   # chalk dust
            x, y = rnd.randrange(img.width), rnd.randrange(img.height)
            d.point((x, y), fill=(70, 98, 90))
        f, f2 = font(96, "Caveat"), font(80, "Caveat")
        chalk = (236, 240, 232)
        d.text((80, 50), "Домашнее задание", font=f, fill=chalk)
        d.text((80, 170), "§ 14, упр. 3–7", font=f2, fill=chalk)
        d.text((80, 300), "x² + 2x − 8 = 0", font=f2, fill=(246, 214, 120))
        cx, cy, r = 1240, 250, 140
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=chalk, width=7)
        d.line([cx - r, cy, cx + r, cy], fill=chalk, width=6)
        d.text((cx - 90, cy + r + 20), "S = πr²", font=font(70), fill=chalk)
    p = K.paint("board", 1600, 620, draw, tex_dir)
    wood = mat("#8A5A36", 0.5, var=0.08, name="wood_dark")
    box("board_frame", (-0.6, 2.0, D0 + 0.03), (4.3, 1.75, 0.05), wood, bevel=0.015)
    plane("board", (-0.6, 2.0, D0 + 0.058), 4.1, 1.59, K.image_mat(p, 0.85, "board_img"))
    box("board_tray", (-0.6, 1.12, D0 + 0.1), (4.1, 0.04, 0.14), wood, bevel=0.01)
    for i, c in enumerate(["#F4F1EA", "#F6D778", "#F4F1EA"]):
        cyl("chalk", (-1.8 + i * 0.12, 1.155, D0 + 0.12), 0.012, 0.09, mat(c, 0.9), axis="x", seg=8)
    box("eraser", (-0.2, 1.165, D0 + 0.1), (0.16, 0.045, 0.06), mat("#3A3A48", 0.8), bevel=0.01)


def posters(tex_dir):
    def atom(img, d, font):
        d.rectangle([0, 0, img.width, img.height], fill=(247, 240, 222))
        cx, cy = img.width // 2, 230
        import math as m
        for i in range(3):
            pts = []
            for t in range(0, 361, 6):
                a = m.radians(t)
                x, y = 170 * m.cos(a), 60 * m.sin(a)
                r = i * 1.05
                pts.append((cx + x * m.cos(r) - y * m.sin(r), cy + x * m.sin(r) + y * m.cos(r)))
            d.line(pts, fill=(63, 127, 217), width=10)
        d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(232, 87, 74))
        d.text((cx - 105, 440), "АТОМ", font=font(80), fill=(46, 51, 80), stroke_width=3, stroke_fill=(46, 51, 80))

    def planets(img, d, font):
        d.rectangle([0, 0, img.width, img.height], fill=(38, 52, 107))
        for col, x, y, r in [((242, 178, 51), 120, 280, 80), ((92, 198, 232), 260, 190, 34), ((232, 87, 74), 340, 340, 44), ((126, 209, 122), 210, 420, 24)]:
            d.ellipse([x - r, y - r, x + r, y + r], fill=col)
        d.text((50, 40), "СОЛНЕЧНАЯ", font=font(52), fill=(250, 246, 236), stroke_width=2, stroke_fill=(250, 246, 236))
        d.text((50, 100), "СИСТЕМА", font=font(52), fill=(250, 246, 236), stroke_width=2, stroke_fill=(250, 246, 236))

    def abc(img, d, font):
        d.rectangle([0, 0, img.width, img.height], fill=(250, 246, 236))
        cols = [(232, 87, 74), (63, 127, 217), (70, 179, 123), (242, 178, 51), (155, 107, 211)]
        for i, ch in enumerate("АБВГДЕЖЗИК"):
            d.text((28 + (i % 5) * 86, 14 + (i // 5) * 118), ch, font=font(84), fill=cols[i % 5], stroke_width=3, stroke_fill=cols[i % 5])

    def map_(img, d, font):
        d.rectangle([0, 0, img.width, img.height], fill=(120, 182, 222))
        rnd = random.Random(2)
        for _ in range(9):
            x, y = rnd.randrange(60, img.width - 60), rnd.randrange(60, img.height - 60)
            pts = [(x + 90 * math.cos(a) * rnd.uniform(0.5, 1.4), y + 70 * math.sin(a) * rnd.uniform(0.5, 1.3)) for a in [i * 0.7 for i in range(9)]]
            d.polygon(pts, fill=[(126, 196, 110), (214, 196, 120), (160, 206, 120)][rnd.randrange(3)])

    frame = mat("#2E3350", 0.5, name="poster_frame")
    for name, fn, p, w, h, facing in [
        ("atom", atom, (3.7, 2.0, D0 + 0.03), 1.0, 1.3, "z"),
        ("planets", planets, (-4.15, 2.05, D0 + 0.03), 1.0, 1.3, "z"),
        ("abc", abc, (1.95, 1.95, D0 + 0.03), 0.9, 0.5, "z"),
        ("map", map_, (-5.47, 2.05, -6.0), 1.8, 1.2, "x"),
    ]:
        path = K.paint("poster_" + name, int(w * 500), int(h * 500), fn, tex_dir)
        if facing == "z":
            box("poster_frame", (p[0], p[1], p[2] - 0.005), (w + 0.06, h + 0.06, 0.02), frame, bevel=0.005)
            plane("poster", (p[0], p[1], p[2] + 0.008), w, h, K.image_mat(path, 0.8))
        else:
            box("poster_frame", (p[0] - 0.005, p[1], p[2]), (0.02, h + 0.06, w + 0.06), frame, bevel=0.005)
            plane("poster", (p[0] + 0.008, p[1], p[2]), w, h, K.image_mat(path, 0.8), facing="x")
    # clock
    cyl("clock_rim", (2.65, 2.95, D0 + 0.04), 0.24, 0.05, mat("#2E3350", 0.4), axis="z", seg=40)
    cyl("clock_face", (2.65, 2.95, D0 + 0.067), 0.21, 0.006, mat("#FBF8F0", 0.5), axis="z", seg=40, bevel=0)
    box("hand", (2.69, 2.98, D0 + 0.075), (0.11, 0.016, 0.006), mat("#222228", 0.5), rz=0.5, bevel=0)
    box("hand", (2.65, 3.02, D0 + 0.078), (0.012, 0.15, 0.006), mat("#222228", 0.5), bevel=0)
    # cork board with notes (left wall)
    box("cork", (-5.47, 1.75, -0.6), (0.03, 0.9, 1.4), mat("#C49A6C", 0.9, var=0.12, var_scale=40), bevel=0.005)
    rnd = random.Random(9)
    for i in range(7):
        c = ["#F7E37A", "#9FD8F0", "#F5A7B8", "#FFFFFF", "#B9E59A"][i % 5]
        box("note", (-5.45, 1.5 + rnd.uniform(0, 0.5), -1.1 + i * 0.16 + rnd.uniform(-0.03, 0.03)), (0.004, 0.16, 0.13), mat(c, 0.9), bevel=0, rx=rnd.uniform(-0.15, 0.15))


def student_desk(x, z, rnd, paper, items):
    top = mat("#E3C79A", 0.5, var=0.06, var_scale=3, name="desk_top")
    edge = mat("#B98E5E", 0.5, name="desk_edge")
    metal = mat("#7C8594", 0.35, metal=0.6, name="metal")
    w, d, h = 1.3, 0.6, 0.74
    objs = [box("desk_top", (0, h - 0.015, 0), (w, 0.03, d), top, bevel=0.008),
            box("desk_edge", (0, h - 0.035, 0), (w - 0.02, 0.012, d - 0.02), edge, bevel=0.004),
            box("desk_shelf", (0, h - 0.17, -0.06), (w - 0.12, 0.012, d - 0.2), metal, bevel=0.003),
            box("desk_shelf_back", (0, h - 0.11, -0.25), (w - 0.12, 0.12, 0.01), metal, bevel=0.003)]
    for sx in (-1, 1):
        lx = sx * (w / 2 - 0.06)
        objs.append(tube("desk_leg", [(lx, 0.02, -d / 2 + 0.05), (lx, h - 0.04, -d / 2 + 0.05)], 0.016, metal))
        objs.append(tube("desk_leg", [(lx, 0.02, d / 2 - 0.05), (lx, h - 0.04, d / 2 - 0.05)], 0.016, metal))
        objs.append(tube("desk_foot", [(lx, 0.025, -d / 2 + 0.02), (lx, 0.025, d / 2 - 0.02)], 0.018, metal))
        objs.append(tube("desk_rail", [(lx, h - 0.05, -d / 2 + 0.05), (lx, h - 0.05, d / 2 - 0.05)], 0.012, metal))
    objs.append(tube("desk_bar", [(-w / 2 + 0.06, 0.3, -d / 2 + 0.05), (w / 2 - 0.06, 0.3, -d / 2 + 0.05)], 0.012, metal))
    # things on the desk
    for s in (-0.32, 0.32):
        k = rnd.random()
        if k < 0.55:
            objs.append(box("paper", (s + rnd.uniform(-0.05, 0.05), h + 0.002, 0.05), (0.21, 0.003, 0.29), paper, bevel=0, rot=rnd.uniform(-0.25, 0.25)))
        if k > 0.3:
            c = rnd.choice(items)
            objs.append(box("notebook", (s + rnd.uniform(-0.1, 0.1), h + 0.012, -0.12), (0.17, 0.018, 0.23), mat(c, 0.7), bevel=0.004, rot=rnd.uniform(-0.4, 0.4)))
        if rnd.random() < 0.4:
            objs.append(cyl("pencil", (s + 0.1, h + 0.006, 0.12), 0.0045, 0.17, mat(rnd.choice(["#F2B233", "#E8574A", "#3F7FD9"]), 0.5), axis="x", seg=6, rot=rnd.uniform(-0.6, 0.6)))
        if rnd.random() < 0.25:
            objs.append(box("pencil_case", (s - 0.12, h + 0.025, -0.2), (0.2, 0.05, 0.07), mat(rnd.choice(items), 0.6), bevel=0.02, seg=3, rot=rnd.uniform(-0.3, 0.3)))
    K.group(objs, (x, 0, z))


def chair(x, z, color, rnd):
    shellm = mat(color, 0.45, name="chair_" + color)
    metal = mat("#7C8594", 0.35, metal=0.6, name="metal")
    sh = 0.44
    objs = [box("seat", (0, sh - 0.015, 0), (0.4, 0.03, 0.39), shellm, bevel=0.012, seg=3),
            box("back", (0, sh + 0.28, 0.19), (0.38, 0.24, 0.025), shellm, bevel=0.01, seg=3, rx=-0.12)]
    for sx in (-1, 1):
        objs.append(tube("leg", [(sx * 0.17, 0.0, -0.17), (sx * 0.17, sh - 0.03, -0.15)], 0.011, metal))
        objs.append(tube("leg", [(sx * 0.17, 0.0, 0.18), (sx * 0.17, sh - 0.03, 0.16), (sx * 0.17, sh + 0.16, 0.2)], 0.011, metal))
    K.group(objs, (x, 0, z), rot=rnd.uniform(-0.08, 0.08))


def backpack(x, z, color, rot):
    m = mat(color, 0.75, var=0.05, var_scale=10)
    dark = mat("#2E3040", 0.7, name="strap")
    objs = [box("bag", (0, 0.2, 0), (0.32, 0.4, 0.17), m, bevel=0.06, seg=4),
            box("bag_pocket", (0, 0.14, 0.09), (0.24, 0.18, 0.06), m, bevel=0.03, seg=3),
            box("bag_top", (0, 0.4, -0.02), (0.2, 0.04, 0.08), dark, bevel=0.015)]
    objs.append(tube("strap", [(-0.08, 0.38, -0.09), (-0.09, 0.2, -0.12), (-0.08, 0.04, -0.09)], 0.016, dark))
    objs.append(tube("strap", [(0.08, 0.38, -0.09), (0.09, 0.2, -0.12), (0.08, 0.04, -0.09)], 0.016, dark))
    K.group(objs, (x, 0, z), rot=rot)


def teacher_corner():
    wood = mat("#A9744E", 0.5, var=0.08, var_scale=3, name="wood_mid")
    dark = mat("#7C5236", 0.5, name="wood_dark2")
    x, z = -3.6, -6.7
    objs = [box("tdesk_top", (0, 0.76, 0), (1.8, 0.04, 0.85), wood, bevel=0.01),
            box("tdesk_ped", (-0.62, 0.37, 0), (0.5, 0.74, 0.78), dark, bevel=0.01),
            box("tdesk_ped", (0.62, 0.37, 0), (0.5, 0.74, 0.78), dark, bevel=0.01),
            box("tdesk_modesty", (0, 0.45, -0.36), (0.8, 0.6, 0.03), dark, bevel=0.005)]
    for i in range(3):
        for sx in (-0.62, 0.62):
            objs.append(box("drawer", (sx, 0.6 - i * 0.22, 0.395), (0.44, 0.19, 0.02), wood, bevel=0.006))
            objs.append(box("knob", (sx, 0.6 - i * 0.22, 0.415), (0.08, 0.018, 0.018), mat("#D8D2C4", 0.3, metal=0.7), bevel=0.006))
    # laptop, books, apple, mug, globe
    objs += [box("laptop", (0.25, 0.79, 0.05), (0.38, 0.018, 0.26), mat("#BFC4CC", 0.3, metal=0.5), bevel=0.006),
             box("laptop_lid", (0.25, 0.92, -0.08), (0.38, 0.25, 0.012), mat("#BFC4CC", 0.3, metal=0.5), bevel=0.004, rx=0.25)]
    for i, c in enumerate(["#E8574A", "#3F7FD9", "#F2B233", "#46B37B"]):
        objs.append(box("book", (-0.45, 0.8 + i * 0.045, -0.05), (0.26, 0.04, 0.34), mat(c, 0.7), bevel=0.006, rot=i * 0.12))
    objs.append(sphere("apple", (-0.1, 0.83, 0.2), 0.055, mat("#D93A3A", 0.35)))
    objs.append(cyl("apple_stem", (-0.1, 0.9, 0.2), 0.005, 0.03, mat("#5A3A22", 0.8), seg=6))
    objs.append(cyl("mug", (0.62, 0.83, 0.18), 0.045, 0.1, mat("#F4F1EA", 0.3), seg=20))
    objs.append(cyl("globe_base", (-0.75, 0.79, 0.15), 0.08, 0.025, dark, seg=20))
    objs.append(tube("globe_arm", [(-0.75, 0.8, 0.15), (-0.75, 0.95, 0.15)], 0.008, mat("#C9A64A", 0.3, metal=0.8)))
    objs.append(sphere("globe", (-0.75, 1.03, 0.15), 0.13, mat("#4E8FD4", 0.4)))
    K.group(objs, (x, 0, z))
    # teacher chair (office)
    ch = mat("#2E3350", 0.6, name="office_chair")
    metal = mat("#3A3D46", 0.35, metal=0.6, name="metal_dark")
    objs = [box("oc_seat", (0, 0.5, 0), (0.5, 0.08, 0.48), ch, bevel=0.03, seg=3),
            box("oc_back", (0, 0.88, -0.24), (0.46, 0.55, 0.06), ch, bevel=0.03, seg=3),
            cyl("oc_post", (0, 0.27, 0), 0.025, 0.42, metal, seg=12)]
    for i in range(5):
        a = i * 2 * math.pi / 5
        objs.append(tube("oc_leg", [(0, 0.06, 0), (0.28 * math.cos(a), 0.05, 0.28 * math.sin(a))], 0.016, metal))
        objs.append(sphere("oc_wheel", (0.28 * math.cos(a), 0.03, 0.28 * math.sin(a)), 0.03, metal))
    K.group(objs, (x + 0.1, 0, z - 0.75), rot=0.4)


tex_dir_g = [""]


def side_furniture():
    rnd2 = random.Random(21)
    wood = mat("#A9744E", 0.5, var=0.08, var_scale=3, name="wood_mid")
    dark = mat("#7C5236", 0.5, name="wood_dark2")
    rnd = random.Random(5)
    # bookshelf on the left wall
    x, z = -5.15, -3.0
    for dz in (-0.83, 0.83):
        box("shelf_side", (x, 1.0, z + dz), (0.55, 2.0, 0.04), dark, bevel=0.008)
    box("shelf_top", (x, 1.99, z), (0.58, 0.04, 1.74), dark, bevel=0.008)
    box("shelf_back", (x - 0.26, 1.0, z), (0.03, 1.98, 1.66), wood, bevel=0.004)
    for y in (0.08, 0.55, 1.02, 1.49, 1.94):
        box("shelf_board", (x + 0.02, y, z), (0.5, 0.03, 1.6), wood, bevel=0.006)
    cols = ["#E8574A", "#3F7FD9", "#F2B233", "#46B37B", "#9B6BD3", "#3FB6A8", "#F08A3C", "#E26D9A", "#F4F1EA", "#5C6B8A"]
    for y in (0.1, 0.57, 1.04, 1.51):
        zz = z - 0.75
        while zz < z + 0.72:
            t = rnd.uniform(0.03, 0.07)
            hgt = rnd.uniform(0.25, 0.38)
            if rnd.random() < 0.08:
                zz += 0.1
                continue
            lean = rnd.uniform(-0.15, 0.15) if rnd.random() < 0.15 else 0
            box("book", (x + 0.05, y + hgt / 2 + 0.01, zz + t / 2), (0.22, hgt, t), mat(rnd.choice(cols), 0.7), bevel=0.004, rx=lean)
            zz += t + 0.004
    # low cabinet + plant + trash bin
    box("cabinet", (-5.2, 0.45, -6.6), (0.6, 0.9, 1.4), wood, bevel=0.012)
    for dz in (-0.35, 0.35):
        box("cab_door", (-4.89, 0.45, -6.6 + dz), (0.02, 0.8, 0.66), dark, bevel=0.006)
    pot = mat("#C9714B", 0.6, name="pot")
    leaf = mat("#4F9E5A", 0.55, var=0.12, var_scale=8, name="leaf")
    leaf2 = mat("#3E8650", 0.55, name="leaf2")

    def plant(p, s=1.0, big=False):
        objs = [cyl("pot", (0, 0.13 * s, 0), 0.12 * s, 0.26 * s, pot, r2=0.15 * s, seg=20)]
        n = 9 if big else 6
        for i in range(n):
            a = i * 2.4
            r = (0.08 + 0.05 * (i % 3)) * s
            objs.append(sphere("leaf", (math.cos(a) * r, (0.38 + 0.12 * (i % 3) + (0.25 if big else 0) * (i / n)) * s, math.sin(a) * r),
                               (0.11 if big else 0.09) * s, leaf if i % 2 else leaf2, scale=(1.0, 0.7, 1.0), seg=12))
        K.group(objs, p)
    plant((-5.15, 0.9, -6.25), 1.0)
    plant((4.95, 0.0, -7.5), 1.6, big=True)
    for z in WIN_Z:
        plant((5.32, SILL, z + 0.55), 0.6)
    cyl("bin", (4.9, 0.25, 2.6), 0.2, 0.5, mat("#5C6B8A", 0.5), r2=0.23, seg=24)
    # coat hooks + bags along the front wall, door on the left of the front wall
    door = mat("#B97A4E", 0.5, var=0.06, name="door")
    box("door", (-4.2, 1.05, 3.17), (1.0, 2.1, 0.06), door, bevel=0.01)
    box("door_frame", (-4.2, 1.1, 3.19), (1.14, 2.2, 0.04), mat("#F6F2EA", 0.5), bevel=0.01)
    cyl("door_handle", (-3.82, 1.0, 3.12), 0.02, 0.12, mat("#D8D2C4", 0.3, metal=0.8), axis="x", seg=10)
    # front wall: cubbies with bins, coat hooks with jackets, posters, switch
    wood_l = mat("#D9B88C", 0.5, var=0.06, var_scale=3, name="wood_light")
    cx0, cw, chh = -2.9, 3.2, 1.05
    box("cubby_body", (cx0 + cw / 2, chh / 2, D1 - 0.22), (cw, chh, 0.42), wood_l, bevel=0.01)
    bins = ["#E8574A", "#3F7FD9", "#F2B233", "#46B37B", "#9B6BD3", "#3FB6A8", "#F08A3C", "#E26D9A"]
    for r in range(3):
        for c in range(8):
            bx = cx0 + 0.2 + c * 0.4
            by = 0.18 + r * 0.33
            box("cubby_hole", (bx, by + 0.02, D1 - 0.435), (0.36, 0.28, 0.02), mat("#B8966C", 0.6, name="cubby_in"), bevel=0.004)
            if rnd.random() < 0.8:
                box("bin", (bx, by, D1 - 0.46), (0.32, 0.22, 0.06), mat(bins[(r * 3 + c) % 8], 0.55), bevel=0.02, seg=3)
                box("bin_label", (bx, by + 0.04, D1 - 0.495), (0.12, 0.05, 0.004), mat("#FBFAF6", 0.8, name="paper"), bevel=0)
    for i in range(3):
        box("cubby_item", (cx0 + 0.5 + i * 1.1, chh + 0.1, D1 - 0.25), (0.3, 0.2, 0.22), mat(bins[i * 2], 0.6), bevel=0.03, seg=3, rot=0.2 * i)
    jackets = ["#3F7FD9", "#E8574A", "#46B37B", "#F2B233", "#5C6B8A", "#9B6BD3"]
    for i in range(7):
        hx = 0.9 + i * 0.55
        cyl("hook", (hx, 1.62, D1 - 0.05), 0.014, 0.1, mat("#3A3D46", 0.4, metal=0.6, name="hook"), axis="z", seg=8)
        if i % 3 != 1:
            c = jackets[i % len(jackets)]
            box("jacket", (hx, 1.28, D1 - 0.1), (0.42, 0.62, 0.1), mat(c, 0.8, var=0.05, var_scale=8), bevel=0.05, seg=3, rz=rnd.uniform(-0.06, 0.06))
            box("jacket_hood", (hx, 1.6, D1 - 0.11), (0.26, 0.12, 0.12), mat(c, 0.8, var=0.05, var_scale=8), bevel=0.05, seg=3)
            tube("sleeve", [(hx - 0.2, 1.5, D1 - 0.12), (hx - 0.23, 1.1, D1 - 0.13)], 0.06, mat(c, 0.8, var=0.05, var_scale=8))
            tube("sleeve", [(hx + 0.2, 1.5, D1 - 0.12), (hx + 0.23, 1.1, D1 - 0.13)], 0.06, mat(c, 0.8, var=0.05, var_scale=8))
    box("hook_rail", (2.55, 1.62, D1 - 0.02), (4.0, 0.1, 0.03), wood_l, bevel=0.008)
    box("switch", (-3.4, 1.25, D1 - 0.01), (0.09, 0.13, 0.02), mat("#F4F2EC", 0.4), bevel=0.006)
    return_posters = [("rules", (-1.3, 2.25, D1 - 0.03)), ("ok", (3.6, 2.45, D1 - 0.03))]

    def rules(img, d, font):
        d.rectangle([0, 0, img.width, img.height], fill=(255, 244, 214))
        d.text((40, 30), "ПРАВИЛА КЛАССА", font=font(64), fill=(232, 87, 74), stroke_width=2, stroke_fill=(232, 87, 74))
        for i, t in enumerate(["1. Слушай учителя", "2. Поднимай руку", "3. Помогай другим", "4. Не опаздывай"]):
            d.text((50, 140 + i * 80), t, font=font(50), fill=(46, 51, 80), stroke_width=1, stroke_fill=(46, 51, 80))

    def stars(img, d, font):
        d.rectangle([0, 0, img.width, img.height], fill=(63, 127, 217))
        d.text((40, 40), "МОЛОДЕЦ!", font=font(80), fill=(255, 255, 255), stroke_width=3, stroke_fill=(255, 255, 255))
        for i in range(6):
            x, y = 80 + i * 70, 200 + (i % 2) * 40
            d.regular_polygon((x, y, 28), 5, fill=(242, 178, 51))

    for (name, p), fn, (w, h) in zip(return_posters, [rules, stars], [(1.6, 1.0), (1.1, 0.7)]):
        path = K.paint("poster_" + name, int(w * 500), int(h * 500), fn, os.path.join(tex_dir_g[0]))
        box("poster_frame", (p[0], p[1], p[2] + 0.005), (w + 0.06, h + 0.06, 0.02), mat("#2E3350", 0.5, name="poster_frame"), bevel=0.005)
        plane("poster", (p[0], p[1], p[2] - 0.008), w, h, K.image_mat(path, 0.8), facing="-z")
    return plant


def build(tex_dir):
    K.reset()
    rnd = random.Random(11)
    tex_dir_g[0] = tex_dir
    lamps = shell(tex_dir)
    board(tex_dir)
    posters(tex_dir)
    teacher_corner()
    side_furniture()
    paper = mat("#FBFAF6", 0.9, name="paper")
    items = ["#E8574A", "#3F7FD9", "#F2B233", "#46B37B", "#9B6BD3", "#3FB6A8"]
    for x, z in desk_positions():
        student_desk(x, z, rnd, paper, items)
    chair_cols = ["#E07A3A", "#3F7FD9", "#46A36B", "#D94A4A", "#F2B233", "#3FB6A8"]
    for i, s in enumerate(seats()):
        chair(s["x"], s["z"] + 0.12, chair_cols[(i * 7 + i // 3) % len(chair_cols)], rnd)
    for x, z, c in [(-3.9, -3.25, "#3F7FD9"), (0.6, -1.35, "#E8574A"), (2.8, -3.25, "#46B37B"), (-1.6, 0.55, "#9B6BD3"), (4.0, 0.55, "#F2B233"), (-3.0, 0.55, "#3FB6A8")]:
        backpack(x, z, c, rnd.uniform(-0.6, 0.6))
    return {
        "name": "classroom", "tone": {"exposure": -0.1, "contrast": 1.08, "sat": 1.1}, "bounds": [-W / 2, 0, D0, W / 2, H, D1],
        "sun": {"dir": [-0.84, -0.33, -0.43], "color": "#FFC07A", "strength": 9.0, "angle": 2.5},
        "sky": {"color": "#B9CCE6", "strength": 0.55}, "lamp_w": 9,
        "lamps": lamps, "windows": [{"x": W / 2, "z": z, "w": WIN_W, "y0": SILL, "y1": WIN_TOP} for z in WIN_Z],
        "seats": seats(), "desks": [{"x": x, "z": z, "top": 0.74} for x, z in desk_positions()],
        "outside": "day",
    }
