"""Garment library. Garments ARE the body surface where they cover it (no skin is
generated underneath), every layer is strictly larger than the one below, and every
detail (pocket, collar, drawstring, tie, buttons) is sampled from the surface it lies
on — so by construction there is no clipping and nothing floats.

Each builder returns a list of Part dicts: {name, md, mats, thicken, outline}
`mats` are material specs resolved by the builder: (color, pattern|None, shadow_tint|None).
"""
from __future__ import annotations

import math

import numpy as np

from . import body as bd
from . import skeleton as sk
from . import style
from .geom import (MeshData, catmull_rom, ellipsoid, join, loop_band, normalize, orient_outward,
                   smoothstep, spow, superellipsoid, superellipsoid_front_y, surface_patch, sweep,
                   torus_ring)

INK = ("ink", None, None)


class Shell:
    """Torso garment shape (superellipsoid) with surface queries."""

    def __init__(self, b: sk.Body, grow=0.0, hem_z=None, top_z=None, e_v=0.30, e_h=None):
        a, bb, c, ctr = b.torso_dims(grow)
        top = (top_z if top_z is not None else b.d["torso_top"]) + grow * 0.5
        hem = hem_z if hem_z is not None else b.d["torso_bot"] - grow * 0.3
        self.a, self.b = a, bb
        self.c = (top - hem) / 2
        self.ctr = np.array([0, 0, (top + hem) / 2])
        self.top, self.hem = top, hem
        self.e_v = e_v
        self.e_h = e_h if e_h is not None else b.TORSO_EH
        base_taper = b.torso_taper()
        zc0, c0 = b.d["torso_cz"], b.d["torso_h"] / 2

        def taper(zn):
            z = self.ctr[2] + zn * self.c
            return base_taper((z - zc0) / c0)
        self.taper = taper

    def mesh(self, nu=64, nv=40):
        # boxy (non-default) cross-sections: equal-arc sampling so the flat front gets real faces
        return superellipsoid(self.a, self.b, self.c, self.e_v, self.e_h, nu=nu, nv=nv,
                              taper=self.taper, center=self.ctr, arc_u=self.e_h < 0.45)

    def front_y(self, x, z):
        return superellipsoid_front_y(x, z - self.ctr[2], self.a, self.b, self.c, self.e_v, self.e_h, self.taper)

    def back_y(self, x, z):
        return -self.front_y(x, z)

    def loop(self, z, n=64, grow=0.0):
        zn = np.clip((z - self.ctr[2]) / self.c, -0.999, 0.999)
        sx, sy = self.taper(zn)
        k = (1 - abs(zn) ** (2 / self.e_v)) ** (self.e_v / 2)
        a, b = self.a * sx * k + grow, self.b * sy * k + grow
        us = np.linspace(-math.pi, math.pi, n, endpoint=False)
        x = a * spow(np.cos(us), self.e_h)
        y = b * spow(np.sin(us), self.e_h)
        pts = np.stack([x, y, np.full(n, z)], -1)
        # outward normal of a superellipse (gradient)
        nx = np.sign(x) * np.abs(x / a) ** (2 / self.e_h - 1) / a
        ny = np.sign(y) * np.abs(y / b) ** (2 / self.e_h - 1) / b
        nrm = normalize(np.stack([nx, ny, np.zeros(n)], -1))
        return pts, nrm

    def half_width(self, z):
        p, _ = self.loop(z, n=4)
        return float(np.max(np.abs(p[:, 0])))


def _part(name, md, mats, thicken=0.0, outline=True, ink_range=(0.62, 1.0)):
    return dict(name=name, md=md, mats=mats, thicken=thicken, outline=outline, ink_range=ink_range)


def _rib_spec(col, dark=0.82):
    c = style.color(col) if isinstance(col, str) else col
    return (c, {"type": "ribs", "dark": dark}, None)


# ---------------------------------------------------------------------------
# Sleeves and cuffs (follow the exact same path as the skin arm)
# ---------------------------------------------------------------------------

