"""Hairstyles built from a skull cap + blade-like clumps with sharp tips.

All coordinates are expressed on the head ellipsoid via (azimuth, elevation, scale):
az = 0 front (-Y), +90 character-left (+X), el = +90 top. scale 1.0 = skin surface.
Clumps live at scale >= 1.03 (never inside the head); under a hat they are clamped
below the hat shell; below the head they are pushed out of the torso/shoulders.
"""
from __future__ import annotations

import math

import numpy as np

from . import skeleton as sk
from .geom import MeshData, join, normalize, orient_outward, smoothstep, sweep, cap_fan

D2R = math.pi / 180


class HeadFrame:
    def __init__(self, b: sk.Body):
        self.b = b
        d = b.d
        self.R = d["head_r"]
        self.Ry = d["head_r"] * 0.97
        self.Rz = d["head_h"] / 2
        self.c = np.array([0, 0, d["head_cz"]])
        self.egg = b.p["head_egg"]

    def dir(self, az, el):
        az, el = np.asarray(az) * D2R, np.asarray(el) * D2R
        return np.stack([np.sin(az) * np.cos(el), -np.cos(az) * np.cos(el), np.sin(el)], -1)

    def point(self, az, el, s=1.0):
        dv = self.dir(az, el)
        x, y, z = dv[..., 0] * self.R, dv[..., 1] * self.Ry, dv[..., 2] * self.Rz
        k = 1 - self.egg * np.clip(-dv[..., 2], 0, 1) ** 2
        p = np.stack([x * k, y * k, z], -1) * np.asarray(s)[..., None] if np.ndim(s) else np.stack([x * k, y * k, z], -1) * s
        return p + self.c

    def scale_of(self, p):
        """Radial scale of world point(s) relative to the head surface (1 = on skin)."""
        q = np.atleast_2d(p) - self.c
        zn = q[:, 2] / self.Rz
        r = np.sqrt((q[:, 0] / self.R) ** 2 + (q[:, 1] / self.Ry) ** 2 + zn ** 2)
        dz = np.clip(-q[:, 2] / np.maximum(r * self.Rz, 1e-9), 0, 1)
        k = 1 - self.egg * dz ** 2
        rr = np.sqrt((q[:, 0] / (self.R * k)) ** 2 + (q[:, 1] / (self.Ry * k)) ** 2 + zn ** 2)
        return rr

    def normal(self, p):
        q = np.atleast_2d(p) - self.c
        return normalize(q / np.array([self.R ** 2, self.Ry ** 2, self.Rz ** 2]))

    def push_out(self, p, min_s):
        q = np.atleast_2d(p).copy()
        s = self.scale_of(q)
        bad = s < min_s
        q[bad] = self.c + (q[bad] - self.c) * (min_s / s[bad])[:, None]
        return q


# ---------------------------------------------------------------------------
# Skull cap
# ---------------------------------------------------------------------------

