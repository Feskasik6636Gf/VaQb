"""Headwear, face/neck/wrist accessories, bags and hand props.

Every accessory is anchored to a surface query (head ellipsoid, garment shell,
limb path) and weighted to the bone it rides on.
"""
from __future__ import annotations

import math

import numpy as np

from . import body as bd
from . import skeleton as sk
from . import style
from .geom import (MeshData, catmull_rom, ellipsoid, join, loop_band, normalize, orient_outward,
                   rot_x, rounded_slab, smoothstep, superellipsoid, surface_patch, sweep, torus_ring)
from .hair import D2R, HeadFrame, _hl, cap


# ---------------------------------------------------------------------------
# Headwear: provides clamp() so hair stays under it
# ---------------------------------------------------------------------------

class Hat:
    def __init__(self, line_fn, s):
        self.line = line_fn
        self.s = s

    def clamp(self, pts, hf: HeadFrame):
        q = np.atleast_2d(pts).copy()
        rel = q - hf.c
        el = np.degrees(np.arcsin(np.clip(rel[:, 2] / np.maximum(np.linalg.norm(rel / [hf.R, hf.Ry, hf.Rz], axis=1) * hf.Rz, 1e-9), -1, 1)))
        az = np.degrees(np.arctan2(rel[:, 0], -rel[:, 1]))
        sc = hf.scale_of(q)
        lim = self.s - 0.05
        for i in range(len(q)):
            if el[i] > self.line(az[i]) - 4 and sc[i] > lim:
                q[i] = hf.c + rel[i] * (lim / sc[i])
        return q


# outer scale of hair that hugs the skull (no volume to squash under a hat); None = full hair
SKULL_HUGGING = {"bald": 1.0, "buzz": 1.028, "balding": 1.0}


def _hat_scale(default, hair_style, wall=0.05):
    """Hats sit ON the head: over thin hair the shell shrinks so its inner wall touches it."""
    hug = SKULL_HUGGING.get(hair_style or "bald")
    if hug is None:
        return default
    return min(default, hug + wall + 0.004)


def beanie(b: sk.Body, spec, hair_vol=1.0, hair_style=None):
    hf = HeadFrame(b)
    s = _hat_scale(1.13 + 0.03 * (hair_vol - 1), hair_style)
    line = _hl(spec.get("front", 24), 6, -4)
    slouch = spec.get("slouch", 0.08)

    def s_fn(az, el):
        return s + slouch * max(0.0, math.sin(el * D2R)) ** 3 * (0.6 + 0.4 * math.cos((az - 180) * D2R) * 0.5)
    dome = cap(hf, line, s_out=s, s_in=s - 0.05, n_az=80, n_el=20, s_fn=s_fn, edge_taper=False)
    # uv for ribs: u around
    rel = dome.verts - hf.c
    u = (np.arctan2(rel[:, 0], -rel[:, 1]) / (2 * math.pi)) + 0.5
    dome.uv = [[(u[i], 0.5) for i in f] for f in dome.faces]
    dome.set_material(0)
    # fold-up cuff band along the rim
    azs = np.linspace(-180, 180, 80, endpoint=False)
    cuff_h = spec.get("cuff", 0.10) * b.H
    loop, nrm, up = [], [], []
    for az in azs:
        el = line(az) + 7
        p = hf.point(az, el, s + 0.005)
        n = hf.normal(p)[0]
        loop.append(p)
        nrm.append(n)
        t = np.cross(n, hf.dir(az + 90, 0))
        up.append(normalize(hf.point(az, el + 5, s) - hf.point(az, el - 5, s))[0] if False else
                  normalize(hf.point(az, el + 4, s) - p))
    band = loop_band(loop, nrm, up, cuff_h, 0.03 * b.H, sec=12)
    band.uv = [[(i / len(band.faces), 0.5) for _ in f] for i, f in enumerate(band.faces)]
    band.set_material(0)
    m = join(dome, band)
    sk.weights_rigid(m, "head")
    return m, Hat(line, s), {"ribs": True}