def sleeve(b, side, length=1.0, loose=1.16, flare=0.06, mat=0):
    t1 = min(1.0, length)
    p = bd.arm_path(b, side, -0.02, t1, n=30)
    r0 = b.d["arm_r"] * loose
    rr = r0 * (1 + flare * np.linspace(0, 1, len(p)) ** 2)
    m = sweep(p, rr, ring=28, cap0="round", cap1="flat")
    m.set_material(mat)
    sk.weights_arm(m, b, side)
    return m, rr[-1], p[-1], normalize(p[-1] - p[-2])


def cuff(b, side, center, axis, r, height=0.075, mat=1):
    H = b.H
    m = torus_ring(center - axis * height * H * 0.35, axis, r + 0.002 * H, 0.022 * H, ring=36, tube=10,
                   flat=1.0, height_scale=height * H / (0.044 * H))
    m.set_material(mat)
    sk.weights_arm(m, b, side)
    return orient_outward(m)


def hem_band(b, shell: Shell, z=None, height=0.085, thick=0.024, mat=1):
    H = b.H
    z = shell.hem + height * H * 0.45 if z is None else z
    loop, nrm = shell.loop(z, n=72)
    m = loop_band(loop, nrm, (0, 0, 1), height * H, thick * H)
    m.set_material(mat)
    return sk.weights_torso(m, b)


def crew_collar(b, shell: Shell, r_extra=0.035, tube=0.03, mat=1):
    H = b.H
    zc = shell.top - 0.012 * H
    r = b.d["neck_r"] + r_extra * H
    m = torus_ring((0, 0.004 * H, zc), (0, 0, 1), r, tube * H, ring=40, tube=12, flat=0.75, height_scale=0.9)
    m.set_material(mat)
    m = orient_outward(m)
    m.groups["chest"] = np.ones(m.nv)
    return m


def hood(b, shell: Shell, mat=0, inner_mat=None):
    """Folded hood: a thick roll behind the neck that comes forward into a V on the chest."""
    H = b.H
    nr = b.d["neck_r"]
    top = shell.top
    ctrl = []
    for s in np.linspace(-1, 1, 9):
        phi = s * math.pi * 0.62
        rad = nr + 0.075 * H + 0.03 * H * math.cos(phi)
        ctrl.append([rad * math.sin(phi), rad * math.cos(phi) * 1.1, top + 0.015 * H + 0.03 * H * math.cos(phi)])
    # front ends come down onto the chest
    for sgn, idx in ((-1, 0), (1, -1)):
        x = sgn * 0.055 * H
        z = top - 0.16 * H
        y = float(shell.front_y(x, z)) + 0.012 * H
        if idx == 0:
            ctrl.insert(0, [x, y, z])
        else:
            ctrl.append([x, y, z])
    path = catmull_rom(ctrl, n=60)
    s = np.linspace(-1, 1, len(path))
    rad = 0.032 * H + 0.06 * H * np.cos(s * math.pi / 2) ** 1.5
    m = sweep(path, rad, ring=20, flat=0.85, up_hint=(0, 0, 1), cap0="round", cap1="round", cap_rings=4)
    m.set_material(mat)
    m.groups["chest"] = np.ones(m.nv)
    ends = [path[0], path[-1]]
    return m, ends


def hood_back(b, shell: Shell, mat=0):
    """The hood lying flat on the upper back (flat-cartoon look): a tapered panel under the collar roll."""
    H = b.H
    nr = b.d["neck_r"]
    zt, zb = shell.top - 0.02 * H, shell.top - 0.46 * H
    wt, wb = nr + 0.17 * H, 0.10 * H
    c = [(-wt, zt), (wt, zt), (wb, zb), (-wb, zb)]
    m = surface_patch(c, shell.back_y, 0.014 * H, nu=14, nv=12, front=False)
    # round the lower end into a U
    v = m.verts
    zn = np.clip((zt - v[:, 2]) / (zt - zb), 0, 1)
    v[:, 0] *= 1 - 0.35 * zn ** 3
    m.set_material(mat)
    return sk.weights_torso(m, b)


