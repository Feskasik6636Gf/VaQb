"""Skin parts: head, neck, bare limbs, hands (5 shapes) and shoes."""
from __future__ import annotations

import math

import numpy as np

from . import skeleton as sk
from . import style
from .geom import (MeshData, ellipsoid, join, normalize, rot_y, rot_x, rot_z, smoothstep,
                   superellipsoid, sweep)


# ---------------------------------------------------------------------------
# Head + neck
# ---------------------------------------------------------------------------

def head(b: sk.Body):
    d = b.d
    R = d["head_r"]
    m = ellipsoid(R, R * 0.97, d["head_h"] / 2, nu=64, nv=44, egg=b.p["head_egg"],
                  center=(0, 0, d["head_cz"]))
    # front projection UV for the face decal; back half pushed out of [0,1] (CLIP => transparent)
    v = m.verts
    u = 0.5 + 0.5 * v[:, 0] / R
    w = 0.5 + 0.5 * (v[:, 2] - d["head_cz"]) / R
    back = v[:, 1] > 0.02 * R
    u = np.where(back, -2.0, u)
    w = np.where(back, -2.0, w)
    m.uv = [[(u[i], w[i]) for i in f] for f in m.faces]
    sk.weights_rigid(m, "head")
    return m


def neck(b: sk.Body):
    d = b.d
    z0 = d["torso_top"] - 0.10 * b.H
    z1 = d["head_cz"] - 0.15 * b.H
    path = np.linspace([0, 0.004 * b.H, z0], [0, 0.004 * b.H, z1], 12)
    m = sweep(path, d["neck_r"], ring=20, cap0="round", cap1="round", cap_rings=4)
    z = m.verts[:, 2]
    wh = smoothstep(d["head_bot"] - 0.01 * b.H, d["head_bot"] + 0.06 * b.H, z)
    wc = 1 - smoothstep(d["torso_top"] - 0.04 * b.H, d["torso_top"] + 0.01 * b.H, z)
    m.groups["head"] = wh
    m.groups["chest"] = wc * (1 - wh)
    m.groups["neck"] = np.clip(1 - wh - wc, 0, 1)
    return m


# ---------------------------------------------------------------------------
# Limbs (shared by skin and garments — same path => sleeves stay concentric)
# ---------------------------------------------------------------------------

def arm_path(b: sk.Body, side, t0=0.0, t1=1.0, n=28):
    j = b.j
    a, c = j[f"shoulder.{side}"], j[f"wrist.{side}"]
    ts = np.linspace(t0, t1, n)
    return a[None] + (c - a)[None] * ts[:, None]


def leg_path(b: sk.Body, side, t0=0.0, t1=1.0, n=28, z_end=None):
    j = b.j
    a, c = j[f"hip.{side}"], j[f"ankle.{side}"].copy()
    if z_end is not None:
        c = c.copy(); c[2] = z_end
    ts = np.linspace(t0, t1, n)
    return a[None] + (c - a)[None] * ts[:, None]


def bare_arm(b: sk.Body, side, t0=0.0):
    p = arm_path(b, side, t0, 1.0)
    m = sweep(p, b.d["arm_r"], ring=24, cap0="round", cap1="round")
    return sk.weights_arm(m, b, side)


def bare_leg(b: sk.Body, side, t0=0.0):
    # end above the ankle so the rounded cap stays inside the shoe (never under the floor)
    p = leg_path(b, side, t0, 1.0, z_end=b.d["ankle_z"] + 0.03 * b.H)
    m = sweep(p, b.d["leg_r"], ring=24, cap0="round", cap1="round")
    return sk.weights_leg(m, b, side)


def bare_torso(b: sk.Body):
    a, bb, c, ctr = b.torso_dims()
    m = superellipsoid(a, bb, c, b.TORSO_EV, b.TORSO_EH, nu=56, nv=36, taper=b.torso_taper(), center=ctr)
    return sk.weights_torso(m, b)


