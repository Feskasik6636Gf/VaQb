"""Reusable room parts for worldforge locations (skill coordinates: x right, y up, z toward the camera, metres).

Room = shell(...) + windows + props. Every function only adds static meshes; bake.py turns them into one lit model.
"""
import math
import random

from .. import kit as K
from ..kit import box, cyl, mat, plane, sphere, tube

PALETTE = ["#E8574A", "#3F7FD9", "#F2B233", "#46B37B", "#9B6BD3", "#3FB6A8", "#F08A3C", "#E26D9A"]


# ---------------- shell: floor, ceiling, walls with window openings ----------------
def _wall(name, axis, fixed, a, b, H, t, opens, m, inward):
    """Wall along axis 'x' (z = fixed) or 'z' (x = fixed) from a to b with openings [(centre, w, y0, y1)]."""
    opens = sorted(opens)
    edges = [a] + [e for c, w, _, _ in opens for e in (c - w / 2, c + w / 2)] + [b]
    off = -inward * t / 2

    def piece(u0, u1, y0, y1):
        if u1 - u0 < 1e-3 or y1 - y0 < 1e-3:
            return
        uc, yc = (u0 + u1) / 2, (y0 + y1) / 2
        if axis == "x":
            box(name, (uc, yc, fixed + off), (u1 - u0, y1 - y0, t), m, bevel=0)
        else:
            box(name, (fixed + off, yc, uc), (t, y1 - y0, u1 - u0), m, bevel=0)
    for i in range(0, len(edges), 2):
        piece(edges[i], edges[i + 1], 0, H)
    for c, w, y0, y1 in opens:
        piece(c - w / 2, c + w / 2, 0, y0)
        piece(c - w / 2, c + w / 2, y1, H)


def shell(W, D0, D1, H, wall, floor, ceil=None, windows=(), t=0.16, front=True, x0=None):
    """Closed box room x in [-W/2, W/2] (or [x0, x0+W]), z in [D0, D1]. windows: dicts {wall: back|front|left|right, at, w, y0, y1}."""
    xa = -W / 2 if x0 is None else x0
    xb = xa + W
    zc, L = (D0 + D1) / 2, D1 - D0
    box("floor", ((xa + xb) / 2, -0.05, zc), (W, 0.1, L), floor, bevel=0)
    if ceil is not None:
        box("ceiling", ((xa + xb) / 2, H + 0.05, zc), (W, 0.1, L), ceil, bevel=0)
    op = {k: [(w["at"], w["w"], w["y0"], w["y1"]) for w in windows if w["wall"] == k] for k in ("back", "front", "left", "right")}
    _wall("wall_back", "x", D0, xa - t, xb + t, H, t, op["back"], wall, inward=+1)
    if front:
        _wall("wall_front", "x", D1, xa - t, xb + t, H, t, op["front"], wall, inward=-1)
    _wall("wall_left", "z", xa, D0, D1, H, t, op["left"], wall, inward=+1)
    _wall("wall_right", "z", xb, D0, D1, H, t, op["right"], wall, inward=-1)
    return xa, xb


def window_info(win, xa, xb, D0, D1):
    """World-space window record for light portals / shafts / outside view (inward normal n)."""
    k = win["wall"]
    y = (win["y0"] + win["y1"]) / 2
    if k == "back":
        c, n = [win["at"], y, D0], [0, 0, 1]
    elif k == "front":
        c, n = [win["at"], y, D1], [0, 0, -1]
    elif k == "left":
        c, n = [xa, y, win["at"]], [1, 0, 0]
    else:
        c, n = [xb, y, win["at"]], [-1, 0, 0]
    return {"c": c, "n": n, "w": win["w"], "h": win["y1"] - win["y0"]}