def cap(hf: HeadFrame, low_fn, high_fn=None, s_out=1.06, s_in=0.95, n_az=72, n_el=18, s_fn=None, edge_taper=True):
    """Closed shell between elevation curves low_fn(az) .. high_fn(az) (None = up to the pole)."""
    azs = np.linspace(-180, 180, n_az, endpoint=False)
    rows = n_el
    outer, inner = [], []
    for k in range(rows):
        for az in azs:
            lo = low_fn(az)
            hi = high_fn(az) if high_fn else 86.0
            el = lo + (hi - lo) * k / (rows - 1)
            so = s_out if s_fn is None else s_fn(az, el)
            # taper the shell edge into the skin so the hairline reads as a soft rim
            edge = smoothstep(0, 0.18, k / (rows - 1))
            if high_fn:
                edge = edge * smoothstep(0, 0.18, 1 - k / (rows - 1))
            s_edge = 1.0 + (so - 1.0) * (0.45 + 0.55 * edge) if edge_taper else so
            outer.append(hf.point(az, el, s_edge))
            inner.append(hf.point(az, el, s_in))
    P = np.array(outer + inner)
    n = n_az
    off = rows * n
    faces = []
    for r in range(rows - 1):
        for c in range(n):
            a = r * n + c
            b = r * n + (c + 1) % n
            cc = (r + 1) * n + (c + 1) % n
            d = (r + 1) * n + c
            faces.append([a, b, cc, d])
            faces.append([d + off, cc + off, b + off, a + off])
    # bottom rim
    for c in range(n):
        a, b = c, (c + 1) % n
        faces.append([b, a, a + off, b + off])
    extra = []
    if high_fn:
        top = (rows - 1) * n
        for c in range(n):
            a, b = top + c, top + (c + 1) % n
            faces.append([a, b, b + off, a + off])
    else:
        po = len(P)
        pi_ = po + 1
        extra = [hf.point(0, 90, s_out if s_fn is None else s_fn(0, 90)), hf.point(0, 90, s_in)]
        top = (rows - 1) * n
        faces += cap_fan(list(range(top, top + n)), po, flip=True)
        faces += cap_fan(list(range(top + off, top + off + n)), pi_)
    if extra:
        P = np.vstack([P, extra])
    md = MeshData(P, faces, [0] * len(faces), [None] * len(faces)).finalize()
    return orient_outward(md)


# ---------------------------------------------------------------------------
# Clumps
# ---------------------------------------------------------------------------

def clump(hf: HeadFrame, az0, el0, az1, el1, width=0.30, s=1.07, lift=0.03, tip_out=0.04,
          drop=0.0, wave=0.0, waves=2.0, thick=0.38, n=26, ease=1.0, body=None, hat=None,
          sway=0.0, root_s=1.0, tip_width=0.02):
    """width in head-radius units. drop: extra length (in H) falling straight down after the arc."""
    R = hf.R
    t = np.linspace(0, 1, n)
    te = t ** ease
    az = az0 + (az1 - az0) * te
    el = el0 + (el1 - el0) * te
    sc = s + lift * np.sin(np.pi * t) + tip_out * t ** 3
    sc = np.where(t < 0.12, root_s + (sc - root_s) * smoothstep(0, 0.12, t), sc)
    pts = np.array([hf.point(a, e, k) for a, e, k in zip(az, el, sc)])
    if sway:
        side = normalize(np.cross(hf.normal(pts), np.gradient(pts, axis=0)))
        pts = pts + side * (np.sin(np.pi * t) * sway * R)[:, None]
    wd = width * R * (1 - t) ** 0.8 + tip_width * R
    if drop > 0:
        m = int(n * 1.2)
        last = pts[-1]
        out_dir = normalize(np.array([last[0] - hf.c[0], last[1] - hf.c[1], 0.0]))
        tt = np.linspace(0, 1, m + 1)[1:]
        extra = []
        for k in tt:
            p = last + np.array([0, 0, -drop * hf.b.H * k]) + out_dir * (0.02 * hf.b.H * k)
            if wave:
                side = np.cross(out_dir, [0, 0, 1])
                p = p + side * wave * hf.b.H * math.sin(k * waves * 2 * math.pi)
            extra.append(p)
        pts = np.vstack([pts, extra])
        w_head = width * R * 0.75
        wd = np.concatenate([width * R * (1 - 0.25 * t) , w_head * (1 - tt) ** 0.7 + tip_width * R])
    # constraints
    pts = hf.push_out(pts, 1.035 + thick * width * 0.18)
    if hat is not None:
        pts = hat.clamp(pts, hf)
    if body is not None:
        pts = body(pts)
    nrm = hf.normal(pts)
    below = pts[:, 2] < hf.c[2] - hf.Rz * 0.6
    if np.any(below):
        outw = normalize(np.stack([pts[:, 0], pts[:, 1], np.zeros(len(pts))], -1))
        bl = smoothstep(hf.c[2] - hf.Rz * 0.6, hf.c[2] - hf.Rz * 1.2, pts[:, 2])[:, None]
        nrm = normalize(nrm * (1 - bl) + outw * bl)
    m = sweep(pts, wd, ring=12, flat=thick, cap0="round", cap1=None, tip1=True, nrm=nrm, cap_rings=3)
    if body is not None:
        # the blade is wide: its edges can still dip into shoulders/torso -> drape every vertex
        low = m.verts[:, 2] < hf.c[2] - hf.Rz * 0.5
        if low.any():
            m.verts[low] = body(m.verts[low])
    return m


