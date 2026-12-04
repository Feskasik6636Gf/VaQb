"""Bedroom (morning): same layout as the skill Bedroom — bed left-back, nightstand, wardrobe right-back,
window in the back wall at x=1.6, round yellow rug, door in the right wall at z=-2.6. Hero stands at (-0.6, -3.3)."""
import math
import random

from .. import kit as K
from ..kit import box, cyl, mat, plane, sphere, tube
from . import common as C

W, D0, D1, H = 9.0, -6.0, 2.6, 3.4
WIN = {"wall": "back", "at": 1.6, "w": 1.8, "y0": 1.15, "y1": 2.65}


def bed():
    wood = mat("#8A6046", 0.5, var=0.08, var_scale=3, name="bed_wood")
    sheet = mat("#F6F3EC", 0.8, name="sheet")
    duvet = mat("#E8574A", 0.8, var=0.05, var_scale=5, name="duvet")
    stripe = mat("#F2B233", 0.8, name="duvet_stripe")
    objs = [box("bed_frame", (0, 0.22, 0), (1.6, 0.28, 2.3), wood, bevel=0.02),
            box("mattress", (0, 0.45, 0.02), (1.5, 0.2, 2.2), sheet, bevel=0.06, seg=3),
            box("duvet", (0, 0.58, 0.3), (1.58, 0.1, 1.55), duvet, bevel=0.05, seg=3),
            box("duvet_fold", (0, 0.64, -0.42), (1.56, 0.08, 0.22), sheet, bevel=0.04, seg=3),
            box("duvet_stripe", (0, 0.635, 0.35), (1.6, 0.012, 0.1), stripe, bevel=0.004),
            box("duvet_side", (-0.79, 0.4, 0.3), (0.06, 0.42, 1.5), duvet, bevel=0.03, seg=3),
            box("duvet_side", (0.79, 0.4, 0.3), (0.06, 0.42, 1.5), duvet, bevel=0.03, seg=3),
            box("pillow", (-0.36, 0.64, -0.82), (0.62, 0.16, 0.4), sheet, bevel=0.07, seg=4, rx=-0.2),
            box("pillow", (0.36, 0.64, -0.82), (0.62, 0.16, 0.4), mat("#9FC9F0", 0.8, name="pillow_blue"), bevel=0.07, seg=4, rx=-0.2),
            box("headboard", (0, 0.75, -1.17), (1.66, 1.1, 0.08), wood, bevel=0.03),
            box("headboard_panel", (0, 0.85, -1.12), (1.3, 0.55, 0.03), mat("#A97A5C", 0.5, name="bed_panel"), bevel=0.02)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            objs.append(box("bed_leg", (sx * 0.74, 0.05, sz * 1.08), (0.08, 0.1, 0.08), wood, bevel=0.01))
    objs.append(sphere("plush", (0.45, 0.78, -0.55), 0.12, mat("#C49A6C", 0.9, name="plush")))
    objs.append(sphere("plush_head", (0.45, 0.95, -0.58), 0.09, mat("#C49A6C", 0.9, name="plush")))
    K.group(objs, (-1.8, 0, -4.2))


def nightstand():
    wood = mat("#A97A5C", 0.5, var=0.06, name="ns_wood")
    objs = [box("ns", (0, 0.3, 0), (0.55, 0.6, 0.45), wood, bevel=0.015),
            box("ns_drawer", (0, 0.42, 0.23), (0.47, 0.18, 0.02), mat("#C49A6C", 0.5, name="ns_front"), bevel=0.006),
            box("ns_drawer", (0, 0.18, 0.23), (0.47, 0.22, 0.02), mat("#C49A6C", 0.5, name="ns_front"), bevel=0.006),
            cyl("ns_knob", (0, 0.42, 0.25), 0.018, 0.03, mat("#E8D9B8", 0.3, metal=0.6), axis="z", seg=10),
            cyl("lamp_base", (0.08, 0.63, -0.05), 0.08, 0.04, mat("#3A3550", 0.4), seg=20),
            cyl("lamp_stem", (0.08, 0.78, -0.05), 0.012, 0.28, mat("#3A3550", 0.4), seg=8),
            cyl("lamp_shade", (0.08, 0.98, -0.05), 0.11, 0.2, mat("#FFD27A", 0.6, emit=1.5, name="lampshade"), r2=0.17, seg=28),
            box("alarm", (-0.14, 0.67, 0.08), (0.15, 0.13, 0.07), mat("#3F7FD9", 0.4), bevel=0.03, seg=3),
            cyl("alarm_face", (-0.14, 0.675, 0.115), 0.045, 0.006, mat("#FBF8F0", 0.5), axis="z", seg=20, bevel=0),
            box("book", (-0.1, 0.615, -0.1), (0.2, 0.03, 0.26), mat("#46B37B", 0.6), bevel=0.004, rot=0.3)]
    K.group(objs, (-0.5, 0, -5.3))


def wardrobe():
    wood = mat("#E0B98C", 0.5, var=0.06, var_scale=3, name="wardrobe")
    dark = mat("#8C6A4C", 0.5, name="wardrobe_dark")
    objs = [box("wardrobe", (0, 1.2, 0), (1.4, 2.4, 0.6), wood, bevel=0.015),
            box("wardrobe_top", (0, 2.42, 0), (1.46, 0.05, 0.64), dark, bevel=0.01),
            box("wardrobe_base", (0, 0.05, 0.01), (1.36, 0.1, 0.6), dark, bevel=0.01)]
    for s in (-1, 1):
        objs.append(box("wardrobe_door", (s * 0.35, 1.3, 0.305), (0.66, 2.0, 0.015), mat("#E8C79E", 0.5, name="wardrobe_door"), bevel=0.008))
        objs.append(cyl("wardrobe_handle", (s * 0.06, 1.3, 0.33), 0.012, 0.3, dark, seg=8))
    objs.append(box("wardrobe_drawer", (0, 0.2, 0.305), (1.3, 0.18, 0.015), mat("#E8C79E", 0.5, name="wardrobe_door"), bevel=0.008))
    for k, c in enumerate(["#3F7FD9", "#F2B233", "#46B37B"]):
        objs.append(box("box_top", (-0.4 + k * 0.4, 2.6, 0), (0.34, 0.3 - k * 0.05, 0.4), mat(c, 0.7), bevel=0.02, seg=3, rot=0.1 * k))
    K.group(objs, (3.4, 0, -5.45))


def desk_corner(tex_dir, rnd):
    """Desk with monitor, chair, globe, lamp along the left wall (like the reference bedroom)."""
    wood = mat("#F4F1EA", 0.45, name="desk_white")
    leg = mat("#C9C4BA", 0.4, name="desk_leg")
    x, z = -3.95, -1.3
    objs = [box("desk", (0, 0.74, 0), (0.75, 0.04, 1.5), wood, bevel=0.01)]
    for sz in (-1, 1):
        objs.append(box("desk_leg", (0, 0.36, sz * 0.7), (0.7, 0.72, 0.04), leg, bevel=0.008))
    objs += [box("monitor", (-0.22, 1.08, 0.1), (0.05, 0.38, 0.62), mat("#23283D", 0.4), bevel=0.012),
             box("monitor_screen", (-0.19, 1.08, 0.1), (0.01, 0.33, 0.56), mat("#5CC6E8", 0.3, emit=2.5, name="screen"), bevel=0),
             box("monitor_stand", (-0.24, 0.84, 0.1), (0.06, 0.18, 0.06), mat("#23283D", 0.4), bevel=0.008),
             box("keyboard", (0.05, 0.765, 0.1), (0.16, 0.02, 0.44), mat("#E4E2DC", 0.5), bevel=0.006),
             box("mouse", (0.08, 0.77, -0.25), (0.1, 0.03, 0.06), mat("#E4E2DC", 0.5), bevel=0.012, seg=3),
             sphere("globe", (-0.1, 0.98, -0.55), 0.13, mat("#4E8FD4", 0.4, name="globe")),
             cyl("globe_base", (-0.1, 0.78, -0.55), 0.07, 0.03, mat("#7C5236", 0.5), seg=20),
             tube("globe_arm", [(-0.1, 0.79, -0.55), (-0.1, 0.86, -0.55)], 0.008, mat("#C9A64A", 0.3, metal=0.8))]
    for k in range(4):
        objs.append(box("book", (0.1, 0.78 + k * 0.035, 0.55), (0.24, 0.03, 0.18), mat(C.PALETTE[k], 0.6), bevel=0.004, rot=0.1 * k))
    K.group(objs, (x, 0, z))
    C.office_chair(x + 0.75, z + 0.1, rot=math.pi / 2 + 0.3, color="#E8574A")
    # shelf with books + figures above the desk
    box("wall_shelf", (-4.33, 1.55, -1.3), (0.25, 0.04, 1.4), mat("#8C6A4C", 0.5, name="shelf_wood"), bevel=0.006)
    u = -1.9
    while u < -0.75:
        t = rnd.uniform(0.04, 0.07)
        h = rnd.uniform(0.2, 0.3)
        box("book", (-4.33, 1.57 + h / 2, u), (0.18, h, t), mat(rnd.choice(C.PALETTE), 0.7), bevel=0.004)
        u += t + 0.005
    sphere("figure", (-4.33, 1.66, -0.6), 0.07, mat("#F2B233", 0.5))
    box("figure2", (-4.33, 1.64, -0.75), (0.08, 0.14, 0.08), mat("#9B6BD3", 0.5), bevel=0.03, seg=3)


def posters(tex_dir):
    def rocket(img, d, font):
        d.rectangle([0, 0, img.width, img.height], fill=(44, 60, 122))
        d.ellipse([300, 40, 380, 120], fill=(242, 178, 51))
        for i in range(30):
            x, y = (i * 97) % img.width, (i * 53) % img.height
            d.ellipse([x, y, x + 5, y + 5], fill=(250, 246, 236))
        d.rectangle([190, 210, 260, 430], fill=(244, 241, 234))
        d.polygon([(190, 210), (225, 120), (260, 210)], fill=(232, 87, 74))
        d.polygon([(170, 430), (190, 360), (190, 430)], fill=(232, 87, 74))
        d.polygon([(280, 430), (260, 360), (260, 430)], fill=(232, 87, 74))
        d.ellipse([210, 260, 240, 290], fill=(92, 198, 232))
        d.polygon([(200, 430), (225, 540), (250, 430)], fill=(255, 179, 71))

    def wave(img, d, font):
        d.rectangle([0, 0, img.width, img.height], fill=(63, 182, 168))
        for i in range(4):
            pts = [(x, 80 + i * 60 + 18 * math.sin(x / 22)) for x in range(0, img.width + 1, 6)]
            d.line(pts, fill=(255, 255, 255), width=12)

    def game(img, d, font):
        d.rectangle([0, 0, img.width, img.height], fill=(155, 107, 211))
        d.rounded_rectangle([60, 120, 390, 300], 80, fill=(46, 51, 80))
        d.ellipse([110, 180, 170, 240], fill=(242, 178, 51))
        for dx, dy, c in [(300, 170, (232, 87, 74)), (340, 210, (70, 179, 123)), (260, 210, (63, 127, 217))]:
            d.ellipse([dx, dy, dx + 34, dy + 34], fill=c)
        d.text((80, 360), "PLAYER 1", font=font(56), fill=(255, 255, 255), stroke_width=2, stroke_fill=(255, 255, 255))

    C.poster("rocket", (-1.6, 2.25, D0 + 0.03), 0.9, 1.2, rocket, tex_dir)
    C.poster("wave", (0.1, 2.4, D0 + 0.03), 0.6, 0.6, wave, tex_dir, frame="#F4F1EA")
    C.poster("game", (-4.47, 2.15, -1.3), 0.9, 0.9, game, tex_dir, facing="x")


def build(tex_dir):
    K.reset()
    rnd = random.Random(3)
    wall = mat("#C7D0EC", 0.85, var=0.04, var_scale=1.5, name="wall")
    floor = K.planks_mat("#C9945F", "#8C5E3C", width=0.16, length=1.4, name="floor")
    ceil = mat("#EEEAF4", 0.9, name="ceiling")
    xa, xb = C.shell(W, D0, D1, H, wall, floor, ceil, windows=[WIN])
    C.wainscot(xa, xb, D0, D1, 1.0, mat("#8E9DD0", 0.6, var=0.03, var_scale=2, name="wainscot"), rail="#F4F1EA", skirt="#5D6AA0")
    wi = C.window_frames(WIN, xa, xb, D0, D1, curtains="#F2D27A")
    bed()
    nightstand()
    wardrobe()
    desk_corner(tex_dir, rnd)
    posters(tex_dir)
    C.rug((0.6, 0, -3.0), 2.6, 2.6, "#F2B233", border="#E8574A", round_=True)
    C.door((xb, 0, -2.6), facing="-x", w=1.0, color="#F4F1EA", frame="#E4E0D6")
    # toys & life on the floor
    box("toy_box", (3.0, 0.17, -3.2), (0.55, 0.34, 0.42), mat("#3F7FD9", 0.5), bevel=0.03, seg=3, rot=0.2)
    sphere("ball", (2.3, 0.18, -2.6), 0.18, mat("#E8574A", 0.4, name="ball"))
    box("slipper", (1.1, 0.03, -2.2), (0.12, 0.06, 0.28), mat("#F4F1EA", 0.9), bevel=0.03, seg=3, rot=0.6)
    box("slipper", (1.3, 0.03, -2.1), (0.12, 0.06, 0.28), mat("#F4F1EA", 0.9), bevel=0.03, seg=3, rot=0.4)
    box("backpack", (-3.4, 0.2, -2.6), (0.32, 0.4, 0.18), mat("#46B37B", 0.75), bevel=0.06, seg=4, rot=0.5)
    C.plant((4.0, 0, -4.4), 1.2, big=True)
    C.plant((1.2, 1.15, D0 + 0.12), 0.45)
    box("shelf", (-3.6, 1.6, D0 + 0.13), (1.4, 0.05, 0.25), mat("#8C6A4C", 0.5, name="shelf_wood"), bevel=0.006)
    C.books_row(-4.25, -3.1, 1.625, D0 + 0.13, 0.18, rnd)
    C.clock((3.4, 3.0, D0 + 0.02), r=0.18)
    box("ceiling_lamp", (0, H - 0.06, -2.5), (0.6, 0.08, 0.6), mat("#FFF4DE", 0.3, emit=3.0, name="lamp"), bevel=0.03, seg=3)
    return {
        "name": "bedroom", "tone": {"exposure": -0.15, "contrast": 1.1, "sat": 1.12}, "bounds": [xa, 0, D0, xb, H, D1],
        "sun": {"dir": [-0.35, -0.42, 0.84], "color": "#FFC48A", "strength": 7.5, "angle": 2.5},
        "sky": {"color": "#F2D2BC", "strength": 0.9},
        "windows": [wi], "lamps": [], "outside": "morning",
        "points": [{"p": [-0.42, 0.98, -5.35], "w": 12, "color": "#FFD9A0", "r": 0.1}],
        "areas": [{"p": [0, H - 0.15, -2.5], "target": [0, 0, -2.5], "size": [0.6, 0.6], "w": 110, "color": "#FFF1DC"}],
    }