def window_frames(win, xa, xb, D0, D1, frame="#F7F5F0", sill=True, split=0.68, curtains=None):
    fm = mat(frame, 0.4, name="window_frame_" + frame)
    info = window_info(win, xa, xb, D0, D1)
    cx, cy, cz = info["c"]
    nx, _, nz = info["n"]
    w, h = info["w"], info["h"]
    along_x = abs(nz) > 0.5          # window in a back/front wall: spans x

    def B(name, u, y, su, sy, d=0.09, dn=0.02):
        if along_x:
            box(name, (cx + u, y, cz + nz * dn), (su, sy, d), fm, bevel=0.01)
        else:
            box(name, (cx + nx * dn, y, cz + u), (d, sy, su), fm, bevel=0.01)
    for u in (-w / 2, 0, w / 2):
        B("win_v", u, cy, 0.07, h)
    for y in (cy - h / 2, cy - h / 2 + h * split, cy + h / 2):
        B("win_h", 0, y, w, 0.07)
    if sill:
        B("sill", 0, cy - h / 2 - 0.02, w + 0.2, 0.05, d=0.3, dn=0.08)
    if curtains:
        cm = mat(curtains, 0.85, var=0.06, var_scale=6, name="curtain_" + curtains)
        for s in (-1, 1):
            for k in range(4):
                u = s * (w / 2 + 0.1 + k * 0.1)
                r = 0.06
                if along_x:
                    cyl("curtain", (cx + u, cy + 0.15, cz + nz * 0.12), r, h + 0.6, cm, seg=12)
                else:
                    cyl("curtain", (cx + nx * 0.12, cy + 0.15, cz + u), r, h + 0.6, cm, seg=12)
        if along_x:
            cyl("curtain_rod", (cx, cy + h / 2 + 0.35, cz + nz * 0.12), 0.015, w + 1.2, mat("#3A3D46", 0.4, metal=0.6), axis="x", seg=8)
        else:
            cyl("curtain_rod", (cx + nx * 0.12, cy + h / 2 + 0.35, cz), 0.015, w + 1.2, mat("#3A3D46", 0.4, metal=0.6), axis="z", seg=8)
    return info


def wainscot(xa, xb, D0, D1, h, m, rail="#F6F2EA", skirt="#3E5F58", walls=("back", "left", "right", "front")):
    rm, sm = mat(rail, 0.5, name="rail"), mat(skirt, 0.5, name="skirt")
    W, L, zc, xc = xb - xa, D1 - D0, (D0 + D1) / 2, (xa + xb) / 2
    for k in walls:
        if k == "back":
            box("wains", (xc, h / 2, D0 + 0.012), (W, h, 0.024), m, bevel=0.004)
            box("rail", (xc, h, D0 + 0.03), (W, 0.05, 0.05), rm, bevel=0.01)
            box("skirting", (xc, 0.05, D0 + 0.03), (W, 0.1, 0.03), sm, bevel=0.005)
        elif k == "front":
            box("wains", (xc, h / 2, D1 - 0.012), (W, h, 0.024), m, bevel=0.004)
            box("rail", (xc, h, D1 - 0.03), (W, 0.05, 0.05), rm, bevel=0.01)
            box("skirting", (xc, 0.05, D1 - 0.03), (W, 0.1, 0.03), sm, bevel=0.005)
        elif k == "left":
            box("wains", (xa + 0.012, h / 2, zc), (0.024, h, L), m, bevel=0.004)
            box("rail", (xa + 0.03, h, zc), (0.05, 0.05, L), rm, bevel=0.01)
            box("skirting", (xa + 0.03, 0.05, zc), (0.03, 0.1, L), sm, bevel=0.005)
        else:
            box("wains", (xb - 0.012, h / 2, zc), (0.024, h, L), m, bevel=0.004)
            box("rail", (xb - 0.03, h, zc), (0.05, 0.05, L), rm, bevel=0.01)
            box("skirting", (xb - 0.03, 0.05, zc), (0.03, 0.1, L), sm, bevel=0.005)