def lapels(b, shell: Shell, ow, mat=0):
    """Blazer lapels (flat-cartoon look): two tapered flaps folded back along the open front."""
    H = b.H
    zt, zb = shell.top - 0.03 * H, shell.top - 0.42 * H
    parts = []
    for sgn in (-1, 1):
        c = [(sgn * (ow - 0.004 * H), zt), (sgn * (ow + 0.12 * H), zt - 0.03 * H),
             (sgn * (ow + 0.004 * H), zb), (sgn * (ow - 0.004 * H), zb)]
        if sgn > 0:
            c = [c[1], c[0], c[3], c[2]]
        parts.append(surface_patch(c, shell.front_y, 0.016 * H, nu=8, nv=14, front=True))
    m = join(*parts)
    m.set_material(mat)
    return sk.weights_torso(m, b)


def drawstrings(b, shell: Shell, starts, length=0.36, mat=2, tip_mat=2):
    H = b.H
    parts = []
    for st in starts:
        x0 = float(st[0]) * 0.85
        zs = np.linspace(st[2] - 0.01 * H, st[2] - length * H, 14)
        xs = x0 + np.sin(np.linspace(0, 1, len(zs)) * 1.3) * 0.006 * H * np.sign(x0)
        ys = np.array([float(shell.front_y(x, z)) for x, z in zip(xs, zs)]) - 0.016 * H
        path = np.stack([xs, ys, zs], -1)
        m = sweep(path, 0.0115 * H, ring=10, cap0="round", cap1="round", cap_rings=3)
        m.set_material(mat)
        tip = sweep(np.array([path[-1] + [0, 0, 0.035 * H], path[-1] - [0, 0.0, 0.01 * H]]), 0.016 * H, ring=10,
                    cap_rings=3)
        tip.set_material(tip_mat)
        parts += [m, tip]
    m = join(*parts)
    m.groups["chest"] = np.ones(m.nv)
    return m


def kangaroo_pocket(b, shell: Shell, mat=0, rect=False):
    H = b.H
    tw = shell.a * 2
    zt = shell.hem + (shell.top - shell.hem) * (0.38 if rect else 0.42)
    zb = shell.hem + 0.10 * H
    c = [(-tw * 0.27, zt), (tw * 0.27, zt), (tw * 0.36, zb), (-tw * 0.36, zb)]
    if rect:   # flat-cartoon pocket: wide rectangle
        c = [(-tw * 0.31, zt), (tw * 0.31, zt), (tw * 0.33, zb), (-tw * 0.33, zb)]
    m = surface_patch(c, shell.front_y, 0.010 * H, nu=12, nv=8)
    m.set_material(mat)
    return sk.weights_torso(m, b)


def shirt_collar(b, shell: Shell, mat=0, spread=1.0):
    """Two folded collar points lying on the chest around the neck + a band."""
    H = b.H
    nr = b.d["neck_r"]
    parts = []
    for sgn in (-1, 1):
        x_in, x_out = sgn * (0.01 * H), sgn * (nr + 0.07 * H) * spread
        c = [(sgn * nr * 0.7, shell.top + 0.005 * H), (x_out, shell.top - 0.01 * H),
             (sgn * 0.05 * H, shell.top - 0.13 * H), (x_in, shell.top - 0.075 * H)]
        if sgn < 0:
            c = [c[1], c[0], c[3], c[2]]
        parts.append(surface_patch(c, lambda x, z: shell.front_y(x, z), 0.010 * H, nu=6, nv=6))
    band_ = torus_ring((0, 0.004 * H, shell.top + 0.008 * H), (0, 0, 1), nr + 0.022 * H, 0.022 * H, ring=36,
                       tube=10, flat=0.7, height_scale=1.3)
    parts.append(orient_outward(band_))
    m = join(*parts)
    m.set_material(mat)
    m.groups["chest"] = np.ones(m.nv)
    return m


