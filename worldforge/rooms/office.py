"""Open-plan office (day): 3 big windows in the back wall with the city behind, 3x2 desks at x -3.2/0/3.2,
z -5.4/-2.8 (chairs on the +z side). interview=True (office_interview): one wooden desk at (0, -3.6) instead,
people at (-0.9, -2.6) and (0.9, -4.6), growth chart on the back wall."""
import math
import random

from .. import kit as K
from ..kit import box, cyl, mat, plane, sphere, tube
from . import common as C

W, D0, D1, H = 12.0, -8.0, 3.0, 3.4
WINS = [{"wall": "back", "at": x, "w": 3.2, "y0": 0.95, "y1": 2.95} for x in (-4.0, 0.0, 4.0)]


SCREEN = {}


def screen_mat(tex_dir, k):
    """Painted UI for the monitors (a few variants, glowing)."""
    k = k % 3
    if k not in SCREEN:
        def ui(img, d, font):
            d.rectangle([0, 0, img.width, img.height], fill=(236, 244, 252))
            d.rectangle([0, 0, img.width, 34], fill=[(63, 127, 217), (70, 179, 123), (155, 107, 211)][k])
            if k == 0:
                for i, h in enumerate([90, 150, 120, 190, 160]):
                    d.rectangle([40 + i * 70, 280 - h, 90 + i * 70, 280], fill=(242, 178, 51) if i % 2 else (63, 127, 217))
            elif k == 1:
                for i in range(7):
                    d.rectangle([30, 60 + i * 32, 30 + 120 + (i * 53) % 260, 76 + i * 32], fill=(170, 180, 200))
            else:
                d.pieslice([60, 70, 260, 270], 0, 250, fill=(232, 87, 74))
                d.pieslice([60, 70, 260, 270], 250, 360, fill=(242, 178, 51))
                for i in range(4):
                    d.rectangle([300, 90 + i * 40, 440, 106 + i * 40], fill=(170, 180, 200))
        SCREEN[k] = K.image_mat(K.paint("screen%d" % k, 480, 300, ui, tex_dir), 0.3, name="screen%d" % k, emit=1.4)
    return SCREEN[k]


def desk(x, z, rnd, k, tex_dir):
    top = mat("#E6DED0", 0.45, name="desk_white")
    leg = mat("#8C95B5", 0.4, metal=0.4, name="desk_leg")
    divc = ["#3FB6A8", "#F2B233", "#E26D9A"][k % 3]
    objs = [box("desk", (0, 0.74, 0), (2.2, 0.05, 1.0), top, bevel=0.01)]
    for s in (-1, 1):
        objs.append(box("desk_leg", (s * 1.0, 0.36, 0), (0.06, 0.72, 0.9), leg, bevel=0.006))
    objs += [box("divider", (0, 0.99, -0.52), (2.2, 0.5, 0.04), mat(divc, 0.9, var=0.05, var_scale=10, name="divider_" + divc), bevel=0.012),
             box("monitor", (0, 1.15, -0.25), (0.82, 0.5, 0.05), mat("#23283D", 0.4, name="monitor"), bevel=0.012),
             plane("monitor_screen", (0, 1.16, -0.222), 0.74, 0.42, screen_mat(tex_dir, k), facing="z"),
             box("monitor_stand", (0, 0.86, -0.27), (0.08, 0.2, 0.08), mat("#23283D", 0.4, name="monitor"), bevel=0.01),
             box("monitor_foot", (0, 0.775, -0.27), (0.26, 0.02, 0.18), mat("#23283D", 0.4, name="monitor"), bevel=0.006),
             box("keyboard", (0, 0.775, 0.1), (0.5, 0.02, 0.16), mat("#E4E2DC", 0.5, name="keyboard"), bevel=0.005),
             box("mouse", (0.38, 0.78, 0.12), (0.06, 0.03, 0.1), mat("#E4E2DC", 0.5, name="keyboard"), bevel=0.012, seg=3)]
    if k % 2 == 0:
        objs += [box("paper", (-0.65, 0.77, 0.12), (0.3, 0.012, 0.4), mat("#FFFFFF", 0.8, name="paper"), bevel=0, rot=0.15),
                 box("paper", (-0.62, 0.78, 0.1), (0.3, 0.012, 0.4), mat("#FFFFFF", 0.8, name="paper"), bevel=0, rot=-0.1)]
    else:
        for q in range(3):
            objs.append(box("binder", (-0.75 + q * 0.09, 0.92, -0.3), (0.07, 0.3, 0.26), mat(C.PALETTE[(k + q) % 8], 0.6), bevel=0.006))
    objs.append(cyl("mug", (0.62, 0.83, 0.05), 0.045, 0.11, mat(["#E8574A", "#3F7FD9", "#F2B233"][k % 3], 0.4, name="mug"), seg=16))
    if k % 3 == 1:
        objs.append(cyl("pot", (0.85, 0.85, -0.3), 0.07, 0.14, mat("#C9714B", 0.6, name="pot"), r2=0.09, seg=16))
        for q in range(5):
            a = q * 1.3
            objs.append(sphere("leaf", (0.85 + math.cos(a) * 0.05, 1.0 + 0.03 * (q % 2), -0.3 + math.sin(a) * 0.05), 0.06, mat("#4F9E5A", 0.55, name="leaf"), seg=10))
    if k % 3 == 2:   # desk lamp
        lm = mat("#2E3350", 0.4, name="desk_lamp")
        objs += [cyl("dlamp", (-0.85, 0.79, -0.3), 0.08, 0.03, lm, seg=16),
                 tube("dlamp", [(-0.85, 0.8, -0.3), (-0.85, 1.15, -0.25), (-0.7, 1.25, -0.1)], 0.012, lm),
                 cyl("dlamp_shade", (-0.68, 1.2, -0.08), 0.03, 0.12, lm, r2=0.08, seg=16)]
    K.group(objs, (x, 0, z))
    # chair where the toon office had it (someone sits at the (3.2, -2.8) desk in the film)
    C.office_chair(x, z + 0.75, rot=0.0 if k == 5 else rnd.uniform(-0.3, 0.3), color=["#2E3350", "#3D4459"][k % 2])


