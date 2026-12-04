"""Post-pose collision resolve.

Hair is built against the rest-pose body. Strong poses (arms up, head tilted back) can move
garments into it. After posing we push every hair vertex that ended up inside (or too close to)
a garment/skin collider back out along the collider normal, smooth the displacement over the hair
mesh, map it back to rest space through the vertex's skinning matrix and store it as a shape key
("pose_fix"). The fix is specific to the pose it was computed for (obj["cf_pose_fix"]).
"""
from __future__ import annotations

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

SKIP = ("hair", "head", "neck", "hat", "glasses", "headphones", "hair_clip", "prop")


def _eval_world(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    faces = [tuple(p.vertices) for p in me.polygons]
    M = np.array(obj.matrix_world)
    co = co @ M[:3, :3].T + M[:3, 3]
    ev.to_mesh_clear()
    return co, faces


def _outlines(objs, on):
    for o in objs:
        m = o.modifiers.get("Outline")
        if m:
            m.show_viewport = on
            m.show_render = on


def _skin_mats(obj, rig):
    """Per-vertex 3x3 linear part of the armature deformation (weighted bone matrices)."""
    names = [g.name for g in obj.vertex_groups]
    bm = {}
    for nm in names:
        pb = rig.pose.bones.get(nm)
        if pb is not None:
            m = pb.matrix @ pb.bone.matrix_local.inverted()
            bm[nm] = np.array(m.to_3x3())
    n = len(obj.data.vertices)
    out = np.zeros((n, 3, 3))
    wsum = np.zeros(n)
    for v in obj.data.vertices:
        for g in v.groups:
            nm = names[g.group]
            if nm in bm and g.weight > 0:
                out[v.index] += g.weight * bm[nm]
                wsum[v.index] += g.weight
    out[wsum < 1e-6] = np.eye(3)
    wsum[wsum < 1e-6] = 1
    return out / wsum[:, None, None]


def resolve_hair(ch, margin_h=0.010, iters=3, smooth=4, pose_name=""):
    cols = [k for k, o in ch.objects.items()
            if o.type == "MESH" and not any(k == s or k.startswith(s) for s in SKIP)]
    return resolve(ch, "hair", cols, margin_h, iters, smooth, pose_name, protect_head=True)


def resolve(ch, part, collider_keys, margin_h=0.010, iters=3, smooth=4, pose_name="", protect_head=False):
    """Push the posed `part` out of the colliders; stored as shape key 'pose_fix'. Returns max push."""
    hair = ch.objects.get(part)
    if hair is None:
        return 0.0
    H = ch.body.H
    cols = [ch.objects[k] for k in collider_keys if k in ch.objects]
    allobj = [o for o in ch.objects.values() if o.type == "MESH"]
    _outlines(allobj, False)
    bpy.context.view_layer.update()
    try:
        verts, polys = [], []
        for o in cols:
            co, fc = _eval_world(o)
            off = len(verts)
            verts += [Vector(v) for v in co]
            polys += [tuple(i + off for i in f) for f in fc]
        if not polys:
            return 0.0
        bvh = BVHTree.FromPolygons(verts, polys)
        hv, hf = _eval_world(hair)
        n = len(hv)
        # roots / inner shell hidden inside the skull are never touched
        hco, hfc = _eval_world(ch.objects["head"])
        hbvh = BVHTree.FromPolygons([Vector(v) for v in hco], hfc)
        hidden = np.zeros(n, bool)
        for i in (range(n) if protect_head else ()):
            loc, nrm, _, _ = hbvh.find_nearest(Vector(hv[i]), 0.5 * H)
            if loc is not None and np.dot(hv[i] - np.array(loc), np.array(nrm)) < 0:
                hidden[i] = True
        disp = np.zeros((n, 3))
        margin = margin_h * H
        # mesh adjacency for smoothing
        edges = set()
        for f in hf:
            for a, b in zip(f, f[1:] + f[:1]):
                edges.add((min(a, b), max(a, b)))
        E = np.array(sorted(edges))
        for _ in range(iters):
            p = hv + disp
            d = np.zeros((n, 3))
            for i in range(n):
                if hidden[i]:
                    continue
                loc, nrm, idx, dist = bvh.find_nearest(Vector(p[i]), 0.25 * H)
                if loc is None:
                    continue
                s = float(np.dot(p[i] - np.array(loc), np.array(nrm)))
                if s < margin:
                    d[i] = np.array(nrm) * (margin - s)
            if not d.any():
                break
            # spread the push to neighbours so strands bend instead of kinking
            mag = np.linalg.norm(d, axis=1)
            for _ in range(smooth):
                acc = np.zeros_like(d)
                cnt = np.zeros(n)
                np.add.at(acc, E[:, 0], d[E[:, 1]])
                np.add.at(acc, E[:, 1], d[E[:, 0]])
                np.add.at(cnt, E[:, 0], 1)
                np.add.at(cnt, E[:, 1], 1)
                avg = acc / np.maximum(cnt, 1)[:, None]
                d = np.where(mag[:, None] > 0, d, avg * 0.9)
                mag = np.linalg.norm(d, axis=1)
            disp += d
        moved = float(np.linalg.norm(disp, axis=1).max())
        if moved <= 1e-6:
            return 0.0
        # world -> object -> rest space
        Mi = np.array(hair.matrix_world.inverted().to_3x3())
        S = _skin_mats(hair, ch.rig)
        Si = np.linalg.inv(S)
        local = np.einsum("nij,nj->ni", Si, disp @ Mi.T)
        if hair.data.shape_keys is None:
            hair.shape_key_add(name="Basis", from_mix=False)
        sk = hair.data.shape_keys.key_blocks.get("pose_fix") or hair.shape_key_add(name="pose_fix", from_mix=False)
        base = np.empty(n * 3)
        hair.data.shape_keys.key_blocks["Basis"].data.foreach_get("co", base)
        sk.data.foreach_set("co", (base.reshape(-1, 3) + local).ravel())
        sk.value = 1.0
        hair["cf_pose_fix"] = pose_name
        return moved
    finally:
        _outlines(allobj, True)
        bpy.context.view_layer.update()