def placket(b, shell: Shell, n_buttons=4, mat_btn=1, ink=3, z_top=None):
    H = b.H
    z0 = (z_top if z_top is not None else shell.top - 0.10 * H)
    zs = np.linspace(z0, shell.hem + 0.06 * H, 16)
    ys = np.array([float(shell.front_y(0.0, z)) for z in zs]) - 0.004 * H
    line = sweep(np.stack([np.zeros_like(zs) + 0.012 * H, ys, zs], -1), 0.0055 * H, ring=8, cap_rings=2)
    line.set_material(ink)
    parts = [line]
    for z in np.linspace(z0 - 0.03 * H, shell.hem + 0.12 * H, n_buttons):
        y = float(shell.front_y(-0.02 * H, z))
        btn = ellipsoid(0.017 * H, 0.008 * H, 0.017 * H, nu=14, nv=8, center=(-0.022 * H, y - 0.002 * H, z))
        btn.set_material(mat_btn)
        parts.append(btn)
    m = join(*parts)
    return sk.weights_torso(m, b)


def necktie(b, shell: Shell, mat=0, length=0.62):
    H = b.H
    zt = shell.top - 0.035 * H
    zb = zt - length * H
    knot_y = float(shell.front_y(0, zt - 0.03 * H)) - 0.018 * H
    knot = ellipsoid(0.032 * H, 0.022 * H, 0.04 * H, nu=16, nv=12, center=(0, knot_y, zt - 0.03 * H))
    w0, w1 = 0.035 * H, 0.06 * H
    blade = surface_patch([(-w0, zt - 0.06 * H), (w0, zt - 0.06 * H), (w1, zb + 0.06 * H), (-w1, zb + 0.06 * H)],
                          shell.front_y, 0.009 * H, nu=4, nv=14)
    tip = surface_patch([(-w1, zb + 0.06 * H), (w1, zb + 0.06 * H), (0.004 * H, zb), (-0.004 * H, zb)],
                        shell.front_y, 0.009 * H, nu=4, nv=4)
    m = join(knot, blade, tip)
    m.set_material(mat)
    return sk.weights_torso(m, b)


# ---------------------------------------------------------------------------
# TOPS
# ---------------------------------------------------------------------------