# ---------------------------------------------------------------------------
# Hands — built for the LEFT hand in a wrist-local frame:
#   origin at wrist, length axis -Z, back of hand +X (outward), thumb toward -Y.
# ---------------------------------------------------------------------------

def _hug(pts, palm):
    """Project crease points onto the palm ellipsoid (a, b, c, cz, egg) so long creases never float."""
    a, b_, c, cz, egg = palm
    q = np.array(pts, float)
    for _ in range(4):
        zn = (q[:, 2] - cz) / c
        k = 1 - egg * np.clip(-zn, 0, 1) ** 2
        r = np.sqrt((q[:, 0] / (a * k)) ** 2 + (q[:, 1] / (b_ * k)) ** 2 + zn ** 2)
        q[:, 0] /= r / 0.995; q[:, 1] /= r / 0.995
        q[:, 2] = cz + (q[:, 2] - cz) / r * 0.995
    return q


def _crease_lines(s, centers, ink_idx, palm=None):
    out = []
    for (x, y, z), ln in centers:
        p = np.array([[x, y - ln / 2, z], [x, y + ln / 2, z]])
        path = np.linspace(p[0], p[1], 6)
        if palm is not None:
            path = _hug(path, palm)
        m = sweep(path, 0.012 * s * 1.0, ring=8, cap0="round", cap1="round", cap_rings=2)
        m.set_material(ink_idx)
        out.append(m)
    return out


def hand_shape(shape, s, skin_idx=0, ink_idx=1):
    parts = []
    if shape in ("relaxed", "grip"):
        palm = ellipsoid(0.34 * s, 0.44 * s, 0.50 * s, nu=32, nv=24, egg=-0.15, center=(0, 0, -0.48 * s))
        thumb = sweep(np.array([[-0.05 * s, -0.25 * s, -0.25 * s], [-0.08 * s, -0.40 * s, -0.45 * s]]),
                      0.12 * s, ring=16, cap_rings=4)
        parts += [palm, thumb]
        # flat look: creases follow the palm surface (bigger cartoon hands); other looks keep the old geometry
        hug = (0.34 * s, 0.44 * s, 0.50 * s, -0.48 * s, -0.15) if style.look("flat") else None
        parts += _crease_lines(s, [((-0.18 * s, -0.05 * s, -0.86 * s), 0.16 * s),
                                   ((-0.22 * s, 0.10 * s, -0.80 * s), 0.13 * s)], ink_idx, palm=hug)
    elif shape in ("fist", "point", "thumbs_up", "peace"):
        fist = ellipsoid(0.40 * s, 0.44 * s, 0.44 * s, nu=32, nv=24, center=(0, 0, -0.44 * s))
        parts.append(fist)
        if shape == "thumbs_up":
            thumb = sweep(np.array([[0.0, -0.32 * s, -0.30 * s], [0.0, -0.42 * s, 0.02 * s]]), 0.12 * s,
                          ring=16, cap_rings=4)
        else:
            thumb = sweep(np.array([[-0.18 * s, -0.30 * s, -0.30 * s], [-0.30 * s, -0.22 * s, -0.55 * s]]),
                          0.11 * s, ring=16, cap_rings=4)
        parts.append(thumb)
        if shape == "point":
            parts.append(sweep(np.array([[-0.10 * s, -0.20 * s, -0.62 * s], [-0.12 * s, -0.42 * s, -1.05 * s]]),
                               0.10 * s, ring=16, cap_rings=4))
        if shape == "peace":
            for dy in (-0.16, 0.06):
                parts.append(sweep(np.array([[-0.10 * s, dy * s, -0.70 * s], [-0.10 * s, (dy - 0.08) * s, -1.15 * s]]),
                                   0.095 * s, ring=16, cap_rings=4))
        if shape == "fist":
            parts += _crease_lines(s, [((-0.36 * s, -0.08 * s, -0.62 * s), 0.12 * s),
                                       ((-0.36 * s, 0.10 * s, -0.60 * s), 0.12 * s)], ink_idx)
    elif shape == "open":
        palm = ellipsoid(0.22 * s, 0.46 * s, 0.58 * s, nu=32, nv=24, center=(0, 0, -0.50 * s))
        thumb = sweep(np.array([[-0.02 * s, -0.30 * s, -0.30 * s], [-0.04 * s, -0.62 * s, -0.50 * s]]),
                      0.11 * s, ring=16, cap_rings=4)
        parts += [palm, thumb]
    else:
        raise ValueError(shape)
    for m in parts:
        if not m.mat or all(x == 0 for x in m.mat):
            m.set_material(skin_idx) if m.mat == [] or set(m.mat) == {0} else None
    return join(*parts)