def ball_cap(b: sk.Body, spec, hair_vol=1.0, hair_style=None):
    hf = HeadFrame(b)
    s = _hat_scale(1.10, hair_style)
    line = _hl(26, 8, 2)
    dome = cap(hf, line, s_out=s, s_in=s - 0.05, n_az=72, n_el=16, edge_taper=False)
    dome.set_material(0)
    # brim: flat curved visor in front
    R = hf.R
    pts_in = [hf.point(az, line(az) + 3, s - 0.003) for az in np.linspace(-62, 62, 24)]   # rooted on the dome
    pts_in = np.array(pts_in)
    out = []
    for p, az in zip(pts_in, np.linspace(-62, 62, 24)):
        dirv = normalize(np.array([math.sin(az * D2R) * 0.9, -math.cos(az * D2R), 0]))
        out.append(p + dirv * 0.55 * R * math.cos(az * D2R * 0.9) + np.array([0, 0, -0.06 * R]))
    out = np.array(out)
    th = 0.025 * R
    V = np.vstack([pts_in, out, pts_in - [0, 0, th], out - [0, 0, th]])
    n = 24
    faces = []
    for i in range(n - 1):
        faces.append([i, i + 1, n + i + 1, n + i])
        faces.append([2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1])
        faces.append([n + i, n + i + 1, 3 * n + i + 1, 3 * n + i])
        faces.append([i + 1, i, 2 * n + i, 2 * n + i + 1])
    faces.append([0, n, 3 * n, 2 * n])
    faces.append([n - 1, 2 * n + n - 1, 3 * n + n - 1, 2 * n - 1])
    brim = orient_outward(MeshData(V, faces, [1] * len(faces), [None] * len(faces)).finalize())
    btn = ellipsoid(0.05 * R, 0.05 * R, 0.03 * R, nu=14, nv=8, center=hf.point(0, 90, s - 0.004))
    btn.set_material(1)
    m = join(dome, brim, btn)
    sk.weights_rigid(m, "head")
    return m, Hat(line, s), {}


# ---------------------------------------------------------------------------
# Face / head accessories
# ---------------------------------------------------------------------------

def glasses(b: sk.Body, identity: dict, spec: dict, hair_hf=None):
    hf = HeadFrame(b)
    R = hf.R
    es = identity.get("eye_size", 1.0)
    ex = 0.27 * identity.get("eye_spacing", 1.0)
    ez = -0.27 + identity.get("eye_height", 0.0)
    shape = spec.get("shape", "square")
    fw = spec.get("width", 0.15) * R
    fh = spec.get("height", 0.12) * R
    off = 0.045 * R
    parts = []
    for sx in (-1, 1):
        cx, cz = sx * ex * R, hf.c[2] + (ez + 0.01) * R
        az = math.degrees(math.asin(np.clip(cx / R, -1, 1)))
        center_dir = np.array([cx / R, -math.sqrt(max(0, 1 - (cx / R) ** 2 - ((cz - hf.c[2]) / hf.Rz) ** 2)), (cz - hf.c[2]) / hf.Rz])
        surf = hf.c + center_dir * [R, hf.Ry, hf.Rz]
        nrm = hf.normal(surf)[0]
        e1 = normalize(np.cross([0, 0, 1], nrm))   # horizontal tangent
        e2 = np.cross(nrm, e1)
        loop, ln = [], []
        for t in np.linspace(0, 2 * math.pi, 48, endpoint=False):
            c, s = math.cos(t), math.sin(t)
            if shape == "square":
                e = 0.35
                c2, s2 = np.sign(c) * abs(c) ** e, np.sign(s) * abs(s) ** e
            else:
                c2, s2 = c, s
            loop.append(surf + nrm * off + e1 * c2 * fw + e2 * s2 * fh)
            ln.append(normalize(e1 * c2 / fw + e2 * s2 / fh))
        fr = loop_band(loop, ln, nrm, 0.02 * R, 0.035 * R, sec=8)
        parts.append(fr)
        # temple arm: from outer edge back along the head side
        outer = surf + nrm * off + e1 * fw * sx * (1 if sx > 0 else -1) * sx
        outer = surf + nrm * off + e1 * fw * 1.0 * (1 if np.dot(e1, [sx, 0, 0]) > 0 else -1)
        a0 = math.degrees(math.atan2(outer[0], -(outer[1])))
        el0 = math.degrees(math.asin(np.clip((outer[2] - hf.c[2]) / hf.Rz, -1, 1)))
        pts = [outer] + [hf.point(a, el0 + 4 * k, 1.05) for k, a in enumerate(np.linspace(a0 + sx * 10, sx * 100, 8))]
        parts.append(sweep(catmull_rom(pts, 20), 0.014 * R, ring=8, cap_rings=2))
    # bridge
    lpts = [p for p in parts[0].verts]
    bl = hf.point(-8, -14 + identity.get("eye_height", 0) * 50, 1.07)
    br = hf.point(8, -14 + identity.get("eye_height", 0) * 50, 1.07)
    mid = hf.point(0, -11 + identity.get("eye_height", 0) * 50, 1.10)
    parts.append(sweep(catmull_rom([bl, mid, br], 10), 0.016 * R, ring=8, cap_rings=2))
    m = join(*parts)
    m.set_material(0)
    sk.weights_rigid(m, "head")
    return m


