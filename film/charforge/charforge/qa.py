"""Automatic geometry / material / render checks for a built Character.

Every check returns dicts {check, part, status: pass|warn|fail, value, limit, note}.
Geometry is evaluated WITHOUT the outline hull (the hull is a drawing aid, not form).
"""
from __future__ import annotations

import math
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

from . import style

SYMMETRIC_TAGS = {"head", "neck", "torso", "hat", "glasses", "headphones", "backpack", "necklace"}
PAIR_TAGS = [("arm.L", "arm.R"), ("hand.L", "hand.R"), ("leg.L", "leg.R"), ("shoe.L", "shoe.R")]
ASYM_ALLOWED = {"hair", "hair_clip", "scarf", "watch", "prop", "top_shirt", "top_polo"}


class Geo:
    """Evaluated world-space geometry of one object, with weights and components."""

    def __init__(self, obj, dg):
        ev = obj.evaluated_get(dg)
        me = ev.to_mesh()
        n = len(me.vertices)
        co = np.empty(n * 3)
        me.vertices.foreach_get("co", co)
        M = np.array(obj.matrix_world)
        self.v = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        self.faces = [tuple(p.vertices) for p in me.polygons]
        self.mat_idx = [p.material_index for p in me.polygons]
        self.area = np.array([p.area for p in me.polygons])
        ev.to_mesh_clear()
        self.obj = obj
        self.tag = obj.get("cf_part", obj.name)
        self._bvh = None
        # vertex group weights by name (original mesh topology == evaluated without outline;
        # thicken adds a copy of vertices, so weights are tiled)
        self.w = {}
        n0 = len(obj.data.vertices)
        names = {vg.index: vg.name for vg in obj.vertex_groups}
        W = {k: np.zeros(n0) for k in names}
        for vi, vtx in enumerate(obj.data.vertices):
            for g in vtx.groups:
                W[g.group][vi] = g.weight
        for k, arr in W.items():
            self.w[names[k]] = np.tile(arr, n // n0) if n % n0 == 0 else np.resize(arr, n)

    @property
    def bvh(self):
        if self._bvh is None:
            self._bvh = BVHTree.FromPolygons([tuple(x) for x in self.v], self.faces, all_triangles=False)
        return self._bvh

    def comp_bvhs(self, vmask=None):
        """One BVH per connected (closed) piece -> robust inside tests on multi-piece objects."""
        key = None if vmask is None else hash(np.asarray(vmask).tobytes())
        cache = getattr(self, "_cb", {})
        if key in cache:
            return cache[key]
        out = []
        for comp in self.components():
            cm = np.zeros(len(self.v), bool)
            cm[comp] = True
            if vmask is not None:
                if np.mean(np.asarray(vmask)[comp]) < 0.5:
                    continue
            fs = [f for f in self.faces if cm[f[0]]]
            if fs:
                out.append(BVHTree.FromPolygons([tuple(x) for x in self.v], fs, all_triangles=False))
        cache[key] = out
        self._cb = cache
        return out

    def sub_bvh(self, vmask):
        fs = [f for f in self.faces if all(vmask[i] for i in f)]
        if not fs:
            return None
        return BVHTree.FromPolygons([tuple(x) for x in self.v], fs, all_triangles=False)

    def components(self):
        parent = np.arange(len(self.v))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a
        for f in self.faces:
            r0 = find(f[0])
            for i in f[1:]:
                r = find(i)
                if r != r0:
                    parent[r] = r0
        roots = np.array([find(i) for i in range(len(self.v))])
        used = sorted(set(roots[[i for f in self.faces for i in f]]))
        return [np.nonzero(roots == r)[0] for r in used]


def inside_depth(bvh, pts, max_dist=1.0):
    """Depth (>0) of each point inside the closed surface(s), else 0. bvh: BVHTree, Geo or list."""
    if isinstance(bvh, Geo):
        bvh = bvh.comp_bvhs()
    if isinstance(bvh, list):
        out = np.zeros(len(pts))
        for bb in bvh:
            out = np.maximum(out, inside_depth(bb, pts, max_dist))
        return out
    out = np.zeros(len(pts))
    for i, p in enumerate(pts):
        loc, nrm, idx, dist = bvh.find_nearest(Vector(p), max_dist)
        if loc is None:
            continue
        if _parity_inside(bvh, Vector(p)):
            out[i] = dist
    return out


_DIRS = [Vector((0.5773, 0.5773, 0.5773)), Vector((-0.4472, 0.0, 0.8944)), Vector((0.0, -0.8944, -0.4472))]


def _hits(bvh, p, d, max_hits=64):
    n = 0
    o = p.copy()
    for _ in range(max_hits):
        loc, nrm, idx, dist = bvh.ray_cast(o, d, 10.0)
        if loc is None:
            break
        n += 1
        o = loc + d * 1e-6
    return n


def _parity_inside(bvh, p):
    """Majority vote of ray-parity along 3 skew directions (robust to grazing rays)."""
    votes = sum(_hits(bvh, p, d) % 2 for d in _DIRS)
    return votes >= 2


def min_dist(bvh, pts, max_dist=0.5):
    best = 1e9
    for p in pts:
        loc, nrm, idx, dist = bvh.find_nearest(Vector(p), max_dist)
        if loc is not None:
            best = min(best, dist)
            if best < 1e-5:
                break
    return best


def _r(check, part, status, value=None, limit=None, note=""):
    return dict(check=check, part=part, status=status,
                value=None if value is None else round(float(value), 5),
                limit=limit, note=note)


def _set_outlines(ch, on):
    for o in ch.objects.values():
        for m in o.modifiers:
            if m.name == "Outline":
                m.show_viewport = on
                m.show_render = on


def evaluate(ch, rest=False):
    rig = ch.rig
    prev = rig.data.pose_position
    rig.data.pose_position = "REST" if rest else "POSE"
    _set_outlines(ch, False)
    # pose-specific collision fixes belong to the pose, not to the rest shape
    fixes = [o.data.shape_keys.key_blocks["pose_fix"] for o in ch.objects.values()
             if o.type == "MESH" and o.data.shape_keys and "pose_fix" in o.data.shape_keys.key_blocks]
    for kb in fixes:
        kb.mute = rest
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    geos = {t: Geo(o, dg) for t, o in ch.objects.items()}
    for kb in fixes:
        kb.mute = False
    _set_outlines(ch, True)
    rig.data.pose_position = prev
    bpy.context.view_layer.update()
    return geos


def _bone_head(rig, name):
    pb = rig.pose.bones[name]
    return np.array(rig.matrix_world @ pb.head)


# ---------------------------------------------------------------------------

def run(ch, pose_name=""):
    H = ch.body.H
    res = []
    posed = evaluate(ch, rest=False)
    rest = evaluate(ch, rest=True)
    tags = list(posed)

    def find(prefix):
        return [t for t in tags if t == prefix or t.startswith(prefix)]

    # 1. mesh sanity: degenerate faces, outward normals per closed component
    for t, g in rest.items():
        bad = int(np.sum(g.area < 1e-12))
        res.append(_r("degenerate_faces", t, "pass" if bad == 0 else "fail", bad, 0))

    # 2. floating components: every connected piece must touch another piece or object
    tol = 0.004 * H
    for t, g in rest.items():
        comps = g.components()
        others = [o for k, o in rest.items() if k != t]
        floating = 0
        worst = 0.0
        where = []
        for ci, comp in enumerate(comps):
            pts = g.v[comp][:: max(1, len(comp) // 300)]
            d = 1e9
            for o in others:
                d = min(d, min_dist(o.bvh, pts))
                if d <= tol:
                    break
            if d > tol:
                for o in others:
                    if np.any(inside_depth(o, pts[::3], 0.5) > 0):
                        d = 0.0
                        break
            if d > tol and len(comps) > 1:
                mask = np.zeros(len(g.v), bool)
                mask[np.concatenate([c for k, c in enumerate(comps) if k != ci])] = True
                sb = g.sub_bvh(mask)
                if sb is not None:
                    d = min(d, min_dist(sb, pts))
            if d > tol:
                floating += 1
                worst = max(worst, d)
                where.append(tuple(np.round(g.v[comp].mean(0), 3)))
        res.append(_r("floating_parts", t, "pass" if floating == 0 else "fail", worst if floating else 0.0,
                      f"<= {tol:.4f} m", f"{floating} of {len(comps)} pieces detached at {where[:3]}" if floating else f"{len(comps)} pieces"))

    # 3. head / neck connection (posed)
    if "neck" in posed and "head" in posed:
        nk = posed["neck"]
        top = nk.v[nk.v[:, 2] > np.percentile(nk.v[:, 2], 92)]
        dep = inside_depth(posed["head"], top)
        ok = np.mean(dep > 0) > 0.9
        res.append(_r("head_neck_join", "neck", "pass" if ok else "fail", float(np.mean(dep > 0)), ">0.9",
                      "neck top hidden inside head"))
        low = nk.v[nk.v[:, 2] < np.percentile(nk.v[:, 2], 8)]
        torso = posed.get("top") or posed.get("torso")
        if torso is not None:
            dep = inside_depth(torso, low)
            res.append(_r("neck_torso_join", "neck", "pass" if np.mean(dep > 0) > 0.9 else "fail",
                          float(np.mean(dep > 0)), ">0.9", "neck base hidden inside collar/torso"))

    # 4. hand <-> sleeve / arm connection and hand clashes (posed)
    rig = ch.rig
    for s in ("L", "R"):
        hk = f"hand.{s}"
        if hk not in posed:
            continue
        hg = posed[hk]
        wrist = _bone_head(rig, f"hand.{s}")
        carriers = [posed[k] for k in (f"arm.{s}", "top", "outer") if k in posed]
        d = min(min_dist(c.bvh, hg.v[::3]) for c in carriers) if carriers else 1e9
        if d >= 0.002 * H and any(np.any(inside_depth(c, hg.v[::2], 0.3) > 0) for c in carriers):
            d = 0.0
        res.append(_r("hand_sleeve_join", hk, "pass" if d < 0.002 * H else "fail", d, "<0.002H",
                      "hand emerges from sleeve / arm"))
        far = np.linalg.norm(hg.v - wrist, axis=1) > 0.55 * ch.body.d["hand_s"]
        pts = hg.v[far][::2]
        for k in [k for k in ("head", "torso", "top", "outer", "hair", f"hand.{'R' if s == 'L' else 'L'}")
                  + tuple(find("bottom_")) + tuple(find("skirt")) + tuple(find("leg.")) if k in posed]:
            dep = inside_depth(posed[k], pts, 0.2)
            dmax = float(dep.max()) if len(dep) else 0.0
            lim = 0.012 * H
            where = f"at {tuple(np.round(pts[int(np.argmax(dep))], 3))}" if dmax > lim else ""
            res.append(_r("hand_clash", f"{hk}->{k}", "pass" if dmax <= lim else "fail", dmax, f"<= {lim:.4f}", where))

    # 5. limbs through torso (beyond the shoulder join zone)
    for s in ("L", "R"):
        sh = _bone_head(rig, f"upper_arm.{s}")
        for k in ("top", "outer", f"arm.{s}"):
            if k not in posed:
                continue
            g = posed[k]
            aw = g.w.get(f"upper_arm.{s}", np.zeros(len(g.v))) + g.w.get(f"forearm.{s}", np.zeros(len(g.v)))
            sel = (aw > 0.5) & (np.linalg.norm(g.v - sh, axis=1) > max(2.6 * ch.body.d["arm_r"], 0.26 * H))  # armpit = sewn join zone
            if not sel.any():
                continue
            src = g if k in ("top", "outer") else (posed.get("top") or posed.get("torso"))
            if src is None:
                continue
            tw = src.w.get("chest", 0) + src.w.get("spine", 0) + src.w.get("hips", 0)
            tb = src.comp_bvhs(np.asarray(tw) > 0.5) if np.ndim(tw) else src
            if tb is None or (isinstance(tb, list) and not tb):
                continue
            pv = g.v[sel][::2]
            dep = inside_depth(tb, pv, 0.2)
            dmax = float(dep.max()) if len(dep) else 0
            lim = 0.012 * H
            where = f"at {tuple(np.round(pv[int(np.argmax(dep))], 3))}" if dmax > lim else ""
            res.append(_r("arm_through_torso", f"{k}:{s}", "pass" if dmax <= lim else "fail", dmax, f"<= {lim:.4f}",
                          where))

    # 6. legs vs each other, skirt poke-through
    for k in find("bottom_"):
        g = posed[k]
        wl = g.w.get("thigh.L", 0) + g.w.get("shin.L", 0)
        wr = g.w.get("thigh.R", 0) + g.w.get("shin.R", 0)
        low = g.v[:, 2] < ch.body.d["hip_z"] - 0.22 * H
        bl = g.comp_bvhs((np.asarray(wr) > 0.6) & low)
        if bl:
            pts = g.v[(np.asarray(wl) > 0.6) & low][::3]
            dep = inside_depth(bl, pts, 0.2)
            dmax = float(dep.max()) if len(dep) else 0
            res.append(_r("legs_cross", k, "pass" if dmax <= 0.01 * H else "fail", dmax, "<= 0.01H"))
    if "skirt" in posed:
        sg = posed["skirt"]
        zmin = sg.v[:, 2].min() + 0.02 * H
        for s in ("L", "R"):
            if f"leg.{s}" in posed:
                lg = posed[f"leg.{s}"]
                pts = lg.v[lg.v[:, 2] > zmin]
                if len(pts):
                    # legs may leave the skirt only through the hem opening (sitting / running knees come
                    # out from under it). A leg poking THROUGH the fabric = the leg axis from the hip to
                    # that point crosses the skirt surface while the point itself is outside.
                    axis = [_bone_head(rig, f"thigh.{s}"), _bone_head(rig, f"shin.{s}"), _bone_head(rig, f"foot.{s}")]
                    poke, tested, last = 0, 0, None
                    for p in pts[::2]:
                        dirv = Vector((p[0], p[1], 0.0))
                        if dirv.length < 1e-6:
                            continue
                        dn = dirv.normalized()
                        # 3 slightly tilted rays: a single ray can slip exactly along a ring edge
                        outside = all(sg.bvh.ray_cast(Vector(p), (dn + Vector((0, 0, tz))).normalized(), 1.0)[0]
                                      is None for tz in (0.0, 0.031, -0.047))
                        tested += 1
                        if not outside:
                            continue
                        # closest point on the leg axis polyline
                        best, seg_end, k_best = 1e9, None, 0
                        for k in range(2):
                            a0, a1 = axis[k], axis[k + 1]
                            t = np.clip(np.dot(p - a0, a1 - a0) / max(np.dot(a1 - a0, a1 - a0), 1e-12), 0, 1)
                            q = a0 + (a1 - a0) * t
                            dd = np.linalg.norm(p - q)
                            if dd < best:
                                best, seg_end, k_best = dd, q, k
                        path = axis[:k_best + 1] + [seg_end, p]
                        crossed = False
                        for a0, a1 in zip(path[:-1], path[1:]):
                            dv = a1 - a0
                            ln = float(np.linalg.norm(dv))
                            if ln < 1e-6:
                                continue
                            hit = sg.bvh.ray_cast(Vector(a0), Vector(dv / ln), ln)
                            if hit[0] is not None:
                                crossed = True
                                break
                        if crossed:
                            poke += 1
                            last = p
                    frac = poke / max(1, tested)
                    dynamic = pose_name in ("run", "jump")   # a running skirt needs cloth sim -> flag for an artist
                    st = "pass" if frac < 0.02 else ("warn" if dynamic and frac < 0.06 else "fail")
                    res.append(_r("skirt_poke_through", f"leg.{s}", st,
                                  frac, "<0.02", "legs leave the skirt only through the hem" +
                                  (f" (e.g. at {tuple(np.round(last, 3))})" if poke else "")))

    # 7. long hair through body
    if "hair" in posed:
        for k in ("top", "outer", "torso", "backpack"):
            if k in posed:
                hv = posed["hair"].v[::3]
                dep = inside_depth(posed[k], hv, 0.2)
                dmax = float(dep.max()) if len(dep) else 0
                where = tuple(np.round(hv[int(np.argmax(dep))], 3)) if dmax > 0 else ""
                res.append(_r("hair_through_body", f"hair->{k}", "pass" if dmax <= 0.015 * H else "fail", dmax,
                              "<= 0.015H", f"at {where}" if dmax > 0.015 * H else ""))
        dep = inside_depth(posed["head"], posed["hair"].v[::2], 0.2)
        frac = float(np.mean(dep > 0.01 * H))
        res.append(_r("hair_inside_head", "hair", "pass" if frac < 0.6 else "warn", frac, "<0.6",
                      "share of hair vertices buried in the skull (roots are expected)"))
    for k in ("hat", "glasses", "headphones"):
        if k in posed:
            dep = inside_depth(posed["head"], posed[k].v[::2], 0.2)
            dmax = float(dep.max())
            res.append(_r("headwear_into_head", k, "pass" if dmax <= 0.002 * H else "fail", dmax, "<= 0.002H"))

    # 8. head into collar when nodding
    for k in ("top", "outer"):
        if k in posed:
            dep = inside_depth(posed[k], posed["head"].v[::2], 0.2)
            dmax = float(dep.max())
            res.append(_r("head_into_collar", f"head->{k}", "pass" if dmax <= 0.02 * H else "fail", dmax, "<= 0.02H"))

    # 9. ground contact
    shoes = [posed[k] for k in find("shoe.")]
    if shoes:
        lows = [float(g.v[:, 2].min()) for g in shoes]
        allmin = min(float(g.v[:, 2].min()) for g in posed.values())
        res.append(_r("ground_no_sink", "all", "pass" if allmin >= -0.004 * H else "fail", allmin, ">= -0.004H"))
        airborne = pose_name in ("run", "jump")
        seated = pose_name == "sit"
        ok = airborne or min(lows) <= 0.02 * H
        res.append(_r("ground_contact", "shoes", "pass" if ok else ("warn" if seated else "fail"), min(lows),
                      "<= 0.02H", "seated characters need a chair" if seated else ""))

    # 10. symmetry (rest pose)
    def sym_err(a, b):
        kd = KDTree(len(b))
        for i, p in enumerate(b):
            kd.insert(Vector((-p[0], p[1], p[2])), i)
        kd.balance()
        step = max(1, len(a) // 600)
        return max(kd.find(Vector(p))[2] for p in a[::step])

    sym_tol = 0.003 * H
    for t, g in rest.items():
        base = t.split("_")[0]
        if t in SYMMETRIC_TAGS or t.startswith("bottom_") or t in ("top", "outer", "skirt"):
            if t in ("top", "outer") and ch.spec["outfit"].get(t, {}) and \
                    ch.spec["outfit"][t].get("type") in ("shirt", "polo"):
                continue
            e = sym_err(g.v, g.v)
            res.append(_r("symmetry", t, "pass" if e <= sym_tol else "fail", e, f"<= {sym_tol:.4f}"))
    from .poses import resolve_pose
    hands = resolve_pose(ch.spec.get("pose", "idle")).get("hands", ("relaxed", "relaxed"))
    for a, b in PAIR_TAGS:
        if a.startswith("hand") and hands[0] != hands[1]:
            continue
        if a in rest and b in rest:
            e = sym_err(rest[a].v, rest[b].v)
            res.append(_r("symmetry_pair", f"{a}/{b}", "pass" if e <= sym_tol else "fail", e, f"<= {sym_tol:.4f}"))

    # 11. proportions (rest)
    d = ch.body.d
    allv = np.vstack([g.v for k, g in rest.items() if k not in ("hat", "hair", "headphones")])
    height = allv[:, 2].max()
    hh = d["head_h"]
    ratio = height / hh
    # allowed range follows the style universe (head heights; H-based range / head_h factor, + tolerance)
    lo_h, hi_h = style.PROPORTIONS["height_heads"][1:]
    lo_r, hi_r = min(3.2, lo_h / 1.12 - 0.1), max(4.5, hi_h / 0.95 + 0.1)
    res.append(_r("proportion_height_heads", "body", "pass" if lo_r <= ratio <= hi_r else "fail", ratio,
                  f"{lo_r:.1f}..{hi_r:.1f}"))
    tg = rest.get("top") or rest.get("torso")
    if tg is not None:
        tw_ = tg.w.get("chest", 0) + tg.w.get("spine", 0) + tg.w.get("hips", 0)
        sel = np.asarray(tw_) > 0.5
        shoulder_w = tg.v[sel][:, 0].ptp() if sel.any() else tg.v[:, 0].ptp()
    else:
        shoulder_w = 0
    sw = shoulder_w / d["head_w"]
    res.append(_r("proportion_torso_to_head", "body", "pass" if 0.55 <= sw <= 1.25 else "fail", sw, "0.55..1.25"))
    for s in ("L", "R"):
        if f"hand.{s}" in rest:
            hz = rest[f"hand.{s}"].v[:, 2].min()
            rel = (d["hip_z"] - hz) / d["leg_len"]
            res.append(_r("proportion_hand_reach", f"hand.{s}", "pass" if 0.0 <= rel <= 0.45 else "fail", rel,
                          "0..0.45 leg", "fingertips between crotch and mid-thigh"))

    # 12. materials
    for t, o in ch.objects.items():
        slots = [s.material for s in o.material_slots]
        miss = sum(1 for s in slots if s is None)
        res.append(_r("materials_assigned", t, "pass" if miss == 0 else "fail", miss, 0))
        for m in slots:
            if m and m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type == "TEX_IMAGE" and (n.image is None or not (n.image.has_data or
                                                                           os.path.exists(bpy.path.abspath(n.image.filepath)))):
                        res.append(_r("texture_loaded", t, "fail", note=n.name))
    return res


def summarize(results):
    fails = [r for r in results if r["status"] == "fail"]
    warns = [r for r in results if r["status"] == "warn"]
    return {"total": len(results), "fail": len(fails), "warn": len(warns), "pass": len(results) - len(fails) - len(warns),
            "failed": fails, "warnings": warns}


# ---------------------------------------------------------------------------
# Render checks
# ---------------------------------------------------------------------------

def frame_check(ch, cam):
    from bpy_extras.object_utils import world_to_camera_view
    mn, mx = ch.bbox()
    sc = bpy.context.scene
    corners = [Vector((x, y, z)) for x in (mn[0], mx[0]) for y in (mn[1], mx[1]) for z in (mn[2], mx[2])]
    co = [world_to_camera_view(sc, cam, c) for c in corners]
    ok = all(-0.01 <= c.x <= 1.01 and -0.01 <= c.y <= 1.01 for c in co)
    return _r("render_in_frame", "camera", "pass" if ok else "warn", note="character bbox inside frame")


def image_checks(path):
    from PIL import Image
    im = np.asarray(Image.open(path).convert("RGB")).astype(float)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    magenta = float(np.mean((r > 230) & (b > 230) & (g < 40)))
    ink = float(np.mean((r < 70) & (g < 70) & (b < 100) & (b > r)))
    lum = float(im.mean())
    out = [
        _r("render_missing_texture", path.split("/")[-1], "pass" if magenta < 1e-4 else "fail", magenta, "<1e-4"),
        _r("render_outline_present", path.split("/")[-1], "pass" if ink > 0.002 else "fail", ink, ">0.002"),
        _r("render_exposure", path.split("/")[-1], "pass" if 40 < lum < 225 else "warn", lum, "40..225"),
    ]
    return out