def exec_desk(tex_dir):
    wood = mat("#7C5A44", 0.45, var=0.08, var_scale=3, name="exec_wood")
    dark = mat("#5C4634", 0.5, var=0.08, var_scale=3, name="exec_dark")
    objs = [box("exec_top", (0, 0.76, 0), (2.6, 0.07, 1.2), wood, bevel=0.015),
            box("exec_body", (0, 0.37, -0.05), (2.4, 0.7, 1.0), dark, bevel=0.01),
            box("exec_panel", (0, 0.4, 0.46), (2.2, 0.55, 0.02), wood, bevel=0.006),
            box("paper", (-0.7, 0.805, 0.1), (0.4, 0.012, 0.55), mat("#FFFFFF", 0.8, name="paper"), bevel=0, rot=0.08),
            box("folder", (-0.2, 0.81, 0.2), (0.32, 0.02, 0.42), mat("#E8574A", 0.6), bevel=0.004, rot=-0.1),
            cyl("mug", (0.8, 0.86, -0.1), 0.06, 0.14, mat("#3F7FD9", 0.4, name="mug"), seg=16),
            box("nameplate", (0.3, 0.83, 0.45), (0.4, 0.07, 0.04), mat("#C9A64A", 0.3, metal=0.8, name="gold"), bevel=0.005, rx=0.4),
            box("laptop", (0.45, 0.805, -0.25), (0.5, 0.02, 0.34), mat("#B8BDC8", 0.3, metal=0.6, name="laptop"), bevel=0.006),
            box("laptop_lid", (0.45, 0.97, -0.07), (0.5, 0.32, 0.02), mat("#B8BDC8", 0.3, metal=0.6, name="laptop"), bevel=0.006, rx=0.2),
            cyl("pen_cup", (-1.05, 0.86, -0.3), 0.05, 0.14, mat("#2E3350", 0.5), seg=14)]
    K.group(objs, (0, 0, -3.6))
    # people stand at (-0.9, -2.6) and (0.9, -4.6): chairs stay clear of them
    C.office_chair(0.0, -5.0, rot=math.pi, color="#3A2E2A")       # boss chair behind the desk
    C.office_chair(0.45, -2.45, rot=-0.3, color="#2E3350")        # empty visitor chair
    C.rug((0, 0, -3.6), 4.2, 3.4, "#C96F5A", border="#F2B233")
    # lounge corner on the right wall
    sofa = mat("#3F7FD9", 0.85, var=0.05, var_scale=6, name="sofa")
    xs = W / 2 - 0.5
    box("sofa", (xs, 0.25, -2.2), (0.85, 0.3, 2.2), sofa, bevel=0.05, seg=3)
    box("sofa_back", (xs + 0.33, 0.62, -2.2), (0.2, 0.55, 2.2), sofa, bevel=0.06, seg=3)
    for s in (-1, 1):
        box("sofa_arm", (xs, 0.48, -2.2 + s * 1.05), (0.85, 0.36, 0.18), sofa, bevel=0.06, seg=3)
    for q, c in enumerate(["#F2B233", "#E8574A"]):
        box("cushion", (xs + 0.15, 0.6, -2.7 + q * 1.0), (0.14, 0.38, 0.38), mat(c, 0.85, name="cushion_" + c), bevel=0.06, seg=3, rz=0.2)
    cyl("coffee_table", (xs - 1.0, 0.4, -2.2), 0.45, 0.04, mat("#F4F1EA", 0.4, name="desk_white"), seg=28)
    cyl("coffee_leg", (xs - 1.0, 0.2, -2.2), 0.04, 0.4, mat("#3A3D46", 0.4, metal=0.5), seg=10)
    box("magazine", (xs - 1.05, 0.43, -2.3), (0.22, 0.01, 0.3), mat("#E26D9A", 0.6), bevel=0, rot=0.4)
    C.plant((xs + 0.1, 0, -0.6), 1.5, big=True)

    def graph(img, d, font):
        d.rectangle([0, 0, img.width, img.height], fill=(247, 240, 222))
        for i in range(5):
            y = 60 + i * 80
            d.line([40, y, img.width - 30, y], fill=(210, 200, 180), width=3)
        pts = [(50, 380), (160, 300), (250, 330), (360, 200), (470, 230), (560, 70)]
        d.line(pts, fill=(70, 179, 123), width=16, joint="curve")
        d.polygon([(560, 40), (590, 90), (530, 90)], fill=(70, 179, 123))
    C.poster("graph", (3.5, 2.0, D0 + 0.03), 1.2, 0.9, graph, tex_dir)
    C.bookshelf(-4.6, D0 + 0.22, w=1.8, h=2.2)