def top_garment(b: sk.Body, spec: dict, layer=0):
    """spec: {type, color, color2, pattern, sleeves, pocket, hood, collar, tie, open}"""
    t = spec.get("type", "tshirt")
    H = b.H
    col = style.color(spec.get("color", "blue"))
    col2 = style.color(spec.get("color2", spec.get("color", "blue")))
    accent = style.color(spec.get("accent", "white"))
    grow = layer * 0.028 * H
    shell = Shell(b, grow=grow, hem_z=spec.get("hem_z"))
    pattern = spec.get("pattern")
    main_pat = None
    if pattern and pattern.get("type") == "stripes":
        main_pat = {"type": "stripes", "color2": style.color(pattern.get("color2", "white")),
                    "freq": pattern.get("freq", 7), "width": pattern.get("width", 0.5)}
    mats = [(col, main_pat, None), (col2, None, None), (accent, None, None), INK]
    parts = []
    info = {"sleeve_len": 0.0, "shell": shell, "hem_z": shell.hem}

    defaults = {
        "hoodie": dict(sleeves=1.0, hood=True, pocket=True, hem=True, cuffs=True, collar="hood"),
        "tshirt": dict(sleeves=0.42, collar="crew"),
        "longsleeve": dict(sleeves=1.0, collar="crew", cuffs=False),
        "sweater": dict(sleeves=1.0, collar="crew", hem=True, cuffs=True, rib=True),
        "shirt": dict(sleeves=1.0, collar="shirt", placket=True, cuffs=True),
        "polo": dict(sleeves=0.42, collar="shirt", placket=True, n_buttons=2),
        "jacket": dict(sleeves=1.0, open=True, collar="jacket", hem=True, cuffs=True),
        "vest": dict(sleeves=0.0, open=True, collar="none", hem=True),
        "tank": dict(sleeves=0.0, collar="crew"),
    }
    o = dict(defaults.get(t, defaults["tshirt"]))
    o.update({k: v for k, v in spec.items() if k in ("sleeves", "hood", "pocket", "hem", "cuffs", "collar",
                                                    "placket", "tie", "open", "n_buttons", "rib")})

    body_m = shell.mesh()
    if o.get("open"):
        ow = spec.get("open_width", 0.11) * H
        keep = []
        for fi, f in enumerate(body_m.faces):
            c = body_m.verts[f].mean(0)
            if not (abs(c[0]) < ow and c[1] < 0):
                keep.append(fi)
        body_m.faces = [body_m.faces[i] for i in keep]
        body_m.uv = [body_m.uv[i] for i in keep]
        body_m.mat = [0] * len(body_m.faces)
        # open garments need real thickness
    body_m.set_material(0)
    sk.weights_torso(body_m, b)
    torso_parts = [body_m]
    arm_parts = []

    sl = float(o.get("sleeves", 0.0))
    info["sleeve_len"] = sl
    if sl > 0:
        for side in ("L", "R"):
            m, r_end, p_end, axis = sleeve(b, side, sl, loose=1.16 + layer * 0.12, mat=1 if t in ("jacket",) and spec.get("color2") else 0)
            arm_parts.append(m)
            if o.get("cuffs"):
                arm_parts.append(cuff(b, side, p_end, axis, r_end, mat=1 if o.get("rib", True) else 0))
            elif sl < 0.9:
                arm_parts.append(cuff(b, side, p_end, axis, r_end * 0.98, height=0.05, mat=0))
    if o.get("hem"):
        torso_parts.append(hem_band(b, shell, mat=1))
    collar = o.get("collar", "crew")
    if collar == "crew":
        torso_parts.append(crew_collar(b, shell, mat=1 if t == "sweater" else 0))
    elif collar == "hood" and o.get("hood", True):
        hm, ends = hood(b, shell, mat=0)
        torso_parts.append(hm)
        if spec.get("hood_back", bool(style.look("flat"))):
            torso_parts.append(hood_back(b, shell, mat=0))
        torso_parts.append(drawstrings(b, shell, ends, mat=2, tip_mat=2))
    elif collar == "shirt":
        torso_parts.append(shirt_collar(b, shell, mat=0 if t != "polo" else 0))
    elif collar == "jacket":
        # back collar roll + lapel strips along the opening
        hm, _ = hood(b, shell, mat=1)
        flat = bool(style.look("flat"))
        hm.verts = (hm.verts - [0, 0, shell.top]) * [1, 1, 0.32 if flat else 0.55] + [0, 0, shell.top]
        torso_parts.append(hm)
        if flat and spec.get("lapels", True):
            torso_parts.append(lapels(b, shell, spec.get("open_width", 0.11) * H, mat=0))
    if o.get("pocket"):
        pm = 0
        if style.look("flat"):      # flat look: the pocket reads as a lighter panel
            mats.append((tuple(min(1.0, c * 1.25) for c in col), None, None))
            pm = len(mats) - 1
        torso_parts.append(kangaroo_pocket(b, shell, mat=pm, rect=bool(style.look("flat"))))
    if o.get("placket"):
        torso_parts.append(placket(b, shell, n_buttons=o.get("n_buttons", 4), mat_btn=2, ink=3,
                                   z_top=shell.top - (0.12 if t == "polo" else 0.10) * H))
    if o.get("tie"):
        tie_col = style.color(spec.get("tie_color", "blue"))
        mats.append((tie_col, None, None))
        torso_parts.append(necktie(b, shell, mat=len(mats) - 1))

    md = join(*torso_parts, *arm_parts)
    thick = 0.012 * H if o.get("open") else 0.0
    if o.get("open"):
        # thicken only the open shell: do it geometrically for the main body
        pass
    parts.append(_part(f"top_{t}_{layer}", md, mats, thicken=thick))
    info["covers_arms_to"] = sl
    info["open"] = bool(o.get("open"))
    return parts, info


# ---------------------------------------------------------------------------
# BOTTOMS
# ---------------------------------------------------------------------------