def headphones(b: sk.Body, spec, hair_md=None, around_neck=False):
    hf = HeadFrame(b)
    R = hf.R
    s_side, s_top = 1.0, 1.0
    if hair_md is not None and not around_neck:
        hv = hair_md.verts
        rel = (hv - hf.c) / [hf.R, hf.Ry, hf.Rz]
        nrm = np.linalg.norm(rel, axis=1)
        el = np.degrees(np.arcsin(np.clip(rel[:, 2] / np.maximum(nrm, 1e-9), -1, 1)))
        az = np.degrees(np.arctan2(rel[:, 0], -rel[:, 1]))
        sc = hf.scale_of(hv)
        ear = (np.abs(np.abs(az) - 90) < 28) & (el > -32) & (el < 12)
        top = (np.abs(rel[:, 1]) < 0.25) & (el > 25)
        if ear.any():
            s_side = max(1.0, float(np.percentile(sc[ear], 95)))
        if top.any():
            s_top = max(1.0, float(np.percentile(sc[top], 97)))
    parts = []
    if not around_neck:
        s_lo, s_hi = s_side + 0.05, s_top + 0.045

        def band_s(e):
            w = max(0.0, math.sin(max(0.0, min(e, 180 - e)) * D2R)) ** 1.5
            return s_lo + (s_hi - s_lo) * w
        es = np.linspace(-14, 194, 30)
        pts = [hf.point(90 if e <= 90 else -90, e if e <= 90 else 180 - e, band_s(e if e <= 90 else 180 - e))
               for e in es]
        parts.append(sweep(np.array(pts), 0.03 * R, flat=0.45, ring=12, up_hint=(0, 1, 0), cap_rings=3))
        for sx in (-1, 1):
            axis = np.array([sx, 0, 0.0])
            # flat inner face of the cup exactly on the hair / skin surface at the ear
            c = hf.point(sx * 90, -18, s_side + 0.01)
            # the skull bulges above the ear: clear the widest point the flat cup face covers
            span = [hf.point(sx * 90, e, s_side + 0.01) for e in np.linspace(-40, 4, 23)]
            c[0] = sx * max(abs(p_[0]) for p_ in span)
            c = c + axis * (0.10 * R)
            cup = sweep(np.array([c - axis * 0.10 * R, c + axis * 0.05 * R]), 0.22 * R, ring=24, flat=1.25,
                        up_hint=(0, 0, 1), cap_rings=4)
            parts.append(cup)
        m = join(*parts)
        m.set_material(0)
        sk.weights_rigid(m, "head")
    else:
        d = b.d
        z = d["torso_top"] + 0.005 * b.H
        rr = d["neck_r"] + 0.13 * b.H
        ring = torus_ring((0, 0.03 * b.H, z), (0, 0.25, 1), rr, 0.026 * b.H, ring=40, tube=10)
        parts.append(orient_outward(ring))
        for sx in (-1, 1):
            c = np.array([sx * (rr + 0.01 * b.H), -0.02 * b.H, z + 0.035 * b.H])
            axis = np.array([sx * 0.8, -0.2, 0.55])
            axis = axis / np.linalg.norm(axis)
            parts.append(sweep(np.array([c - axis * 0.035 * b.H, c + axis * 0.03 * b.H]), 0.085 * b.H, ring=20,
                               flat=1.0, up_hint=(0, 0, 1), cap_rings=3))
        m = join(*parts)
        m.set_material(0)
        m.groups["chest"] = np.ones(m.nv)
    return m