# ---------------- lights you can see ----------------
def ceiling_panel(x, y, z, w=1.14, d=0.54, emit=6.0):
    box("lamp_rim", (x, y - 0.03, z), (w + 0.1, 0.05, d + 0.1), mat("#D8D8DA", 0.4, metal=0.2, name="lamp_rim"), bevel=0.01)
    box("lamp", (x, y - 0.058, z), (w, 0.012, d), mat("#FFF8EA", 0.3, emit=emit, name="lamp"), bevel=0)
    return (x, y - 0.1, z)


def pendant(x, y_ceil, z, drop=0.9, shade="#2E3350", r=0.28, emit=8.0):
    cord = mat("#222228", 0.5, name="cord")
    tube("cord", [(x, y_ceil, z), (x, y_ceil - drop, z)], 0.008, cord)
    cyl("shade", (x, y_ceil - drop - 0.12, z), r * 0.35, 0.26, mat(shade, 0.45, name="shade_" + shade), r2=r, seg=28)
    sphere("bulb", (x, y_ceil - drop - 0.24, z), 0.07, mat("#FFE6B0", 0.3, emit=emit, name="bulb"))
    return [x, y_ceil - drop - 0.32, z]


def garland(p0, p1, n=14, sag=0.35, emit=5.0):
    cord = mat("#3A3D46", 0.5, name="cord")
    pts = []
    for i in range(n):
        t = i / (n - 1)
        x = p0[0] + (p1[0] - p0[0]) * t
        z = p0[2] + (p1[2] - p0[2]) * t
        y = p0[1] + (p1[1] - p0[1]) * t - math.sin(t * math.pi) * sag
        pts.append((x, y, z))
    tube("garland_cord", pts, 0.006, cord)
    for i, q in enumerate(pts):
        c = ["#FFC94D", "#FF6F5E", "#7FE08A", "#6FB5FF"][i % 4]
        sphere("bulb", (q[0], q[1] - 0.05, q[2]), 0.045, mat(c, 0.3, emit=emit, name="garland_" + c), scale=(1, 1.3, 1), seg=12)
    return pts


def bunting(p0, p1, n=16, sag=0.25):
    cord = mat("#F4F1EA", 0.6, name="cord_w")
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t - math.sin(t * math.pi) * sag, p0[2] + (p1[2] - p0[2]) * t))
    tube("bunting_cord", pts, 0.005, cord)
    for i in range(n):
        a, b = pts[i], pts[i + 1]
        c = PALETTE[i % len(PALETTE)]
        mx, my, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2
        dx, dz = b[0] - a[0], b[2] - a[2]
        rot = math.atan2(-dz, dx)
        L = math.hypot(dx, dz) * 0.8
        ux, uz = dx / max(math.hypot(dx, dz), 1e-6), dz / max(math.hypot(dx, dz), 1e-6)
        h = L * 1.1
        tri("flag", [(mx - ux * L / 2, my, mz - uz * L / 2), (mx + ux * L / 2, my, mz + uz * L / 2), (mx, my - h, mz)], mat(c, 0.8, name="flag_" + c))


def tri(name, pts, m):
    """Single triangle through 3 skill points (flags, pennants). Two-sided in Cycles."""
    import bpy
    me = bpy.data.meshes.new(name)
    # two faces (front + back): the baked model is drawn one-sided in the film
    from mathutils import Vector
    a, b, c = (Vector(K.P(*q)) for q in pts)
    n = (b - a).cross(c - a).normalized() * 0.003          # back face 3 mm behind: no coplanar faces in the bake
    me.from_pydata([a, b, c, a - n, b - n, c - n], [], [(0, 1, 2), (3, 5, 4)])
    me.uv_layers.new(name="UVMap")
    return K._obj(name, me, m)


