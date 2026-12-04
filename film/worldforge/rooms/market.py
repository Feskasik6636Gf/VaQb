"""Street market (day, outdoor): 3 stalls at x -3 / 1.2 / 5.2, z -3 (counter top 0.85; cat spots on the counter at
local x 0.55..1.3 stay free), seller behind the left stall at (-3, -3.9), buyers at z ~ -1.6. Row of houses behind
(z -8 .. -11) with shops, balconies, flower boxes; lamps, trees, café table. The sky backdrop is drawn in Three."""
import math
import random

from .. import kit as K
from ..kit import box, cyl, mat, plane, sphere, tube
from . import common as C

X0, X1, Z0, Z1, TOP = -12.0, 12.0, -12.0, 6.0, 14.0


def awning(w, colors, back=(-0.55, 2.65), front=(0.95, 2.2), n=8, name="awning"):
    """Striped sloped awning (local, front edge toward +z) with a scalloped valance."""
    (zb, yb), (zf, yf) = back, front
    L = math.hypot(zf - zb, yf - yb)
    ang = math.atan2(yb - yf, zf - zb)
    ms = [mat(c, 0.8, var=0.04, var_scale=6, name=f"{name}_{c}") for c in colors]
    objs = []
    sw = w / n
    for i in range(n):
        x = -w / 2 + sw * (i + 0.5)
        objs.append(box(name, (x, (yb + yf) / 2, (zb + zf) / 2), (sw + 0.002, 0.02, L), ms[i % 2], bevel=0, rx=ang))
        objs.append(box(name + "_val", (x, yf - 0.1, zf + 0.01), (sw + 0.002, 0.2, 0.015), ms[i % 2], bevel=0))
        objs.append(cyl(name + "_scallop", (x, yf - 0.2, zf + 0.035), sw / 2, 0.012, ms[i % 2], axis="z", seg=16, bevel=0))
    return objs


def stall(x, colors, sign, goods, rnd, tex_dir):
    wood = mat("#B98A5E", 0.55, var=0.1, var_scale=3, name="stall_wood")
    dark = mat("#8C6342", 0.55, var=0.08, var_scale=3, name="stall_dark")
    post = mat("#6B4A37", 0.5, name="stall_post")
    objs = [box("stall_body", (0, 0.4, 0), (2.6, 0.8, 1.0), wood, bevel=0.01),
            box("stall_top", (0, 0.83, 0), (2.7, 0.06, 1.1), dark, bevel=0.01)]
    for xx in (-0.9, 0, 0.9):
        objs.append(box("stall_panel", (xx, 0.42, 0.505), (0.74, 0.6, 0.02), dark, bevel=0.008))
        for k in range(3):
            objs.append(box("stall_slat", (xx, 0.24 + k * 0.18, 0.52), (0.66, 0.1, 0.012), wood, bevel=0.004))
    for sx in (-1.25, 1.25):
        for sz in (-0.5, 0.45):
            h = 2.65 if sz < 0 else 2.2
            objs.append(box("stall_post", (sx, h / 2, sz), (0.08, h, 0.08), post, bevel=0.01))
    objs += awning(2.9, colors)
    # back shelf with crates behind the seller
    objs.append(box("stall_shelf", (0, 0.5, -1.45), (2.4, 0.06, 0.5), dark, bevel=0.008))
    for k in range(4):
        objs.append(box("crate", (-0.9 + k * 0.6, 0.22, -1.45), (0.5, 0.36, 0.42), mat("#C9A06A", 0.7, var=0.1, var_scale=4, name="crate"), bevel=0.01, rot=rnd.uniform(-0.1, 0.1)))
    objs += goods(rnd)
    # price cards
    for k, xx in enumerate((-0.9, -0.2)):
        objs.append(box("price_stick", (xx, 1.0, 0.42), (0.012, 0.18, 0.012), post, bevel=0))
    K.group(objs, (x, 0, -3))

    def signp(img, d, font):
        d.rectangle([0, 0, img.width, img.height], fill=(255, 247, 232))
        d.rounded_rectangle([10, 10, img.width - 10, img.height - 10], 14, outline=(46, 51, 80), width=6)
        f = font(150, "Nunito")
        tw = d.textlength(sign, font=f)
        d.text(((img.width - tw) / 2, 24), sign, font=f, fill=(46, 51, 80), stroke_width=3, stroke_fill=(46, 51, 80))
    C.poster("sign_" + sign + str(x), (x, 2.42, -3 + 0.98), 1.5, 0.4, signp, tex_dir, frame="#6B4A37")
    for k, (xx, pr) in enumerate([(-0.9, "120"), (-0.2, "90")]):
        def price(img, d, font, pr=pr):
            d.rectangle([0, 0, img.width, img.height], fill=(255, 255, 255))
            f = font(80, "Caveat")
            tw = d.textlength(pr, font=f)
            d.text(((img.width - tw) / 2, 4), pr, font=f, fill=(232, 87, 74), stroke_width=2, stroke_fill=(232, 87, 74))
        C.poster(f"price{x}{k}", (x + xx, 1.13, -3 + 0.44), 0.2, 0.13, price, tex_dir, frame="#F4F1EA", res=800)