def bottom_garment(b: sk.Body, spec: dict, top_hem_z: float, shell: "Shell" = None):
    t = spec.get("type", "pants")
    H = b.H
    col = style.color(spec.get("color", "charcoal"))
    col2 = style.color(spec.get("color2", spec.get("color", "charcoal")))
    mats = [(col, None, None), (col2, None, None), (style.color("white"), None, None), INK]
    parts, info = [], {}
    d = b.d
    crotch = d["hip_z"] - 0.10 * H
    waist = d["torso_bot"] + 0.40 * d["torso_h"]
    # pelvis block (mostly hidden under the top)
    a, bb, c, ctr = b.torso_dims(-0.012 * H)
    pz0, pz1 = crotch - 0.05 * H, waist
    pelvis = superellipsoid(a * 0.97, bb * 0.95, (pz1 - pz0) / 2, e_v=0.45, e_h=0.55, nu=48, nv=20,
                            center=(0, 0, (pz0 + pz1) / 2))
    pelvis.set_material(0)
    sk.weights_lower_body(pelvis, b)
    pieces = []
    if t in ("pants", "jeans", "wide_pants", "joggers", "shorts"):
        pieces.append(pelvis)
        cover = 0.46 if t == "shorts" else 1.0
        z_end = d["ankle_z"] + 0.005 * H if cover >= 1 else None
        for side in ("L", "R"):
            p = bd.leg_path(b, side, 0.0, cover if cover < 1 else 1.0, n=30, z_end=z_end)
            r0 = d["leg_r"] * (1.18 if t != "joggers" else 1.12)
            grow_max = {"wide_pants": 1.28, "shorts": 1.24, "joggers": 1.0}.get(t, 1.08)
            r0 = min(r0, (abs(b.j[f"hip.{side}"][0]) * 0.96 - (0.02 * H if t == "shorts" else 0)) / grow_max)
            prof = np.linspace(0, 1, len(p))
            if t == "wide_pants":
                rr = r0 * (1 + 0.28 * prof ** 1.5)
            elif t == "joggers":
                rr = r0 * (1 - 0.18 * smoothstep(0.6, 1.0, prof))
            elif t == "shorts":
                rr = r0 * (1.12 + 0.10 * prof)
            else:
                rr = r0 * (1 + 0.07 * prof)
            # never cross the mid-plane anywhere along the leg (feet are closer than hips)
            gap = {"shorts": 0.03 * H, "jeans": 0.026 * H, "joggers": 0.032 * H}.get(t, 0.012 * H)  # > cuff tube
            rr = np.minimum(rr, np.abs(p[:, 0]) - gap)
            m = sweep(p, rr, ring=28, cap0="round", cap1="flat")
            m.set_material(0)
            sk.weights_leg(m, b, side)
            pieces.append(m)
            axis = normalize(p[-1] - p[-2])
            if t in ("joggers",):
                cm = torus_ring(p[-1] - axis * 0.03 * H, axis, rr[-1], 0.024 * H, ring=32, tube=10, height_scale=1.7)
                cm.set_material(1)
                sk.weights_leg(cm, b, side)
                pieces.append(orient_outward(cm))
            if t == "shorts":
                cm = torus_ring(p[-1] - axis * 0.012 * H, axis, rr[-1], 0.016 * H, ring=32, tube=10, height_scale=1.3)
                cm.set_material(0)
                sk.weights_leg(cm, b, side)
                pieces.append(orient_outward(cm))
            if t == "jeans":
                # outer side seam + rolled cuff
                zs = p[:, 2]
                sx = 1 if side == "L" else -1
                seam = np.stack([p[:, 0] + sx * rr * 0.99, p[:, 1] + 0.0, zs], -1)[2:-1]
                sm = sweep(seam, 0.0045 * H, ring=6, cap_rings=2)
                sm.set_material(3)
                sk.weights_leg(sm, b, side)
                pieces.append(sm)
                cm = torus_ring(p[-1] - axis * 0.035 * H, axis, rr[-1], 0.02 * H, ring=32, tube=10, height_scale=1.8)
                cm.set_material(1)
                sk.weights_leg(cm, b, side)
                pieces.append(orient_outward(cm))
        info["leg_cover"] = cover
        if t == "shorts":
            info["bare_leg_from"] = cover - 0.08
    elif t == "skirt":
        length = spec.get("length", 0.42)
        zt = waist
        zh = d["hip_z"] - length * d["leg_len"]
        n = 24
        path = np.linspace([0, 0, zt], [0, 0, zh], n)
        tt = np.linspace(0, 1, n)
        r_top = a * 0.98
        flare = spec.get("flare", 0.22)
        rr = r_top * (1 + flare * smoothstep(0.25, 1.0, tt) + 0.04)
        # never reach the hanging hands: hem radius stays inside the wrist line
        hand_x = abs(b.j["wrist.L"][0]) - 0.36 * d["hand_s"] - 0.03 * H
        rr = np.minimum(rr, hand_x / 1.0)
        if shell is not None:
            # stay inside the top until its hem, then flare out
            for i, zz in enumerate(path[:, 2]):
                if zz > shell.hem - 0.01 * H:
                    # sample above the hem: the superellipsoid closes toward its pole there
                    zq = min(max(zz, shell.hem + 0.12 * (shell.top - shell.hem)), shell.top - 1e-3)
                    rr[i] = min(rr[i], shell.half_width(zq) * 0.88)
            below = path[:, 2] <= shell.hem - 0.01 * H
            if below.any():
                i0 = int(np.argmax(below))
                r0 = rr[i0 - 1] if i0 > 0 else rr[0]
                tb = np.linspace(0, 1, below.sum())
                rr[below] = np.minimum(np.maximum(rr[below], r0 * (1 + flare * smoothstep(0.0, 1.0, tb) + 0.06)),
                                       max(hand_x, r0 * 1.04))
        pleats = spec.get("pleats", 16)

        def prof(th):
            return 1 + 0.035 * np.abs(np.sin(th * pleats / 2))
        ring_n = pleats * 6
        m = sweep(path, rr, ring=ring_n, flat=bb / a * 1.05, cap0="flat", cap1=None, profile=prof,
                  up_hint=(0, 1, 0))
        m.set_material(0)

        def skirt_w(md_):
            z = md_.verts[:, 2]
            # the front panel rides on the thighs (sitting / running), the back hangs from the hips
            front = 1 / (1 + np.exp((md_.verts[:, 1] - 0.04 * H) / (0.04 * H)))   # sides ride too
            hang = 0.45 * smoothstep(zt - 0.2 * (zt - zh), zh, z)
            lap = 0.97 * smoothstep(d["hip_z"] + 0.05 * H, d["hip_z"] - 0.12 * H, z)
            legw = front * np.maximum(lap, hang) + (1 - front) * np.maximum(0.75 * lap, hang)
            md_.groups["hips"] = 1 - legw
            sxx = 1 / (1 + np.exp(-md_.verts[:, 0] / (0.03 * H)))
            md_.groups["thigh.L"] = legw * sxx
            md_.groups["thigh.R"] = legw * (1 - sxx)
        skirt_w(m)
        # pleat ink lines sampled from the actual skirt rings (exactly on the surface)
        lines = []
        for k in range(0, pleats):
            col = k * 6 + 3
            hem_lim = (shell.hem - 0.03 * H) if shell is not None else zt
            rows = [r_ for r_ in range(int(n * 0.35), n - 1) if path[r_][2] < hem_lim]
            if len(rows) < 3:
                continue
            pts = []
            for r_ in rows:
                v = m.verts[r_ * ring_n + col]
                out = normalize(np.array([v[0], v[1], 0.0]))
                pts.append(v + out * 0.003 * H)
            lm = sweep(np.array(pts), 0.0035 * H, ring=6, cap_rings=2)
            lm.set_material(3)
            skirt_w(lm)
            lines.append(lm)
        parts.append(_part("skirt", join(m, *lines), mats, thicken=0.012 * H))
        info["leg_cover"] = 0.0
        info["bare_leg_from"] = 0.0
        info["skirt"] = True
    if pieces:
        parts.append(_part(f"bottom_{t}", join(*pieces), mats))
    return parts, info
