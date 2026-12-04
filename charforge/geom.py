"""Pure numpy mesh construction. No bpy here, so everything is unit-testable.

MeshData holds verts, quad/tri faces, per-face material index, per-loop UV,
vertex groups (bone weights + the 'ink' group that modulates outline width)
and free-form per-vertex attributes.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np


def spow(x, e):
    """Signed power used by superquadrics."""
    return np.sign(x) * np.abs(x) ** e


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a + 1e-12), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def normalize(v):
    v = np.asarray(v, dtype=float)
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.maximum(n, 1e-12)


@dataclass
class MeshData:
    verts: np.ndarray = field(default_factory=lambda: np.zeros((0, 3)))
    faces: list = field(default_factory=list)
    mat: list = field(default_factory=list)          # material slot per face
    uv: list = field(default_factory=list)           # per face: list of (u,v) per corner, or None
    groups: dict = field(default_factory=dict)       # name -> np.array weights (len verts)
    attrs: dict = field(default_factory=dict)        # name -> np.array per vertex

    @property
    def nv(self):
        return len(self.verts)

    def copy(self):
        return MeshData(self.verts.copy(), [list(f) for f in self.faces], list(self.mat),
                        [None if u is None else list(u) for u in self.uv],
                        {k: v.copy() for k, v in self.groups.items()},
                        {k: v.copy() for k, v in self.attrs.items()})

    def set_material(self, idx):
        self.mat = [idx] * len(self.faces)
        return self

    def set_group(self, name, w=1.0):
        self.groups[name] = np.full(self.nv, w, dtype=float) if np.isscalar(w) else np.asarray(w, float)
        return self

    def transform(self, M=None, t=None):
        if M is not None:
            self.verts = self.verts @ np.asarray(M).T
        if t is not None:
            self.verts = self.verts + np.asarray(t)
        return self

    def mirror_x(self):
        m = self.copy()
        m.verts[:, 0] *= -1
        m.faces = [list(reversed(f)) for f in m.faces]
        m.uv = [None if u is None else list(reversed(u)) for u in m.uv]
        return m

    def extend(self, other: "MeshData"):
        off = self.nv
        n_new = other.nv
        allg = set(self.groups) | set(other.groups)
        for g in allg:
            a = self.groups.get(g, np.zeros(self.nv))
            b = other.groups.get(g, np.zeros(n_new))
            self.groups[g] = np.concatenate([a, b])
        alla = set(self.attrs) | set(other.attrs)
        for k in alla:
            a = self.attrs.get(k, np.zeros(self.nv))
            b = other.attrs.get(k, np.zeros(n_new))
            self.attrs[k] = np.concatenate([a, b])
        self.verts = np.vstack([self.verts, other.verts]) if self.nv else other.verts.copy()
        self.faces += [[i + off for i in f] for f in other.faces]
        self.mat += list(other.mat) if other.mat else [0] * len(other.faces)
        self.uv += list(other.uv) if other.uv else [None] * len(other.faces)
        return self

    def finalize(self):
        if len(self.mat) < len(self.faces):
            self.mat += [0] * (len(self.faces) - len(self.mat))
        if len(self.uv) < len(self.faces):
            self.uv += [None] * (len(self.faces) - len(self.uv))
        return self


def join(*meshes):
    out = MeshData()
    for m in meshes:
        if m is not None:
            out.extend(m.finalize())
    return out


# --------------------------------------------------------------------------
# Grid helper: build a (rows x cols) vertex grid into faces with UVs
# --------------------------------------------------------------------------

def grid_faces(rows, cols, wrap_cols=True, offset=0):
    faces, uvs = [], []
    cmax = cols if wrap_cols else cols - 1
    for r in range(rows - 1):
        for c in range(cmax):
            c2 = (c + 1) % cols
            a = offset + r * cols + c
            b = offset + r * cols + c2
            cc = offset + (r + 1) * cols + c2
            d = offset + (r + 1) * cols + c
            faces.append([a, b, cc, d])
            u0, u1 = c / cmax, (c + 1) / cmax
            v0, v1 = r / (rows - 1), (r + 1) / (rows - 1)
            uvs.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    return faces, uvs


def cap_fan(ring_idx, center_idx, flip=False):
    faces = []
    n = len(ring_idx)
    for i in range(n):
        a, b = ring_idx[i], ring_idx[(i + 1) % n]
        faces.append([center_idx, b, a] if not flip else [center_idx, a, b])
    return faces


# --------------------------------------------------------------------------
# Superellipsoid (torso, garments, shoes, pelvis)
# --------------------------------------------------------------------------

def _arc_us(nu, e_h, a, b):
    """Angles giving (almost) equal arc length around a superellipse: boxy shapes otherwise get
    huge faces on their flat sides (cuts / openings on those faces become ragged)."""
    # arc length on one quadrant only, then mirrored: the sampling stays exactly symmetric
    q = np.linspace(0.0, math.pi / 2, 4097)
    x, y = a * np.cos(q) ** e_h, b * np.sin(q) ** e_h
    sq = np.r_[0.0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
    Q = sq[-1]
    t = np.arange(nu) * (4 * Q / nu)
    quad = np.minimum((t // Q).astype(int), 3)
    r = t - quad * Q
    g = np.where(quad % 2 == 0, np.interp(r, sq, q), math.pi / 2 - np.interp(Q - r, sq, q))
    return -math.pi + quad * (math.pi / 2) + g


def superellipsoid(a, b, c, e_v=0.4, e_h=0.5, nu=48, nv=28, taper=None, center=(0, 0, 0),
                   zmin=None, zmax=None, arc_u=False):
    """Closed superellipsoid. taper(zn) -> (sx, sy) multipliers, zn in [-1,1].

    e_v / e_h are vertical / horizontal exponents (0.1 boxy ... 1 round).
    zmin/zmax clamp the shape by flattening (keeps it closed).
    """
    vs = np.linspace(-math.pi / 2, math.pi / 2, nv + 1)[1:-1]
    us = _arc_us(nu, e_h, a, b) if arc_u else np.linspace(-math.pi, math.pi, nu, endpoint=False)
    V, U = np.meshgrid(vs, us, indexing="ij")
    cv, sv = np.cos(V), np.sin(V)
    x = a * spow(cv, e_v) * spow(np.cos(U), e_h)
    y = b * spow(cv, e_v) * spow(np.sin(U), e_h)
    z = c * spow(sv, e_v)
    if taper is not None:
        sx, sy = taper(z / c)
        x = x * sx
        y = y * sy
    pts = np.stack([x, y, z], -1).reshape(-1, 3)
    rows = nv - 1
    faces, uvs = grid_faces(rows, nu)
    bot = len(pts)
    top = bot + 1
    zb, zt = -c, c
    pts = np.vstack([pts, [[0, 0, zb], [0, 0, zt]]])
    faces += cap_fan(list(range(0, nu)), bot)
    faces += cap_fan(list(range((rows - 1) * nu, rows * nu)), top, flip=True)
    uvs += [None] * (2 * nu)
    if zmin is not None:
        pts[:, 2] = np.maximum(pts[:, 2], zmin)
    if zmax is not None:
        pts[:, 2] = np.minimum(pts[:, 2], zmax)
    pts = pts + np.asarray(center)
    return MeshData(pts, faces, [0] * len(faces), uvs).finalize()


def superellipsoid_front_y(x, z, a, b, c, e_v, e_h, taper=None):
    """Return y (negative = front) of the superellipsoid surface at (x, z) local coords."""
    sx, sy = (1.0, 1.0) if taper is None else taper(np.clip(z / c, -1, 1))
    a2, b2 = a * sx, b * sy
    zz = np.clip(np.abs(z / c), 0, 1)
    S = np.clip(1 - zz ** (2 / e_v), 0, None) ** (e_v / e_h)
    r = S - np.clip(np.abs(x / a2), 0, 1) ** (2 / e_h)
    return -b2 * np.clip(r, 0, None) ** (e_h / 2)


def superellipsoid_side_x(y, z, a, b, c, e_v, e_h, taper=None):
    sx, sy = (1.0, 1.0) if taper is None else taper(np.clip(z / c, -1, 1))
    a2, b2 = a * sx, b * sy
    zz = np.clip(np.abs(z / c), 0, 1)
    S = np.clip(1 - zz ** (2 / e_v), 0, None) ** (e_v / e_h)
    r = S - np.clip(np.abs(y / b2), 0, 1) ** (2 / e_h)
    return a2 * np.clip(r, 0, None) ** (e_h / 2)


# --------------------------------------------------------------------------
# Ellipsoid / sphere with optional egg taper (head, hands, buns)
# --------------------------------------------------------------------------

def ellipsoid(rx, ry, rz, nu=48, nv=32, egg=0.0, center=(0, 0, 0)):
    """egg>0 narrows the lower half (chin)."""
    m = superellipsoid(rx, ry, rz, e_v=1.0, e_h=1.0, nu=nu, nv=nv)
    p = m.verts
    if egg:
        zn = p[:, 2] / rz
        k = 1 - egg * np.clip(-zn, 0, 1) ** 2
        p[:, 0] *= k
        p[:, 1] *= k
    m.verts = p + np.asarray(center)
    return m


# --------------------------------------------------------------------------
# Sweep along a path (limbs, sleeves, hair clumps, straps, rims)
# --------------------------------------------------------------------------

def resample_path(pts, n):
    pts = np.asarray(pts, float)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, pts[:, i]) for i in range(3)], -1), t / max(s[-1], 1e-9)


def catmull_rom(ctrl, n=48):
    """Smooth curve through control points."""
    P = np.asarray(ctrl, float)
    if len(P) == 2:
        return resample_path(P, n)[0]
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    segs = len(P) - 3
    for i in range(segs):
        p0, p1, p2, p3 = P[i:i + 4]
        for t in np.linspace(0, 1, 16, endpoint=(i == segs - 1)):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    return resample_path(np.array(out), n)[0]


def path_frames(pts, up_hint=(0, -1, 0)):
    """Parallel-transport frames. Returns T, N, B arrays."""
    pts = np.asarray(pts, float)
    T = np.gradient(pts, axis=0)
    T = normalize(T)
    up = np.asarray(up_hint, float)
    if abs(np.dot(up, T[0])) > 0.95:
        up = np.array([1.0, 0, 0]) if abs(T[0][0]) < 0.9 else np.array([0, 0, 1.0])
    N0 = normalize(np.cross(np.cross(T[0], up), T[0]))
    N = [N0]
    for i in range(1, len(pts)):
        n = N[-1] - np.dot(N[-1], T[i]) * T[i]
        N.append(normalize(n))
    N = np.array(N)
    B = np.cross(T, N)
    return T, N, B


def sweep(path, radius, ring=24, flat=1.0, cap0="round", cap1="round", cap_rings=6,
          up_hint=(0, -1, 0), twist=0.0, profile=None, tip0=False, tip1=False, nrm=None):
    """Sweep a cross-section along `path`.

    radius: scalar or array (len path) -> half width (along B)
    flat:   scalar/array ratio of thickness (along N) to width
    cap:    'round' | 'flat' | None ; tip*: collapse that end to a point.
    profile: optional callable(theta)->r multiplier (e.g. pleats, ribs).
    Adds attrs 't' (0..1 along path) and 'ang' (around).
    """
    path = np.asarray(path, float)
    n = len(path)
    R = np.full(n, radius, float) if np.isscalar(radius) else np.asarray(radius, float)
    F = np.full(n, flat, float) if np.isscalar(flat) else np.asarray(flat, float)
    T, N, B = path_frames(path, up_hint)
    if nrm is not None:                      # explicit "thin" direction (e.g. head normal for hair)
        nn = np.asarray(nrm, float)
        nn = nn - (nn * T).sum(-1, keepdims=True) * T
        N = normalize(nn)
        B = np.cross(T, N)
    th = np.linspace(0, 2 * math.pi, ring, endpoint=False)
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1)
    tpar = np.concatenate([[0], np.cumsum(seg)])
    tpar = tpar / max(tpar[-1], 1e-9)

    rings = []
    tvals, avals = [], []

    def ring_at(i, r_scale=1.0, shift=0.0):
        tw = twist * tpar[i]
        c, s = np.cos(th + tw), np.sin(th + tw)
        prof = 1.0 if profile is None else profile(th)
        r = R[i] * r_scale * prof
        pts = path[i] + shift * T[i] + (c * r)[:, None] * B[i] + (s * r * F[i])[:, None] * N[i]
        return pts

    # start cap rings
    if cap0 == "round" and not tip0:
        for k in range(cap_rings - 1, 0, -1):
            a = k / cap_rings * math.pi / 2
            rings.append(ring_at(0, math.cos(a), -R[0] * math.sin(a) * min(1, F[0] + 0.3)))
            tvals.append(0.0)
    for i in range(n):
        rings.append(ring_at(i))
        tvals.append(tpar[i])
    if cap1 == "round" and not tip1:
        for k in range(1, cap_rings):
            a = k / cap_rings * math.pi / 2
            rings.append(ring_at(n - 1, math.cos(a), R[-1] * math.sin(a) * min(1, F[-1] + 0.3)))
            tvals.append(1.0)

    rows = len(rings)
    verts = np.vstack(rings)
    faces, uvs = grid_faces(rows, ring)
    t_attr = np.repeat(tvals, ring)
    a_attr = np.tile(th / (2 * math.pi), rows)

    extra = []
    # close ends
    def close(row, end_pt, flip):
        idx = list(range(row * ring, (row + 1) * ring))
        ci = len(verts) + len(extra)
        extra.append(end_pt)
        return cap_fan(idx, ci, flip=flip)

    end_faces = []
    endt = []
    if cap0 is not None or tip0:
        if tip0:
            p = path[0] - T[0] * 1e-4
        elif cap0 == "round":
            p = path[0] - T[0] * R[0] * min(1, F[0] + 0.3)
        else:
            p = path[0]
        end_faces += close(0, p, flip=False)
        endt.append(0.0)
    if cap1 is not None or tip1:
        if tip1:
            p = path[-1] + T[-1] * 1e-4
        elif cap1 == "round":
            p = path[-1] + T[-1] * R[-1] * min(1, F[-1] + 0.3)
        else:
            p = path[-1]
        end_faces += close(rows - 1, p, flip=True)
        endt.append(1.0)
    if extra:
        verts = np.vstack([verts, np.array(extra)])
        t_attr = np.concatenate([t_attr, endt])
        a_attr = np.concatenate([a_attr, np.zeros(len(extra))])
    faces += end_faces
    uvs += [None] * len(end_faces)
    faces = [list(reversed(f)) for f in faces]          # outward normals
    uvs = [None if u is None else list(reversed(u)) for u in uvs]
    md = MeshData(verts, faces, [0] * len(faces), uvs, {}, {"t": t_attr, "ang": a_attr})
    return md.finalize()


def torus_ring(center, axis, radius, tube_r, ring=48, tube=12, flat=1.0, height_scale=1.0,
               xscale=1.0, yscale=1.0):
    """Ring (hem, cuff, collar, beanie cuff). axis = ring normal."""
    axis = normalize(axis)
    ref = np.array([1.0, 0, 0]) if abs(axis[0]) < 0.9 else np.array([0, 1.0, 0])
    e1 = normalize(np.cross(axis, ref))
    e2 = np.cross(axis, e1)
    us = np.linspace(0, 2 * math.pi, ring, endpoint=False)
    vs = np.linspace(0, 2 * math.pi, tube, endpoint=False)
    pts = []
    for u in us:
        dirv = math.cos(u) * e1 * xscale + math.sin(u) * e2 * yscale
        c = np.asarray(center) + dirv * radius
        rd = normalize(dirv)
        for v in vs:
            pts.append(c + rd * math.cos(v) * tube_r * flat + axis * math.sin(v) * tube_r * height_scale)
    pts = np.array(pts)
    faces, uvs = [], []
    for i in range(ring):
        for j in range(tube):
            a = i * tube + j
            b = i * tube + (j + 1) % tube
            c = ((i + 1) % ring) * tube + (j + 1) % tube
            d = ((i + 1) % ring) * tube + j
            faces.append([a, d, c, b])
            uvs.append([(i / ring, j / tube), ((i + 1) / ring, j / tube),
                        ((i + 1) / ring, (j + 1) / tube), (i / ring, (j + 1) / tube)])
    return MeshData(pts, faces, [0] * len(faces), uvs).finalize()


def band(profile_fn, z0, z1, rows=6, nu=48, center=(0, 0, 0)):
    """Closed vertical band following a horizontal cross-section function.

    profile_fn(z, u) -> (x, y) point; produces a tube-like band (hems).
    """
    zs = np.linspace(z0, z1, rows)
    us = np.linspace(-math.pi, math.pi, nu, endpoint=False)
    pts = []
    for z in zs:
        for u in us:
            x, y = profile_fn(z, u)
            pts.append([x, y, z])
    pts = np.array(pts) + np.asarray(center)
    faces, uvs = grid_faces(rows, nu)
    return MeshData(pts, faces, [0] * len(faces), uvs).finalize()


def rounded_slab(w, h, t, r=None, n_corner=6, nz=1):
    """Rounded rectangle slab in XZ plane, thickness along -Y. Front face at y=-t."""
    r = min(w, h) * 0.2 if r is None else r
    pts2 = []
    for cx, cz, a0 in [(w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90),
                       (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)]:
        for k in range(n_corner + 1):
            a = math.radians(a0 + 90 * k / n_corner)
            pts2.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    m = len(pts2)
    back = [(x, 0.0, z) for x, z in pts2]
    front = [(x, -t, z) for x, z in pts2]
    verts = np.array(back + front + [(0, 0, 0), (0, -t, 0)])
    faces = []
    for i in range(m):
        j = (i + 1) % m
        faces.append([i, j, m + j, m + i])
    cb, cf = 2 * m, 2 * m + 1
    faces += cap_fan(list(range(m)), cb, flip=False)
    faces += cap_fan(list(range(m, 2 * m)), cf, flip=True)
    return MeshData(verts, faces, [0] * len(faces), [None] * len(faces)).finalize()


def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def ink_noise(verts, seed=0, lo=0.62, hi=1.0, freq=9.0):
    """Smooth pseudo-noise per vertex -> outline thickness factor (hand-drawn wobble)."""
    rng = np.random.default_rng(seed)
    k = rng.normal(size=(4, 3)) * freq
    ph = rng.uniform(0, 2 * math.pi, 4)
    v = sum(np.sin(verts @ k[i] + ph[i]) for i in range(4)) / 4.0
    v = (v + 1) / 2
    return lo + (hi - lo) * v


# --------------------------------------------------------------------------
# Orientation, closed-loop bands and surface-conforming patches
# --------------------------------------------------------------------------

def signed_volume(md):
    v = md.verts
    s = 0.0
    for f in md.faces:
        a = v[f[0]]
        for i in range(1, len(f) - 1):
            s += np.dot(a, np.cross(v[f[i]], v[f[i + 1]]))
    return s / 6.0


def orient_outward(md):
    """Closed part: make sure normals point outward (positive volume)."""
    if signed_volume(md) < 0:
        md.faces = [list(reversed(f)) for f in md.faces]
        md.uv = [None if u is None else list(reversed(u)) for u in md.uv]
    return md


def loop_band(loop, normals, up, height, thick, sec=12, boxy=0.55):
    """Closed band (hem, waistband, beanie cuff) around a closed loop of points.

    loop/normals: (n,3) points and outward horizontal normals; up: band axis.
    Cross-section is a rounded rectangle: `height` along up, `thick` outward.
    The inner face sits on the loop (so the band never floats).
    """
    loop, normals = np.asarray(loop, float), normalize(np.asarray(normals, float))
    up = normalize(np.asarray(up, float))
    if up.ndim == 1:
        up = np.repeat(up[None], len(loop), 0)
    th = np.linspace(0, 2 * math.pi, sec, endpoint=False)
    pts = []
    for p, n, u in zip(loop, normals, up):
        for t in th:
            c, s = spow(np.cos(t), boxy), spow(np.sin(t), boxy)
            pts.append(p + n * (thick / 2) * (1 + c) - n * thick * 0.15 + u * (height / 2) * s)
    pts = np.array(pts)
    n = len(loop)
    faces, uvs = [], []
    for i in range(n):
        for k in range(sec):
            a = i * sec + k
            b2 = i * sec + (k + 1) % sec
            c2 = ((i + 1) % n) * sec + (k + 1) % sec
            d = ((i + 1) % n) * sec + k
            faces.append([a, b2, c2, d])
            uvs.append([(i / n, k / sec), (i / n, (k + 1) / sec), ((i + 1) / n, (k + 1) / sec), ((i + 1) / n, k / sec)])
    md = MeshData(pts, faces, [0] * len(faces), uvs).finalize()
    return orient_outward(md)


def surface_patch(corners_xz, surf_y, thick, nu=10, nv=10, inset=0.3, front=True):
    """Slab that hugs a surface y = surf_y(x, z) (front side when front=True).

    corners_xz: 4 (x,z) corners in order TL, TR, BR, BL (bilinear map).
    The back layer is pushed `inset*thick` into the surface so it never floats.
    """
    c = np.asarray(corners_xz, float)
    us = np.linspace(0, 1, nu)
    vs = np.linspace(0, 1, nv)
    sgn = -1.0 if front else 1.0
    front_pts, back_pts = [], []
    for v in vs:
        for u in us:
            top = c[0] * (1 - u) + c[1] * u
            bot = c[3] * (1 - u) + c[2] * u
            x, z = top * (1 - v) + bot * v
            y = float(surf_y(x, z))
            front_pts.append([x, y + sgn * thick, z])
            back_pts.append([x, y - sgn * thick * inset, z])
    P = np.array(front_pts + back_pts)
    off = nu * nv
    faces, uvs = [], []
    for j in range(nv - 1):
        for i in range(nu - 1):
            a = j * nu + i
            q = [a, a + 1, a + nu + 1, a + nu]
            faces.append(q)
            uvs.append([(i / (nu - 1), 1 - j / (nv - 1)), ((i + 1) / (nu - 1), 1 - j / (nv - 1)),
                        ((i + 1) / (nu - 1), 1 - (j + 1) / (nv - 1)), (i / (nu - 1), 1 - (j + 1) / (nv - 1))])
            faces.append([x + off for x in reversed(q)])
            uvs.append(None)
    ring = [i for i in range(nu)] + [j * nu + nu - 1 for j in range(1, nv)] + \
           [(nv - 1) * nu + i for i in range(nu - 2, -1, -1)] + [j * nu for j in range(nv - 2, 0, -1)]
    for k in range(len(ring)):
        a, b2 = ring[k], ring[(k + 1) % len(ring)]
        faces.append([b2, a, a + off, b2 + off])
        uvs.append(None)
    md = MeshData(P, faces, [0] * len(faces), uvs).finalize()
    return orient_outward(md)


def vertex_normals(md):
    v = md.verts
    n = np.zeros_like(v)
    for f in md.faces:
        a = v[f[0]]
        for i in range(1, len(f) - 1):
            fn = np.cross(v[f[i]] - a, v[f[i + 1]] - a)
            for k in (f[0], f[i], f[i + 1]):
                n[k] += fn
    return normalize(n)


def thicken_open(md, t):
    """Give an OPEN surface real thickness (inner copy + rim). Closed pieces are untouched."""
    from collections import Counter
    c = Counter()
    for f in md.faces:
        for i in range(len(f)):
            c[(f[i], f[(i + 1) % len(f)])] += 1
    boundary = [(a, b) for (a, b) in c if (b, a) not in c]
    if not boundary:
        return md
    bverts = set(x for e in boundary for x in e)
    # only thicken connected pieces that own boundary edges
    parent = list(range(md.nv))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for f in md.faces:
        r0 = find(f[0])
        for i in f[1:]:
            r = find(i)
            if r != r0:
                parent[r] = r0
    open_roots = set(find(x) for x in bverts)
    sel_faces = [fi for fi, f in enumerate(md.faces) if find(f[0]) in open_roots]
    sel_verts = sorted(set(i for fi in sel_faces for i in md.faces[fi]))
    nrm = vertex_normals(md)
    remap = {v: md.nv + k for k, v in enumerate(sel_verts)}
    newv = md.verts[sel_verts] - nrm[sel_verts] * t
    md.verts = np.vstack([md.verts, newv])
    for g in list(md.groups):
        md.groups[g] = np.concatenate([md.groups[g], md.groups[g][sel_verts]])
    for k in list(md.attrs):
        md.attrs[k] = np.concatenate([md.attrs[k], md.attrs[k][sel_verts]])
    for fi in sel_faces:
        f = md.faces[fi]
        md.faces.append([remap[i] for i in reversed(f)])
        md.mat.append(md.mat[fi])
        md.uv.append(None if md.uv[fi] is None else list(reversed(md.uv[fi])))
    for a, b in boundary:
        md.faces.append([b, a, remap[a], remap[b]])
        md.mat.append(md.mat[0] if md.mat else 0)
        md.uv.append(None)
    return md