def body_pusher(b: sk.Body, shell=None, margin=0.03, back_clear=None):
    """Keeps long hair outside torso/shoulders/neck (rest pose)."""
    from .clothing import Shell
    sh = shell or Shell(b, grow=0.02 * b.H)
    sh_top = sh.top + 0.02 * b.H
    H = b.H
    d = b.d

    from .geom import vertex_normals
    gm = Shell(b, grow=0.0, hem_z=sh.hem, top_z=None, e_v=sh.e_v)
    gm.a, gm.b, gm.c, gm.ctr, gm.top = sh.a, sh.b, sh.c, sh.ctr, sh.top
    shm = gm.mesh(nu=72, nv=48)
    vn = vertex_normals(shm)
    keep = shm.verts[:, 2] > sh.top - 0.30 * H
    top_v = shm.verts[keep] + vn[keep] * margin * H
    top_n = vn[keep]

    def fn(pts):
        q = pts.copy()
        for i, p in enumerate(q):
            z = p[2]
            if z < sh.top + 0.10 * H and z > sh.hem:
                # inside torso shell? push horizontally outward along the loop normal
                loop, nrm = sh.loop(min(z, sh.top - 1e-3), n=48, grow=margin * H)
                ang = math.atan2(p[1], p[0])
                k = int(((ang + math.pi) / (2 * math.pi)) * 48 + 24) % 48
                # radial test in superellipse space
                r_l = np.linalg.norm(loop[k][:2])
                r_p = np.linalg.norm(p[:2])
                if r_p < r_l:
                    q[i, :2] = p[:2] / max(r_p, 1e-6) * r_l
            if back_clear is not None and z < b.d["head_bot"] and z > sh.hem - 0.1 * H:
                yb = float(sh.back_y(np.clip(p[0], -sh.a * 0.9, sh.a * 0.9), min(z, sh.top - 1e-3)))
                if q[i, 1] > 0 and abs(q[i, 0]) < sh.a * 0.8:
                    q[i, 1] = max(q[i, 1], yb + back_clear)
            # shoulders + upper arms (capsules): hair drapes over / in front of the sleeve
            for s in ("L", "R"):
                a0, a1 = b.j[f"shoulder.{s}"], b.j[f"elbow.{s}"]
                ab = a1 - a0
                t = np.clip(np.dot(q[i] - a0, ab) / np.dot(ab, ab), 0, 1)
                c = a0 + ab * t
                rad = d["arm_r"] * 1.35 + margin * H
                v = q[i] - c
                dist = np.linalg.norm(v)
                if dist < rad:
                    if dist < 1e-6:
                        v, dist = np.array([0, -1.0, 0]), 1.0
                    q[i] = c + v / dist * rad
        # shoulder-top zone: true 3D push out of the grown garment shell (radial test above
        # only works on vertical walls; across the shoulder line the surface faces upward)
        zone = (q[:, 2] > sh.top - 0.22 * H) & (q[:, 2] < sh.top + 0.12 * H)
        if zone.any():
            idx = np.nonzero(zone)[0]
            for _ in range(2):
                p = q[idx]
                d2 = ((p[:, None, :] - top_v[None]) ** 2).sum(-1)
                k = np.argmin(d2, 1)
                off = ((p - top_v[k]) * top_n[k]).sum(-1)
                bad = off < 0
                q[idx[bad]] = p[bad] - top_n[k[bad]] * off[bad, None]
        return q
    return fn