def hair_clip(b: sk.Body, hair_md, side=1, az=48, el=38):
    hf = HeadFrame(b)
    if hair_md is None:
        return None
    rel = hair_md.verts - hf.c
    dirs = normalize(rel)
    target = hf.dir(side * az, el)
    sel = (dirs @ target) > 0.985
    s = float(np.max(hf.scale_of(hair_md.verts[sel]))) if sel.any() else 1.1
    p0 = hf.point(side * (az - 14), el + 6, s + 0.01)
    p1 = hf.point(side * (az + 12), el - 6, s + 0.01)
    m = sweep(np.linspace(p0, p1, 8), 0.035 * hf.R, flat=0.5, ring=12, nrm=np.repeat(hf.normal(p0), 8, 0), cap_rings=3)
    m.set_material(0)
    sk.weights_rigid(m, "head")
    return m


# ---------------------------------------------------------------------------
# Body accessories
# ---------------------------------------------------------------------------

def watch(b: sk.Body, side, radius):
    H = b.H
    j = b.j
    a, c = j[f"shoulder.{side}"], j[f"wrist.{side}"]
    axis = normalize(c - a)
    center = a + (c - a) * 0.90
    strap = torus_ring(center, axis, radius + 0.008 * H, 0.014 * H, ring=32, tube=8, flat=0.6, height_scale=1.4)
    strap = orient_outward(strap)
    strap.set_material(0)
    sx = 1 if side == "L" else -1
    out = normalize(np.cross(axis, [0, 1, 0])) * sx
    face_c = center + np.array([sx, 0, 0]) * (radius + 0.02 * H)
    face = ellipsoid(0.012 * H, 0.04 * H, 0.04 * H, nu=16, nv=10, center=face_c)
    face.set_material(1)
    m = join(strap, face)
    sk.weights_arm(m, b, side)
    return m


def backpack(b: sk.Body, shell, spec):
    H = b.H
    d = b.d
    w, h, dep = 0.62 * shell.a * 2, 0.78 * (shell.top - shell.hem), 0.30 * H
    zc = shell.top - 0.10 * H - h / 2
    yb = float(shell.back_y(0, zc))
    bag = superellipsoid(w / 2, dep / 2, h / 2, e_v=0.35, e_h=0.4, nu=40, nv=20, center=(0, yb + dep / 2 - 0.01 * H, zc))
    bag.set_material(0)
    pocket = superellipsoid(w * 0.36, dep * 0.22, h * 0.24, e_v=0.35, e_h=0.45, nu=28, nv=12,
                            center=(0, yb + dep - 0.015 * H, zc - h * 0.18))
    pocket.set_material(1)
    parts = [bag, pocket]
    for sx in (-1, 1):
        x = sx * shell.a * 0.42
        ctrl = []
        for z in np.linspace(shell.hem + 0.42 * (shell.top - shell.hem), shell.top - 0.06 * H, 6):
            ctrl.append([x, float(shell.front_y(x, z)) - 0.016 * H, z])
        ctrl.append([x, -0.02 * H, shell.top + 0.03 * H])
        ctrl.append([x, 0.06 * H, shell.top + 0.03 * H])
        ctrl.append([x, yb + 0.02 * H, shell.top - 0.08 * H])
        path = catmull_rom(ctrl, 40)
        nrm = np.zeros_like(path)
        nrm[:, 1] = -1
        top = path[:, 2] > shell.top - 0.02 * H
        nrm[top] = [0, 0, 1]
        backside = path[:, 1] > 0.05 * H
        nrm[backside] = [0, 1, 0]
        st = sweep(path, 0.045 * H, flat=0.22, ring=10, nrm=nrm, cap_rings=2)
        st.set_material(1)
        parts.append(st)
    m = join(*parts)
    return sk.weights_torso(m, b)


def scarf(b: sk.Body, shell, spec):
    H = b.H
    d = b.d
    z = shell.top + 0.02 * H
    ring = torus_ring((0, 0.01 * H, z), (0, 0.1, 1), d["neck_r"] + 0.06 * H, 0.055 * H, ring=40, tube=14, flat=0.9)
    ring = orient_outward(ring)
    x = 0.07 * H
    zs = np.linspace(shell.top - 0.02 * H, shell.top - 0.55 * H, 10)
    ys = np.array([float(shell.front_y(x, zz)) for zz in zs]) - 0.03 * H
    tail = sweep(np.stack([np.full(10, x), ys, zs], -1), 0.075 * H, flat=0.25, ring=12,
                 nrm=np.tile([0, -1, 0], (10, 1)), cap0="round", cap1="round", cap_rings=2)
    m = join(ring, tail)
    m.set_material(0)
    m.groups["chest"] = np.ones(m.nv)
    return m