# ---------------- furniture & props ----------------
def plant(p, s=1.0, big=False, pot="#C9714B", rot=0.0):
    pm = mat(pot, 0.6, name="pot_" + pot)
    leaf = mat("#4F9E5A", 0.55, var=0.12, var_scale=8, name="leaf")
    leaf2 = mat("#3E8650", 0.55, name="leaf2")
    objs = [cyl("pot", (0, 0.13 * s, 0), 0.12 * s, 0.26 * s, pm, r2=0.15 * s, seg=20)]
    n = 10 if big else 6
    for i in range(n):
        a = i * 2.4
        r = (0.08 + 0.05 * (i % 3)) * s
        objs.append(sphere("leaf", (math.cos(a) * r, (0.38 + 0.12 * (i % 3) + (0.3 if big else 0) * (i / n)) * s, math.sin(a) * r),
                           (0.11 if big else 0.09) * s, leaf if i % 2 else leaf2, scale=(1.0, 0.7, 1.0), seg=12))
    K.group(objs, p, rot)


def books_row(x0, x1, y, z, depth, rnd, cols=PALETTE, axis="x", lean=0.12):
    u = x0
    while u < x1 - 0.03:
        t = rnd.uniform(0.03, 0.07)
        h = rnd.uniform(0.2, 0.32)
        if rnd.random() < 0.08:
            u += 0.08
            continue
        m = mat(rnd.choice(cols + ["#F4F1EA", "#5C6B8A"]), 0.7, name=None)
        tilt = rnd.uniform(-lean, lean) if rnd.random() < 0.12 else 0
        if axis == "x":
            box("book", (u + t / 2, y + h / 2, z), (t, h, depth), m, bevel=0.004, rz=tilt)
        else:
            box("book", (x0 * 0 + z, y + h / 2, u + t / 2), (depth, h, t), m, bevel=0.004, rx=tilt)
        u += t + 0.004


def bookshelf(x, z, rot=0.0, w=1.6, h=2.0, d=0.38, rnd=None, wood="#7C5236", back="#A9744E", shelves=4, fill=0.9):
    """Open bookcase facing +z (rot turns it about the vertical)."""
    rnd = rnd or random.Random(int(x * 13 + z * 7))
    dm, bm = mat(wood, 0.5, name="wood_" + wood), mat(back, 0.5, var=0.08, var_scale=3, name="wood_" + back)
    objs = [box("shelf_side", (-w / 2, h / 2, 0), (0.04, h, d), dm, bevel=0.008),
            box("shelf_side", (w / 2, h / 2, 0), (0.04, h, d), dm, bevel=0.008),
            box("shelf_top", (0, h, 0), (w + 0.04, 0.04, d + 0.02), dm, bevel=0.008),
            box("shelf_back", (0, h / 2, -d / 2 + 0.015), (w, h, 0.03), bm, bevel=0.004)]
    ys = [0.06 + i * (h - 0.1) / shelves for i in range(shelves)]
    for y in ys:
        objs.append(box("shelf_board", (0, y, 0), (w, 0.03, d - 0.02), dm, bevel=0.006))
    K.group(objs, (x, 0, z), rot)
    # books are built in local coords then moved the same way
    import bpy
    before = set(bpy.context.scene.objects)
    for y in ys:
        if rnd.random() < fill:
            books_row(-w / 2 + 0.04, w / 2 - 0.04 - rnd.uniform(0, 0.4), y + 0.016, 0.02, d * 0.7, rnd)
        else:
            for k in range(3):
                box("box", (-w / 2 + 0.25 + k * 0.45, y + 0.12, 0), (0.3, 0.22, d * 0.7), mat(rnd.choice(PALETTE), 0.6), bevel=0.02, seg=3)
    new = [o for o in bpy.context.scene.objects if o not in before]
    K.group(new, (x, 0, z), rot)