def hand(b: sk.Body, side, shape="relaxed", skin_idx=0, ink_idx=1):
    s = b.d["hand_s"]
    m = hand_shape(shape, s, skin_idx, ink_idx)
    # orient: -Z along the arm, tilt outward like the arm
    m.transform(rot_y(-b.d["arm_dir_angle"]))
    m.transform(t=b.j["wrist.L"] + np.array([0, 0, 0.02 * b.H]))
    if side == "R":
        m = m.mirror_x()
    sk.weights_rigid(m, f"hand.{side}")
    return m


# ---------------------------------------------------------------------------
# Shoes
# ---------------------------------------------------------------------------

def shoe(b: sk.Body, side, kind="sneaker", mat_upper=0, mat_sole=1, mat_ink=2):
    H = b.H
    d = b.d
    L, W, Ht = d["shoe_l"], d["shoe_w"], d["shoe_h"]
    heel_y = 0.11 * H
    toe_y = heel_y - L
    cy = (heel_y + toe_y) / 2
    sole_h = 0.035 * H if kind != "boot" else 0.045 * H
    sole = superellipsoid(W / 2 * 1.04, L / 2 * 1.01, sole_h / 2, e_v=0.35, e_h=0.55, nu=40, nv=10,
                          center=(0, cy, sole_h / 2))
    sole.set_material(mat_sole)
    top_h = Ht * (1.0 if kind != "boot" else 2.1)
    up = superellipsoid(W / 2, L / 2 * 0.97, top_h / 2, e_v=0.55, e_h=0.6, nu=44, nv=18,
                        center=(0, cy, sole_h * 0.6 + top_h / 2))
    v = up.verts
    yn = np.clip((v[:, 1] - toe_y) / L, 0, 1)            # 0 toe .. 1 heel
    k = 0.48 + 0.52 * smoothstep(0.05, 0.62, yn)           # toe box lower than the ankle
    z0 = sole_h * 0.6
    v[:, 2] = z0 + (v[:, 2] - z0) * k
    # toe slightly narrower/rounder
    v[:, 0] *= 1 - 0.12 * (1 - smoothstep(0.0, 0.35, yn))
    up.set_material(mat_upper)
    parts = [sole, up]
    # laces: short ink bars across the instep
    if kind in ("sneaker", "boot"):
        fr = (0.36, 0.46, 0.56) if kind == "sneaker" else (0.48, 0.60, 0.72)
        r_l = 0.010 * H
        for f in fr:
            y = toe_y + L * f
            near = (np.abs(v[:, 1] - y) < 0.03 * H) & (np.abs(v[:, 0]) < W * 0.2)
            zt = float(v[near, 2].max()) if near.any() else z0 + top_h * 0.6
            xs = np.linspace(-W * 0.16, W * 0.16, 7)
            pts = []
            for x in xs:
                nn = (np.abs(v[:, 1] - y) < 0.03 * H) & (np.abs(v[:, 0] - x) < 0.03 * H)
                pts.append([x, y, (float(v[nn, 2].max()) if nn.any() else zt) - r_l * 0.4])
            lm = sweep(np.array(pts), r_l, ring=8, cap_rings=3)
            lm.set_material(mat_ink)
            parts.append(lm)
    m = join(*parts)
    m.transform(t=np.array([b.j["ankle.L"][0], 0, 0]))
    if side == "R":
        m = m.mirror_x()
    sk.weights_rigid(m, f"foot.{side}")
    return m