def necklace(b: sk.Body, shell, spec):
    H = b.H
    d = b.d
    pts = []
    for t in np.linspace(-1, 1, 25):
        ang = t * math.pi * 0.95
        r = d["neck_r"] + 0.05 * H
        x = r * math.sin(ang) * (1 + 0.4 * (1 - abs(t)))
        if abs(t) > 0.55:
            y = r * math.cos(ang) * 0.9 + 0.01 * H
            z = shell.top + 0.012 * H
        else:
            z = shell.top - 0.20 * H * (1 - abs(t) / 0.55) ** 1.2 - 0.0 * H
            y = float(shell.front_y(x, min(z, shell.top - 0.01 * H))) - 0.012 * H
        pts.append([x, -abs(y) if abs(t) <= 0.55 else y, z])
    path = catmull_rom(pts, 60)
    m = sweep(path, 0.009 * H, ring=8, cap_rings=2)
    m.set_material(0)
    pend_z = shell.top - 0.20 * H
    py = float(shell.front_y(0, pend_z)) - 0.02 * H
    pend = ellipsoid(0.035 * H, 0.012 * H, 0.04 * H, nu=14, nv=10, center=(0, py, pend_z - 0.03 * H))
    pend.set_material(0)
    m = join(m, pend)
    m.groups["chest"] = np.ones(m.nv)
    return m


# ---------------------------------------------------------------------------
# Hand props (built for the LEFT hand like body.hand, mirrored for R)
# ---------------------------------------------------------------------------

def prop(b: sk.Body, kind, side):
    H = b.H
    s = b.d["hand_s"]
    if kind == "phone":
        m = rounded_slab(0.30 * H, 0.52 * H, 0.035 * H, r=0.05 * H)
        m.transform(rot_x(math.radians(90)))
        m.transform(t=[-0.10 * s, -0.25 * s, -0.55 * s])
        m.set_material(0)
        scr = rounded_slab(0.26 * H, 0.46 * H, 0.004 * H, r=0.04 * H)
        scr.transform(rot_x(math.radians(90)))
        scr.transform(t=[-0.10 * s - 0.0, -0.25 * s, -0.55 * s])
        scr.verts[:, 0] -= 0.036 * H * 0 + 0.0
        scr.set_material(1)
        m = join(m)
    elif kind == "mic":
        head = ellipsoid(0.11 * H, 0.11 * H, 0.12 * H, nu=20, nv=14, center=(0, -0.05 * s, 0.05 * H))
        head.set_material(1)
        handle = sweep(np.array([[0, -0.05 * s, 0.0], [0, -0.05 * s, -0.40 * H]]), 0.045 * H, ring=14, cap_rings=3)
        handle.set_material(0)
        m = join(head, handle)
    elif kind == "book":
        m = superellipsoid(0.05 * H, 0.28 * H, 0.36 * H, e_v=0.2, e_h=0.2, nu=24, nv=10,
                           center=(-0.30 * s, 0.0, -0.55 * s))
        m.set_material(0)
    elif kind == "cup":
        m = sweep(np.array([[0, 0, -0.62 * s - 0.16 * H], [0, 0, -0.62 * s + 0.18 * H]]),
                  np.array([0.10 * H, 0.12 * H]), ring=20, cap_rings=3, cap1="flat", up_hint=(1, 0, 0))
        m.transform(t=[-0.32 * s, -0.05 * s, 0])
        m.set_material(0)
    elif kind == "ball":
        m = ellipsoid(0.24 * H, 0.24 * H, 0.24 * H, nu=24, nv=16, center=(-0.52 * s, 0, -0.55 * s))
        m.set_material(0)
    else:
        raise ValueError(kind)
    m = orient_outward(m) if kind not in ("phone",) else m
    m.transform(rot_x(0))
    from .geom import rot_y
    m.transform(rot_y(-b.d["arm_dir_angle"]))
    m.transform(t=b.j["wrist.L"] + np.array([0, 0, 0.02 * H]))
    if side == "R":
        m = m.mirror_x()
    sk.weights_rigid(m, f"hand.{side}")
    return m