def poster(name, p, w, h, draw, tex_dir, facing="z", frame="#2E3350", res=500):
    path = K.paint("poster_" + name, int(w * res), int(h * res), draw, tex_dir)
    fm = mat(frame, 0.5, name="poster_frame_" + frame)
    sgn = {"z": 1, "-z": -1, "x": 1, "-x": -1}[facing]
    if facing in ("z", "-z"):
        box("poster_frame", (p[0], p[1], p[2] - sgn * 0.005), (w + 0.06, h + 0.06, 0.02), fm, bevel=0.005)
        plane("poster", (p[0], p[1], p[2] + sgn * 0.008), w, h, K.image_mat(path, 0.8), facing=facing)
    else:
        box("poster_frame", (p[0] - sgn * 0.005, p[1], p[2]), (0.02, h + 0.06, w + 0.06), fm, bevel=0.005)
        plane("poster", (p[0] + sgn * 0.008, p[1], p[2]), w, h, K.image_mat(path, 0.8), facing=facing)


def clock(p, facing="z", r=0.24):
    ax = "z" if facing in ("z", "-z") else "x"
    sg = 1 if facing in ("z", "x") else -1
    off = lambda d: (p[0] + (sg * d if ax == "x" else 0), p[1], p[2] + (sg * d if ax == "z" else 0))   # noqa
    cyl("clock_rim", off(0.02), r, 0.05, mat("#2E3350", 0.4, name="clock_rim"), axis=ax, seg=40)
    cyl("clock_face", off(0.047), r * 0.88, 0.006, mat("#FBF8F0", 0.5, name="clock_face"), axis=ax, seg=40, bevel=0)
    hm = mat("#222228", 0.5, name="hand")
    if ax == "z":
        box("hand", (p[0] + 0.04, p[1] + 0.03, p[2] + sg * 0.055), (0.11, 0.016, 0.006), hm, rz=0.5, bevel=0)
        box("hand", (p[0], p[1] + 0.07, p[2] + sg * 0.058), (0.012, 0.15, 0.006), hm, bevel=0)
    else:
        box("hand", (p[0] + sg * 0.055, p[1] + 0.03, p[2] + 0.04), (0.006, 0.016, 0.11), hm, rx=0.5, bevel=0)
        box("hand", (p[0] + sg * 0.058, p[1] + 0.07, p[2]), (0.006, 0.15, 0.012), hm, bevel=0)


def door(p, facing="z", w=1.0, h=2.1, color="#B97A4E", frame="#F6F2EA"):
    dm = mat(color, 0.5, var=0.06, name="door_" + color)
    fm = mat(frame, 0.5, name="door_frame_" + frame)
    hm = mat("#D8D2C4", 0.3, metal=0.8, name="handle")
    sg = 1 if facing in ("z", "x") else -1
    if facing in ("z", "-z"):
        box("door_frame", (p[0], h / 2 + 0.05, p[2] + sg * 0.01), (w + 0.14, h + 0.1, 0.04), fm, bevel=0.01)
        box("door", (p[0], h / 2, p[2] + sg * 0.03), (w, h, 0.05), dm, bevel=0.01)
        for k in (0, 1):
            box("door_panel", (p[0], 0.55 + k * 0.95, p[2] + sg * 0.06), (w * 0.7, 0.75, 0.012), dm, bevel=0.01)
        cyl("door_handle", (p[0] + w * 0.38, 1.0, p[2] + sg * 0.08), 0.02, 0.12, hm, axis="x", seg=10)
    else:
        box("door_frame", (p[0] + sg * 0.01, h / 2 + 0.05, p[2]), (0.04, h + 0.1, w + 0.14), fm, bevel=0.01)
        box("door", (p[0] + sg * 0.03, h / 2, p[2]), (0.05, h, w), dm, bevel=0.01)
        for k in (0, 1):
            box("door_panel", (p[0] + sg * 0.06, 0.55 + k * 0.95, p[2]), (0.012, 0.75, w * 0.7), dm, bevel=0.01)
        cyl("door_handle", (p[0] + sg * 0.08, 1.0, p[2] + w * 0.38), 0.02, 0.12, hm, axis="z", seg=10)