def walls_decor(tex_dir, rnd, interview):
    # whiteboard on the left wall
    xa = -W / 2
    box("whiteboard_frame", (xa + 0.03, 1.55, -3.8), (0.04, 1.2, 2.4), mat("#B8BDC8", 0.3, metal=0.6, name="wb_frame"), bevel=0.01)

    def wb(img, d, font):
        d.rectangle([0, 0, img.width, img.height], fill=(250, 250, 248))
        f = font(60, "Caveat")
        d.text((40, 30), "ПЛАН Q3", font=f, fill=(63, 127, 217), stroke_width=1, stroke_fill=(63, 127, 217))
        for i, (h, c) in enumerate([(120, (232, 87, 74)), (200, (242, 178, 51)), (160, (63, 127, 217)), (260, (70, 179, 123))]):
            d.rectangle([80 + i * 120, 520 - h, 160 + i * 120, 520], fill=c)
        d.line([60, 520, 600, 520], fill=(46, 51, 80), width=5)
        d.ellipse([700, 160, 1050, 510], outline=(232, 87, 74), width=8)
        d.text((760, 300), "+25%", font=font(90, "Caveat"), fill=(232, 87, 74), stroke_width=2, stroke_fill=(232, 87, 74))
    C.poster("whiteboard", (xa + 0.02, 1.55, -3.8), 2.3, 1.1, wb, tex_dir, facing="x", frame="#B8BDC8")
    box("wb_tray", (xa + 0.1, 0.98, -3.8), (0.1, 0.03, 1.2), mat("#B8BDC8", 0.3, metal=0.6, name="wb_frame"), bevel=0.005)
    for k, c in enumerate(["#E8574A", "#3F7FD9", "#2E3350"]):
        cyl("marker", (xa + 0.1, 1.01, -4.1 + k * 0.12), 0.012, 0.13, mat(c, 0.5, name="marker_" + c), axis="z", seg=8)
    C.door((xa, 0, -0.6), facing="x", w=1.0, color="#9AA4BA", frame="#E4E8EE")
    # right wall: cabinets + framed pictures + clock
    xb = W / 2
    cab = mat("#D6CDBF", 0.5, name="cabinet")
    for k in range(3):
        z = -6.2 + k * 1.0
        box("cabinet", (xb - 0.25, 0.6, z), (0.5, 1.2, 0.96), cab, bevel=0.01)
        box("cabinet_handle", (xb - 0.51, 0.95, z), (0.02, 0.03, 0.3), mat("#8C95B5", 0.3, metal=0.7, name="handle"), bevel=0)
        box("cabinet_line", (xb - 0.505, 0.6, z), (0.01, 0.01, 0.9), mat("#BFBAB0", 0.5), bevel=0)
    C.plant((xb - 0.25, 1.2, -6.2), 0.55)
    for q in range(4):
        box("binder", (xb - 0.25, 1.36, -5.5 + q * 0.09), (0.26, 0.32, 0.07), mat(C.PALETTE[q], 0.6), bevel=0.005)

    def art(seed):
        def draw(img, d, font):
            r = random.Random(seed)
            d.rectangle([0, 0, img.width, img.height], fill=(244, 236, 220))
            for i in range(5):
                c = tuple(int(C.PALETTE[r.randrange(8)].lstrip("#")[j:j + 2], 16) for j in (0, 2, 4))
                x, y, s = r.randint(0, img.width), r.randint(0, img.height), r.randint(60, 180)
                d.ellipse([x - s, y - s, x + s, y + s], fill=c) if i % 2 else d.rectangle([x - s, y - s // 2, x + s, y + s // 2], fill=c)
        return draw
    C.poster("art1", (xb - 0.02, 2.1, -3.0), 0.9, 0.7, art(1), tex_dir, facing="-x", frame="#2E3350")
    C.poster("art2", (xb - 0.02, 2.1, -1.6), 0.6, 0.7, art(2), tex_dir, facing="-x", frame="#2E3350")
    C.clock((xb - 0.01, 2.6, -0.3), facing="-x", r=0.2)
    # front wall (behind the camera): coffee corner
    box("counter", (3.5, 0.45, D1 - 0.32), (2.4, 0.9, 0.6), mat("#5C6B8A", 0.5, name="counter"), bevel=0.01)
    box("counter_top", (3.5, 0.92, D1 - 0.32), (2.5, 0.04, 0.64), mat("#F4F1EA", 0.4, name="desk_white"), bevel=0.008)
    box("coffee_machine", (3.0, 1.15, D1 - 0.35), (0.35, 0.45, 0.35), mat("#2E3350", 0.35, name="coffee"), bevel=0.02)
    C.poster("menu", (3.5, 2.0, D1 - 0.03), 1.0, 0.6, art(7), tex_dir, facing="-z")
    # water cooler on the left
    box("cooler", (-5.2, 0.5, -6.0), (0.4, 1.0, 0.4), mat("#F4F1EA", 0.5, name="cooler"), bevel=0.02)
    cyl("cooler_bottle", (-5.2, 1.3, -6.0), 0.17, 0.55, mat("#8FD0F5", 0.1, name="cooler_water"), seg=24)
    C.plant((5.3, 0, -7.3), 1.4, big=True)
    C.plant((-5.3, 0, -7.3), 1.2, big=True)
    C.plant((-5.4, 0, 1.8), 1.3, big=True)


def build(tex_dir, interview=False):
    K.reset()
    rnd = random.Random(9)
    wall = mat("#DDC9AE", 0.85, var=0.04, var_scale=1.5, name="wall")
    floor = K.tiles_mat("#7F8BA3", "#75819A", "#5F6A80", size=0.5, name="floor", rough=0.9)   # carpet tiles: a light floor filled the frame with milky white
    ceil = mat("#E4E0D8", 0.9, name="ceiling")
    xa, xb = C.shell(W, D0, D1, H, wall, floor, ceil, windows=WINS)
    box("stripe", (0, 0.06, D0 + 0.01), (W, 0.12, 0.02), mat("#5C6B8A", 0.6, name="skirt"), bevel=0)
    for s in (-1, 1):
        box("stripe", (s * (W / 2 - 0.01), 0.06, (D0 + D1) / 2), (0.02, 0.12, D1 - D0), mat("#5C6B8A", 0.6, name="skirt"), bevel=0)
    wins = [C.window_frames(w, xa, xb, D0, D1, frame="#5C6B8A", split=0.5) for w in WINS]
    # blinds rolled up at the top of each window
    for w in WINS:
        cyl("blind", (w["at"], w["y1"] - 0.06, D0 + 0.1), 0.05, w["w"], mat("#F4F1EA", 0.7, name="blind"), axis="x", seg=12)
    for w in WINS:   # pots on the sills
        for dx in (-1.1, 0.9):
            C.plant((w["at"] + dx, 0.95, D0 + 0.12), 0.4, pot=["#C9714B", "#F4F1EA"][int(dx > 0)])
    SCREEN.clear()
    if interview:
        exec_desk(tex_dir)
    else:
        k = 0
        for z in (-5.4, -2.8):
            for x in (-3.2, 0.0, 3.2):
                desk(x, z, rnd, k, tex_dir)
                k += 1
    walls_decor(tex_dir, rnd, interview)
    lamps = []
    for x in (-3.0, 0.0, 3.0):
        for z in (-5.5, -2.0, 1.0):
            lamps.append(C.ceiling_panel(x, H, z, w=1.14, d=0.54, emit=4.0))
    return {
        "name": "office_interview" if interview else "office", "tone": {"exposure": -0.55, "contrast": 1.1, "sat": 1.15}, "bounds": [xa, 0, D0, xb, H, D1],
        "sun": {"dir": [0.35, -0.42, 0.84], "color": "#FFD6A6", "strength": 5.0, "angle": 2.5},
        "sky": {"color": "#C6D8EE", "strength": 0.7},
        "windows": wins, "lamps": [], "outside": "day",
        "areas": [{"p": [l[0], H - 0.15, l[2]], "target": [l[0], 0, l[2]], "size": [1.1, 0.5], "w": 24, "color": "#F4F6FF"} for l in lamps],
    }