# ---------------------------------------------------------------------------
# Hairstyle library
# ---------------------------------------------------------------------------

def _hl(front, side, back, k=1.4):
    def f(az):
        w = (1 + math.cos(az * D2R)) / 2
        return back + (side - back) * min(1, 2 * w) ** k if w < 0.5 else side + (front - side) * ((w - 0.5) * 2) ** k
    return f


def build_hair(b: sk.Body, spec: dict, hat=None, shell=None, back_clear=None):
    """Returns MeshData (single material 0) and info {max_s: callable}."""
    hf = HeadFrame(b)
    style_ = spec.get("style", "messy")
    rng = np.random.default_rng(spec.get("seed", 1))
    vol = spec.get("volume", 1.0)
    parts = []
    J = lambda a: rng.uniform(-a, a)
    pusher = body_pusher(b, shell=shell, margin=0.055, back_clear=back_clear)

    def add(*a, **k):
        k.setdefault("hat", hat)
        parts.append(clump(hf, *a, **k))

    s_cap = 1.0 + 0.06 * vol
    if style_ == "bald":
        return None, hf

    if style_ in ("messy", "side_part", "swept", "spiky", "quiff", "curtains"):
        nape = spec.get("nape", -56)
        parts.append(cap(hf, _hl(30, -12, nape, k=1.1), s_out=s_cap))
        # back + sides
        for az in np.arange(95, 270, 22):
            el_end = max(-34 - 26 * max(0.0, -math.cos(az * D2R)) ** 1.5, nape - 4)
            add(az + J(6), 40 + J(6), az + J(10), el_end + J(5), width=0.40, s=s_cap + 0.012, tip_out=0.05, lift=0.025)
        for sgn in (-1, 1):
            for k, az in enumerate((62, 80)):
                add(sgn * (az - 15), 40, sgn * (az + 4 + J(4)), -28 - k * 6 + J(4), width=0.30, s=s_cap + 0.012,
                    tip_out=0.07, lift=0.02, sway=0.02 * sgn)
        if style_ == "messy":
            for i, az in enumerate(np.linspace(-52, 52, 7)):
                d_az = 14 * math.copysign(1, az) if abs(az) > 8 else J(10)
                add(az * 0.6 + J(4), 62, az + d_az + J(5), 8 + J(6) + abs(az) * -0.12, width=0.30 + J(0.04),
                    s=s_cap + 0.02, tip_out=0.10 + J(0.03), lift=0.03, sway=J(0.04))
            for az in np.linspace(-130, 130, 9):     # top volume
                add(az, 82, az * 1.05 + J(8), 48 + J(6), width=0.34, s=s_cap + 0.03, tip_out=0.08, lift=0.04)
        elif style_ == "side_part":
            for i, az in enumerate(np.linspace(-30, 55, 7)):
                add(-30 + i * 2, 66, az + 18, 12 + i * 2 + J(3), width=0.32, s=s_cap + 0.02, tip_out=0.06, lift=0.04,
                    ease=0.8)
            for az in np.linspace(-120, 140, 8):
                add(az, 84, az * 1.05, 50, width=0.34, s=s_cap + 0.03, tip_out=0.05, lift=0.03)
        elif style_ in ("swept", "quiff"):
            up = 0.30 if style_ == "quiff" else 0.10
            for i, az in enumerate(np.linspace(-40, 40, 6)):
                add(az, 26, az * 0.5 + 30, 70, width=0.36, s=s_cap + 0.03, lift=up * vol, tip_out=0.22 * vol,
                    ease=1.0, root_s=1.04)
            for az in np.linspace(-130, 130, 8):
                add(az, 70, az + 10, 40, width=0.32, s=s_cap + 0.02, tip_out=0.06, lift=0.03)
        elif style_ == "spiky":
            for az in np.linspace(-180, 150, 12):
                for el0 in (70,):
                    add(az + J(8), el0, az + J(8), el0 - 4, width=0.28, s=s_cap, lift=0.0, tip_out=0.42 * vol,
                        n=14)
            for az in np.linspace(-45, 45, 5):
                add(az, 60, az + J(10), 18 + J(5), width=0.26, s=s_cap + 0.02, tip_out=0.14, lift=0.02)
        elif style_ == "curtains":
            for sgn in (-1, 1):
                for i in range(3):
                    add(sgn * 4, 70, sgn * (38 + i * 12), 4 + i * 6, width=0.30, s=s_cap + 0.02, tip_out=0.06,
                        lift=0.04, ease=0.7)

    elif style_ in ("long", "long_wavy", "bob", "ponytail", "bun", "pigtails"):
        long_ = style_ in ("long", "long_wavy")
        parts.append(cap(hf, _hl(34, -18, spec.get("nape", -58) if not long_ else -40, k=1.1), s_out=s_cap))
        part_az = spec.get("part", 12)
        wave = 0.012 if style_ == "long_wavy" else 0.0
        if long_:
            drop = spec.get("length", 0.9)
            for az in np.arange(76, 285, 23):
                add(part_az * 0.5 + (az - 180) * 0.15, 84, az + J(5), -30 + J(5), width=0.60, s=s_cap + 0.015,
                    lift=0.03, drop=drop * (0.85 + J(0.1)), wave=wave, waves=1.6, tip_out=0.0, body=pusher,
                    thick=0.26, tip_width=0.05)
            for sgn in (-1, 1):   # front side curtains framing the face
                for k in range(2):
                    add(part_az, 80, sgn * (66 + 14 * k), -26, width=0.42, s=s_cap + 0.02, lift=0.03,
                        drop=drop * (0.72 - 0.1 * k), wave=wave, waves=1.5, body=pusher, thick=0.26, ease=0.8,
                        sway=0.02 * sgn, tip_width=0.05)
            for i, az in enumerate(np.linspace(-40, 40, 5)):   # soft bangs, swept from the part
                add(part_az, 72, az + (18 if az > part_az else -10), 14 + abs(az) * 0.1, width=0.30,
                    s=s_cap + 0.02, tip_out=0.05, lift=0.03)
        elif style_ == "bob":
            for az in np.arange(60, 301, 15):
                el_end = max(-52 - 16 * max(0.0, -math.cos(az * D2R)) ** 1.5, spec.get("nape", -90) - 4)
                add(az * 0.3 if az < 180 else (az - 360) * 0.3, 84, az, el_end + J(3), width=0.40, s=s_cap + 0.02,
                    lift=0.05, tip_out=-0.02, thick=0.34)
            for az in np.linspace(-48, 48, 7):
                add(az * 0.4, 70, az, 10, width=0.30, s=s_cap + 0.02, tip_out=0.03, lift=0.03)
        else:
            # tied styles: tight cap + front strands
            for i, az in enumerate(np.linspace(-42, 42, 5)):
                add(az * 0.5, 66, az * 1.1, 18 + J(3), width=0.28, s=s_cap + 0.015, tip_out=0.04, lift=0.02)
            for sgn in (-1, 1):
                add(sgn * 40, 50, sgn * 66, -22, width=0.22, s=s_cap + 0.012, tip_out=0.03, lift=0.01)
            if style_ == "ponytail":
                root = hf.point(180, 18, s_cap + 0.02)
                tail_pts = [root, root + [0, 0.08 * b.H, 0.02 * b.H], root + [0, 0.17 * b.H, -0.14 * b.H],
                            root + [0, 0.14 * b.H, -0.42 * b.H], root + [0, 0.10 * b.H, -0.62 * b.H]]
                from .geom import catmull_rom, torus_ring
                path = catmull_rom(tail_pts, n=30)
                path = pusher(path)
                tw = np.linspace(1, 0, 30)
                r = 0.10 * b.H * np.sin(np.clip(tw, 0, 1) * math.pi * 0.85 + 0.25) + 0.006 * b.H
                parts.append(sweep(path, r, ring=16, flat=0.7, cap0="round", cap1=None, tip1=True, up_hint=(1, 0, 0)))
                tie = torus_ring(path[3], normalize(path[4] - path[2]), r[3] * 1.02, 0.018 * b.H, ring=24, tube=8)
                tie.attrs["tie"] = np.ones(tie.nv)
                parts.append(orient_outward(tie))
            elif style_ == "bun":
                from .geom import ellipsoid
                c = hf.point(180, 58, s_cap + 0.12)
                parts.append(ellipsoid(0.16 * b.H, 0.15 * b.H, 0.14 * b.H, nu=28, nv=20, center=c))
            elif style_ == "pigtails":
                from .geom import catmull_rom
                for sgn in (-1, 1):
                    root = hf.point(sgn * 112, 8, s_cap + 0.02)
                    pts = [root, root + [sgn * 0.07 * b.H, 0.03 * b.H, -0.06 * b.H],
                           root + [sgn * 0.11 * b.H, 0.04 * b.H, -0.30 * b.H], root + [sgn * 0.10 * b.H, 0.03 * b.H, -0.55 * b.H]]
                    path = pusher(catmull_rom(pts, n=24))
                    tw = np.linspace(1, 0, 24)
                    r = 0.085 * b.H * np.sin(np.clip(tw, 0, 1) * math.pi * 0.85 + 0.25) + 0.006 * b.H
                    parts.append(sweep(path, r, ring=14, flat=0.75, cap0="round", cap1=None, tip1=True, up_hint=(0, 1, 0)))

    elif style_ == "feather":
        # big flat swept "feathers" in layers (drawn-cartoon hair): fringe swept to one side,
        # temple pieces flaring out, wide back blades, crown layer for volume
        nape = spec.get("nape", -54)
        sw = 1 if spec.get("sweep", "left") == "left" else -1
        parts.append(cap(hf, _hl(32, -10, nape, k=1.1), s_out=s_cap))
        # feathers are thick ribbons: under a hat they grow from just below its rim (no crown layer),
        # otherwise their outer face would pierce the hat shell
        top = (lambda az, el: min(el, hat.line(az) - 6)) if hat is not None else (lambda az, el: el)
        n_before = len(parts)
        for az in np.arange(100, 265, 26):
            el_end = max(-30 - 24 * max(0.0, -math.cos(az * D2R)) ** 1.5, nape - 4)
            add(az + J(6), top(az, 45 + J(5)), az + J(8), el_end + J(4), width=0.50, s=s_cap + 0.015, tip_out=0.08,
                lift=0.03, thick=0.30)
        for sgn in (-1, 1):
            add(sgn * 50, top(sgn * 50, 55), sgn * (88 + J(4)), -16 + J(4), width=0.44, s=s_cap + 0.02, tip_out=0.15, lift=0.03,
                sway=0.03 * sgn, thick=0.28)
            add(sgn * 72, top(sgn * 72, 45), sgn * (102 + J(4)), -30 + J(4), width=0.38, s=s_cap + 0.015, tip_out=0.17, lift=0.02,
                sway=0.02 * sgn, thick=0.28)
        n = int(spec.get("fringe_n", 5))
        for i, t in enumerate(np.linspace(-1, 1, n)):
            az0 = -sw * 22 + t * 30
            az1 = az0 + sw * (26 + 12 * abs(t)) + J(4)
            if hat is None:
                add(az0, 80, az1, 8 + 9 * abs(t) + J(4), width=0.52, s=s_cap + 0.03 + 0.008 * i,
                    tip_out=0.11 + J(0.03), lift=0.06, thick=0.28, ease=0.9, sway=0.03 * sw)
            else:                                        # short flat bangs peeking out under the cuff
                el0 = hat.line(az0) - 8
                add(az0, el0, az0 + (az1 - az0) * 0.5, el0 - 6 - 3 * abs(t), width=0.44, s=s_cap + 0.004 * i,
                    tip_out=0.05, lift=0.0, thick=0.22, ease=0.9)
        for az in np.linspace(-150, 150, 7) if hat is None else ():
            add(az, 86, az * 1.05 + J(8), 54 + J(5), width=0.46, s=s_cap + 0.045, tip_out=0.10, lift=0.05, thick=0.30)
        if hat is not None:              # wide round roots and ribbon thickness: tuck every vertex under the hat
            for m in parts[n_before:]:
                m.verts = hat.clamp(m.verts, hf)
    elif style_ == "zigzag":
        # smooth helmet with a saw-tooth fringe (flat-cartoon style)
        nape = spec.get("nape", -52)
        side = spec.get("side", -6)
        fringe = spec.get("fringe", 30)
        teeth, span, depth = spec.get("teeth", 5), spec.get("span", 62), spec.get("depth", 15)
        back = _hl(side, side, nape, k=1.1)

        def base(az):
            a = abs(az)
            if a <= span:
                return fringe
            if a <= span + 16:                          # temple: drops almost vertically to the side line
                return fringe + (side - fringe) * smoothstep(span, span + 16, a)
            return back(az)

        def low(az):
            el = base(az)
            if abs(az) < span:
                fr = ((az + span) / (2 * span) * teeth) % 1.0
                v = 1 - abs(2 * fr - 1)                       # 0 at the notch, 1 at the tooth tip
                win = smoothstep(span, span * 0.75, abs(az))
                el -= depth * v * win
            return el

        def s_fn(az, el):
            return s_cap + 0.03 * vol + 0.04 * vol * smoothstep(10, 70, el)
        parts.append(cap(hf, low, s_out=s_cap, n_az=180, n_el=22, s_fn=s_fn, edge_taper=False))
    elif style_ == "buzz":
        parts.append(cap(hf, _hl(40, -8, spec.get("nape", -55), k=1.1), s_out=1.028))
    elif style_ == "balding":
        parts.append(cap(hf, _hl(-5, -14, -52, k=1.1), high_fn=_hl(-2, 18, 30), s_out=1.05))
    elif style_ == "curly":
        parts.append(cap(hf, _hl(32, -12, spec.get("nape", -52), k=1.1), s_out=1.08 * vol))
        from .geom import ellipsoid
        for i in range(64):
            az = rng.uniform(-180, 180)
            el = rng.uniform(-25, 85)
            if abs(az) < 50 and el < 25:
                el = rng.uniform(25, 40)
            r = (0.10 + rng.uniform(0, 0.05)) * b.H * vol
            c = hf.point(az, el, 1.10 * vol + 0.02)
            if hat is not None:
                c = hat.clamp(c[None], hf)[0]
            parts.append(ellipsoid(r, r, r * 0.95, nu=18, nv=12, center=c))
    else:
        raise ValueError(f"unknown hairstyle {style_}")

    if spec.get("bun") and style_ not in ("bun", "bald"):     # top knot on any style
        from .geom import ellipsoid
        c = hf.point(spec.get("bun_az", 0), spec.get("bun_el", 78), s_cap + 0.16)
        r = 0.17 * b.H * spec.get("bun_size", 1.0)
        parts.append(ellipsoid(r, r * 0.95, r * 0.9, nu=28, nv=20, center=c))
    md = join(*parts)
    md.set_material(0)
    # tie / scrunchie accents keep material 1
    if "tie" in md.attrs:
        tie_v = md.attrs["tie"] > 0.5
        md.mat = [1 if all(tie_v[i] for i in f) else 0 for f in md.faces]
    # weights: head, long hair below the neck follows the chest
    z = md.verts[:, 2]
    wc = smoothstep(b.d["head_bot"] + 0.02 * b.H, b.d["torso_top"] - 0.15 * b.H, z)
    md.groups["head"] = 1 - wc
    md.groups["chest"] = wc
    return md, hf