def fish_goods(rnd):
    ice = mat("#E3F2F8", 0.35, name="ice")
    fishm = [mat("#B9C7D6", 0.3, metal=0.3, name="fish"), mat("#9FB0C4", 0.3, metal=0.3, name="fish2"), mat("#E89A7A", 0.4, name="fish_pink")]
    objs = [box("ice", (-0.4, 0.9, 0.0), (1.7, 0.08, 0.8), ice, bevel=0.03, seg=3)]
    for k in range(13):
        fx, fz = -1.1 + (k % 5) * 0.32 + rnd.uniform(-0.04, 0.04), -0.25 + (k // 5) * 0.25
        m = fishm[k % 3]
        objs.append(sphere("fish", (fx, 0.97, fz), 0.13, m, scale=(1.0, 0.32, 0.38), seg=16))
        objs[-1].rotation_euler.z = rnd.uniform(-0.3, 0.3)
        objs.append(sphere("fish_eye", (fx + 0.1, 0.99, fz + 0.03), 0.014, mat("#222228", 0.3, name="eye_dark"), seg=8))
        objs.append(cyl("fish_tail", (fx - 0.15, 0.97, fz), 0.06, 0.012, m, axis="z", seg=3, bevel=0))
    objs.append(box("scale_base", (0.75, 0.9, 0.25), (0.3, 0.08, 0.25), mat("#E8574A", 0.4, name="red_gloss"), bevel=0.02, seg=3))
    objs.append(cyl("scale_pan", (0.75, 0.97, 0.25), 0.15, 0.02, mat("#D9DCE2", 0.3, metal=0.8, name="steel"), seg=24))
    return objs


def veg_goods(rnd):
    crate = mat("#C9A06A", 0.7, var=0.1, var_scale=4, name="crate")
    kinds = [("#E8574A", 0.07, 1), ("#F08A3C", 0.075, 1), ("#7ED17A", 0.12, 0), ("#F2B233", 0.07, 1), ("#9B4FB3", 0.08, 1)]
    objs = []
    for c in range(5):
        cx = -1.0 + c * 0.42
        objs.append(box("crate", (cx, 0.93, 0.05), (0.38, 0.14, 0.6), crate, bevel=0.01))
        col, r, many = kinds[c]
        m = mat(col, 0.45, var=0.08, var_scale=10, name="veg_" + col)
        for i in range(10 if many else 4):
            objs.append(sphere("veg", (cx + rnd.uniform(-0.12, 0.12), 1.02 + rnd.uniform(0, 0.03), 0.05 + rnd.uniform(-0.22, 0.22)), r, m, seg=14))
    return objs


def house(x, z, w, h, color, i, rnd, tex_dir):
    body = mat(color, 0.8, var=0.05, var_scale=2, name="house_" + color)
    trim = mat("#F6F0E4", 0.6, name="house_trim")
    glass = mat("#5C6E9A", 0.15, name="house_glass")
    dark = mat("#3A3550", 0.6, name="house_dark")
    zf = z + 1.0
    box("house", (x, h / 2, z), (w, h, 2.0), body, bevel=0)
    box("house_cornice", (x, h + 0.08, z + 0.05), (w + 0.16, 0.16, 2.1), trim, bevel=0.01)
    box("house_roof", (x, h + 0.35, z - 0.2), (w - 0.2, 0.4, 1.4), mat("#B8574A", 0.7, name="house_roof"), bevel=0.02)
    if i % 2:
        box("house_chimney", (x + w * 0.25, h + 0.8, z - 0.4), (0.3, 0.8, 0.3), mat("#9A4A3E", 0.7), bevel=0.01)
    floors = int((h - 2.6) // 1.6)
    for f in range(floors):
        y = 2.6 + f * 1.6 + 0.75
        box("house_band", (x, y - 0.85, zf + 0.03), (w, 0.08, 0.06), trim, bevel=0)
        for k in range(3):
            wx = x + (k - 1) * w / 3.3
            box("house_win_frame", (wx, y, zf + 0.02), (0.62, 0.92, 0.04), trim, bevel=0.01)
            box("house_win", (wx, y, zf + 0.035), (0.5, 0.8, 0.02), glass, bevel=0)
            box("house_win_bar", (wx, y + 0.08, zf + 0.05), (0.5, 0.035, 0.012), trim, bevel=0)
            box("house_sill", (wx, y - 0.47, zf + 0.08), (0.7, 0.05, 0.16), trim, bevel=0.01)
            if (k + f + i) % 3 == 0:     # flower box
                box("house_flowerbox", (wx, y - 0.38, zf + 0.12), (0.6, 0.14, 0.16), mat("#8C5E3C", 0.6), bevel=0.01)
                for q in range(5):
                    c = ["#E8574A", "#F2B233", "#E26D9A"][q % 3]
                    sphere("house_flower", (wx - 0.24 + q * 0.12, y - 0.27, zf + 0.13), 0.05, mat(c, 0.6, name="flower_" + c), seg=10)
            if (k + f + i) % 4 == 1:     # shutters
                for s in (-1, 1):
                    box("house_shutter", (wx + s * 0.4, y, zf + 0.04), (0.16, 0.86, 0.03), mat("#46B37B", 0.6, name="shutter"), bevel=0.005)
        if f == 0 and i % 2 == 0:        # balcony
            box("house_balcony", (x, y - 0.5, zf + 0.35), (1.1, 0.08, 0.6), trim, bevel=0.01)
            for q in range(7):
                box("house_rail", (x - 0.5 + q * 0.166, y - 0.22, zf + 0.62), (0.03, 0.5, 0.03), dark, bevel=0)
            box("house_rail_top", (x, y + 0.04, zf + 0.62), (1.1, 0.04, 0.04), dark, bevel=0)
    # ground floor: shop window + door + small awning
    box("house_shop", (x - 0.45, 1.25, zf + 0.02), (1.6, 1.5, 0.04), trim, bevel=0.01)
    box("house_shop_glass", (x - 0.45, 1.25, zf + 0.04), (1.44, 1.34, 0.02), glass, bevel=0)
    box("house_door", (x + 1.0, 1.05, zf + 0.03), (0.75, 2.1, 0.05), mat(["#3F7FD9", "#E8574A", "#46B37B"][i % 3], 0.5, name="house_door"), bevel=0.01)
    box("house_step", (x + 1.0, 0.06, zf + 0.25), (0.95, 0.12, 0.4), mat("#C9C2B6", 0.7), bevel=0.01)
    aw = awning(1.9, [["#E8574A", "#F2B233", "#3F7FD9", "#46B37B", "#9B6BD3", "#3FB6A8"][i], "#FFF4E4"], back=(0, 2.4), front=(0.7, 2.1), n=6, name="house_awning")
    K.group(aw, (x - 0.45, 0, zf))
    signs = ["ХЛЕБ", "КАФЕ", "ЦВЕТЫ", "АПТЕКА", "КНИГИ", "СЫР"]

    def signp(img, d, font, t=signs[i]):
        d.rectangle([0, 0, img.width, img.height], fill=(46, 51, 80))
        f = font(110, "Nunito")
        tw = d.textlength(t, font=f)
        d.text(((img.width - tw) / 2, 18), t, font=f, fill=(255, 226, 160), stroke_width=2, stroke_fill=(255, 226, 160))
    C.poster("house_sign%d" % i, (x - 0.45, 2.62, zf + 0.04), 1.4, 0.3, signp, tex_dir, frame="#2E3350")


def tree(p, s=1.0):
    bark = mat("#7A5236", 0.8, name="bark")
    leaf = [mat("#4FA45E", 0.6, var=0.12, var_scale=6, name="tree_leaf"), mat("#5DB56A", 0.6, var=0.12, var_scale=6, name="tree_leaf2")]
    objs = [cyl("trunk", (0, 1.0 * s, 0), 0.13 * s, 2.0 * s, bark, r2=0.1 * s, seg=14)]
    for k, (dx, dy, dz, r) in enumerate([(0, 2.4, 0, 1.0), (0.55, 2.9, 0.2, 0.75), (-0.5, 2.8, -0.1, 0.7), (0.1, 3.3, -0.2, 0.65), (0.2, 2.2, 0.55, 0.6)]):
        objs.append(sphere("tree_leaf", (dx * s, dy * s, dz * s), r * s, leaf[k % 2], seg=20))
    objs.append(cyl("tree_bed", (0, 0.06, 0), 0.6 * s, 0.12, mat("#8A7560", 0.8, name="soil"), seg=24))
    K.group(objs, p)


def street_lamp(p):
    m = mat("#2E3350", 0.4, metal=0.4, name="lamp_post")
    objs = [cyl("lamp_post", (0, 1.65, 0), 0.06, 3.3, m, seg=12),
            cyl("lamp_foot", (0, 0.15, 0), 0.14, 0.3, m, r2=0.1, seg=16),
            cyl("lamp_cap", (0, 3.62, 0), 0.05, 0.14, m, r2=0.2, seg=16),
            cyl("lamp_glass", (0, 3.42, 0), 0.15, 0.3, mat("#FFF0C8", 0.3, emit=0.8, name="lamp_glass"), r2=0.12, seg=16)]
    K.group(objs, p)


def cafe(p, rnd):
    wood = mat("#F4F1EA", 0.5, name="cafe_white")
    objs = [cyl("cafe_table", (0, 0.72, 0), 0.4, 0.04, wood, seg=28),
            cyl("cafe_leg", (0, 0.36, 0), 0.03, 0.7, mat("#3A3D46", 0.4, metal=0.5), seg=10),
            cyl("parasol_pole", (0, 1.3, 0), 0.025, 2.6, mat("#3A3D46", 0.4, metal=0.5), seg=10)]
    for k in range(8):
        a = k * math.pi / 4
        c = "#E8574A" if k % 2 else "#FFF4E4"
        objs.append(box("parasol", (math.cos(a) * 0.55, 2.35, math.sin(a) * 0.55), (1.1, 0.02, 0.45), mat(c, 0.8, name="parasol_" + c), bevel=0, rot=-a, rz=0.0, rx=0.0))
    objs.append(cyl("parasol_top", (0, 2.5, 0), 0.05, 0.12, mat("#3A3D46", 0.4), r2=1.15, seg=8))
    objs += [cyl("cup", (0.12, 0.79, 0.05), 0.04, 0.08, mat("#F4F1EA", 0.4), seg=14), cyl("cup", (-0.15, 0.79, -0.1), 0.04, 0.08, mat("#F4F1EA", 0.4), seg=14)]
    K.group(objs, p)
    C.chair_wood(p[0] - 0.65, p[2] + 0.1, rot=math.pi / 2, color="#3A3D46", seat="#E8574A")
    C.chair_wood(p[0] + 0.65, p[2] - 0.1, rot=-math.pi / 2, color="#3A3D46", seat="#E8574A")


def build(tex_dir):
    K.reset()
    rnd = random.Random(11)
    ground = K.tiles_mat("#C4B8A6", "#B8AC99", "#958A7A", size=0.5, name="ground")
    box("ground", (0, -0.05, (Z0 + Z1) / 2), (X1 - X0, 0.1, Z1 - Z0), ground, bevel=0)
    box("ground_walk", (0, 0.06, -8.9), (X1 - X0, 0.12, 2.4), mat("#B5AC9D", 0.8, var=0.05, var_scale=3, name="ground_walk"), bevel=0)
    box("ground_curb", (0, 0.07, -7.66), (X1 - X0, 0.14, 0.12), mat("#B0A898", 0.7, name="curb"), bevel=0.01)
    cols = ["#E9B28A", "#9FB7D9", "#E8D6A8", "#C49BC8", "#9FD1B8", "#E99A8A"]
    for i, x in enumerate([-9, -5.5, -2, 1.5, 5, 8.5]):
        house(x, -10.0 - 0.0 * (i % 2), 3.4, 6.6 + (i % 3) * 1.6, cols[i], i, rnd, tex_dir)
    stall(-3.0, ["#E8574A", "#FFF4E4"], "РЫБА", fish_goods, rnd, tex_dir)
    stall(1.2, ["#3F7FD9", "#FFF4E4"], "РЫБА", fish_goods, rnd, tex_dir)
    stall(5.2, ["#46B37B", "#FFF4E4"], "ОВОЩИ", veg_goods, rnd, tex_dir)
    for x in (-6.5, 3.2):
        street_lamp((x, 0, -4.5))
    C.bunting((-6.5, 3.35, -4.5), (3.2, 3.35, -4.5), n=22, sag=0.35)
    tree((-8.2, 0, -6.0), 1.0)
    tree((8.3, 0, -6.2), 1.1)
    tree((-10.5, 0, 1.0), 1.2)
    cafe((8.2, 0, -1.6), rnd)
    # crates, barrels, sacks, planters around the stalls
    crate = mat("#C9A06A", 0.7, var=0.1, var_scale=4, name="crate")
    for k, (cx, cy, cz, r) in enumerate([(-5.0, 0.2, -2.4, 0.2), (-5.0, 0.6, -2.4, -0.1), (-4.5, 0.2, -2.0, 0.5), (3.3, 0.2, -2.2, 0.3), (7.2, 0.2, -3.4, 0.0), (7.2, 0.6, -3.4, 0.2)]):
        box("crate", (cx, cy, cz), (0.5, 0.38, 0.42), crate, bevel=0.012, rot=r)
    bm_, hoop = mat("#B9874F", 0.6, var=0.1, var_scale=5, name="barrel"), mat("#4A4E5A", 0.4, metal=0.6, name="hoop")
    for bx, bz in ((-1.0, -4.4), (-0.4, -4.6)):
        cyl("barrel", (bx, 0.4, bz), 0.27, 0.8, bm_, seg=24)
        for hy in (0.15, 0.65):
            cyl("barrel_hoop", (bx, hy, bz), 0.285, 0.05, hoop, seg=24, bevel=0)
        cyl("barrel_lid", (bx, 0.805, bz), 0.24, 0.02, mat("#8C5E3C", 0.6, name="barrel_lid"), seg=24, bevel=0)
    for k in range(6):
        sphere("apple", (-0.4 + (k % 3) * 0.1 - 0.1, 0.86, -4.6 + (k // 3) * 0.1 - 0.05), 0.055, mat("#E8574A", 0.45, name="veg_#E8574A"), seg=12)
    for k, x in enumerate([-7.5, -3.6, 0.0, 3.6, 7.0]):
        box("planter", (x, 0.35, -7.95), (0.9, 0.46, 0.4), mat("#C9714B", 0.6, name="planter"), bevel=0.02)
        for q in range(6):
            sphere("bush", (x - 0.35 + q * 0.14, 0.62, -7.95), 0.12, mat("#4F9E5A", 0.6, var=0.1, var_scale=8, name="leaf"), seg=12)
    # street details on the open ground (flat: people can walk over them)
    cyl("ground_manhole", (2.6, 0.006, 1.2), 0.38, 0.012, mat("#5C5A58", 0.6, name="manhole"), seg=32, bevel=0)
    cyl("ground_manhole_ring", (2.6, 0.01, 1.2), 0.3, 0.012, mat("#6E6B68", 0.6, name="manhole2"), seg=32, bevel=0)
    for k in range(7):
        x, z = rnd.uniform(-9, 9), rnd.uniform(-6.5, 4.5)
        box("ground_leaf", (x, 0.004, z), (0.08, 0.004, 0.05), mat(["#E0A03C", "#C9714B"][k % 2], 0.8, name="leaf_dry"), bevel=0, rot=rnd.uniform(0, 3))
    # bench by the tree
    wood = mat("#8C5E3C", 0.5, var=0.08, var_scale=3, name="bench_wood")
    for k in range(3):
        box("bench", (-7.0, 0.45 + (0.25 if k == 2 else 0), -6.4 + k * 0.13 - (0.1 if k == 2 else 0)), (1.6, 0.05 if k < 2 else 0.25, 0.1 if k < 2 else 0.04), wood, bevel=0.008)
    for sx in (-0.7, 0.7):
        box("bench_leg", (-7.0 + sx, 0.22, -6.3), (0.05, 0.44, 0.34), mat("#3A3D46", 0.4, metal=0.5), bevel=0.006)
    return {
        "name": "market", "tone": {"exposure": -0.6, "contrast": 1.15, "sat": 1.25}, "bounds": [X0, 0, Z0, X1, TOP, Z1],
        "sun": {"dir": [0.5, -0.66, -0.56], "color": "#FFE4BC", "strength": 4.2, "angle": 2.0},
        "sky": {"color": "#BCD6F0", "strength": 1.1},
        "windows": [], "lamps": [], "outside": "none",
        "backdrop": {"kind": "day", "z": -13.0},
        "low_density": {"ground": 0.45, "house": 0.6},
    }