def rug(p, w, d, color, border=None, round_=False):
    m = mat(color, 0.95, var=0.06, var_scale=12, name="rug_" + color)
    if round_:
        cyl("rug", (p[0], 0.008, p[2]), w / 2, 0.016, m, seg=48, bevel=0.004)
        if border:
            cyl("rug_ring", (p[0], 0.012, p[2]), w / 2 * 0.78, 0.016, mat(border, 0.95, name="rug_" + border), seg=48, bevel=0)
            cyl("rug_in", (p[0], 0.016, p[2]), w / 2 * 0.7, 0.016, m, seg=48, bevel=0)
    else:
        box("rug", (p[0], 0.008, p[2]), (w, 0.016, d), m, bevel=0.004)
        if border:
            bm = mat(border, 0.95, name="rug_" + border)
            for s in (-1, 1):
                box("rug_border", (p[0], 0.017, p[2] + s * (d / 2 - 0.08)), (w - 0.1, 0.004, 0.06), bm, bevel=0)
                box("rug_border", (p[0] + s * (w / 2 - 0.08), 0.017, p[2]), (0.06, 0.004, d - 0.1), bm, bevel=0)


def chair_wood(x, z, rot=0.0, color="#8C5E3C", seat="#C96F86", h=0.46):
    wm, sm = mat(color, 0.5, var=0.06, name="wood_" + color), mat(seat, 0.8, name="cushion_" + seat)
    objs = [box("chair_seat", (0, h - 0.02, 0), (0.44, 0.04, 0.42), wm, bevel=0.01),
            box("chair_cushion", (0, h + 0.015, 0.01), (0.38, 0.04, 0.36), sm, bevel=0.018, seg=3)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            objs.append(box("chair_leg", (sx * 0.19, (h - 0.04) / 2, sz * 0.18), (0.04, h - 0.04, 0.04), wm, bevel=0.006))
        objs.append(box("chair_post", (sx * 0.19, h + 0.25, 0.19), (0.04, 0.5, 0.04), wm, bevel=0.006))
    for y in (h + 0.3, h + 0.46):
        objs.append(box("chair_rail", (0, y, 0.19), (0.38, 0.06, 0.03), wm, bevel=0.006))
    K.group(objs, (x, 0, z), rot)


def office_chair(x, z, rot=0.0, color="#2E3350"):
    ch = mat(color, 0.6, name="office_chair_" + color)
    metal = mat("#3A3D46", 0.35, metal=0.6, name="metal_dark")
    objs = [box("oc_seat", (0, 0.5, 0), (0.5, 0.08, 0.48), ch, bevel=0.03, seg=3),
            box("oc_back", (0, 0.88, 0.24), (0.46, 0.55, 0.06), ch, bevel=0.03, seg=3),
            cyl("oc_post", (0, 0.27, 0), 0.025, 0.42, metal, seg=12)]
    for i in range(5):
        a = i * 2 * math.pi / 5
        objs.append(tube("oc_leg", [(0, 0.06, 0), (0.28 * math.cos(a), 0.05, 0.28 * math.sin(a))], 0.016, metal))
        objs.append(sphere("oc_wheel", (0.28 * math.cos(a), 0.03, 0.28 * math.sin(a)), 0.03, metal))
    K.group(objs, (x, 0, z), rot)


def mug(p, color="#F4F1EA"):
    cyl("mug", p, 0.045, 0.1, mat(color, 0.3, name="mug_" + color), seg=20)


def bin_(p, color="#5C6B8A"):
    cyl("bin", (p[0], 0.25, p[2]), 0.2, 0.5, mat(color, 0.5, name="bin_" + color), r2=0.23, seg=24)


def sky_tint(day="day"):
    return {"day": ("#BFD3EA", 0.8), "morning": ("#F4D2B8", 0.7), "evening": ("#6F6A9E", 0.25), "night": ("#1C2347", 0.08)}[day]
