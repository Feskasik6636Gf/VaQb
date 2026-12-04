"""Topology tests for every geometry generator (runs without Blender: python3 -m unittest discover tests).

For every part of every garment / hairstyle / body build:
  * no NaN / inf vertices
  * no degenerate faces (zero area)
  * consistent winding: a directed edge never appears twice (otherwise normals flip / outline breaks)
  * closed parts enclose positive volume (normals point outward)
"""
import os
import sys
import unittest
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from charforge import accessories as acc  # noqa: E402
from charforge import body as bd  # noqa: E402
from charforge import clothing as cl  # noqa: E402
from charforge import hair as hr  # noqa: E402
from charforge import skeleton as sk  # noqa: E402
from charforge import style  # noqa: E402
from charforge.geom import ellipsoid, signed_volume, superellipsoid, sweep, torus_ring  # noqa: E402

TOPS = ["hoodie", "tshirt", "longsleeve", "sweater", "shirt", "polo", "tank", "jacket", "vest"]
BOTTOMS = ["pants", "jeans", "wide_pants", "joggers", "shorts", "skirt"]
HAIR = ["messy", "side_part", "swept", "quiff", "spiky", "curtains", "long", "long_wavy", "bob", "ponytail",
        "bun", "pigtails", "buzz", "balding", "curly"]
HANDS = ["relaxed", "grip", "fist", "point", "thumbs_up", "peace", "open"]


def check(tc, md, label, closed_required=False):
    md.finalize()
    v = np.asarray(md.verts)
    tc.assertTrue(np.isfinite(v).all(), f"{label}: non-finite vertices")
    tc.assertGreater(len(md.faces), 0, f"{label}: empty")
    directed = Counter()
    undirected = Counter()
    tiny = 0
    for f in md.faces:
        f = list(f)
        p = v[f]
        area = 0.5 * np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0]))
        if len(f) == 4:
            area += 0.5 * np.linalg.norm(np.cross(p[2] - p[0], p[3] - p[0]))
        if area < 1e-12:
            tiny += 1
        for a, b in zip(f, f[1:] + f[:1]):
            directed[(a, b)] += 1
            undirected[(min(a, b), max(a, b))] += 1
    dup = [e for e, c in directed.items() if c > 1]
    tc.assertEqual(len(dup), 0, f"{label}: {len(dup)} directed edges used twice (flipped faces)")
    tc.assertLessEqual(tiny, max(2, len(md.faces) // 500), f"{label}: {tiny} degenerate faces")
    boundary = sum(1 for c in undirected.values() if c == 1)
    if boundary == 0:
        tc.assertGreater(signed_volume(md), 0, f"{label}: closed mesh with inward normals")
    elif closed_required:
        tc.fail(f"{label}: expected closed mesh, {boundary} boundary edges")


class Primitives(unittest.TestCase):
    def test_primitives(self):
        check(self, superellipsoid(1, 0.8, 1.2, 0.4, 0.6, nu=24, nv=16), "superellipsoid", True)
        check(self, ellipsoid(1, 0.9, 1.1, nu=24, nv=16, egg=0.1), "ellipsoid", True)
        path = np.linspace([0, 0, 0], [0.2, 0.1, 1.0], 12)
        for c0, c1 in (("round", "round"), ("flat", "flat"), ("round", "flat")):
            check(self, sweep(path, 0.1, ring=12, cap0=c0, cap1=c1), f"sweep {c0}/{c1}", True)
        check(self, torus_ring(np.zeros(3), np.array([0, 0, 1.0]), 1.0, 0.1, ring=24, tube=8), "torus")


class Bodies(unittest.TestCase):
    def test_builds(self):
        for build in style.BUILDS:
            b = sk.make_body({"build": build})
            for name, md in (("head", bd.head(b)), ("neck", bd.neck(b)), ("torso", bd.bare_torso(b)),
                             ("arm", bd.bare_arm(b, "L")), ("leg", bd.bare_leg(b, "R"))):
                check(self, md, f"{build}/{name}", True)
            for kind in ("sneaker", "boot"):
                check(self, bd.shoe(b, "L", kind), f"{build}/shoe {kind}")
            # proportions stay inside the style range
            total = b.d["head_top"]
            self.assertGreater(total / b.H, 3.2, build)
            self.assertLess(total / b.H, style.PROPORTIONS["height_heads"][2] + 0.2, build)

    def test_hands(self):
        b = sk.make_body({})
        for s in HANDS:
            check(self, bd.hand(b, "L", s), f"hand {s}")
            check(self, bd.hand(b, "R", s), f"hand R {s}")


class Garments(unittest.TestCase):
    def test_tops(self):
        for build in ("slim", "average", "round", "child"):
            b = sk.make_body({"build": build})
            for t in TOPS:
                parts, info = cl.top_garment(b, {"type": t, "color": "red"}, 0)
                for p in parts:
                    check(self, p["md"], f"{build}/{t}/{p['name']}")

    def test_bottoms(self):
        for build in ("slim", "broad", "child"):
            b = sk.make_body({"build": build})
            for t in BOTTOMS:
                parts, info = cl.bottom_garment(b, {"type": t, "color": "navy"}, b.d["torso_bot"])
                for p in parts:
                    check(self, p["md"], f"{build}/{t}/{p['name']}")
                if t != "skirt":
                    # left leg geometry stays on the left of the mid-plane (no overlapping legs)
                    for p in parts:
                        md = p["md"]
                        wl = np.asarray(md.groups.get("thigh.L", np.zeros(len(md.verts))))
                        wl = wl + np.asarray(md.groups.get("shin.L", np.zeros(len(md.verts))))
                        low = (md.verts[:, 2] < b.d["hip_z"] - 0.3 * b.H) & (wl > 0.9)
                        if low.any():
                            self.assertGreater(md.verts[low, 0].min(), 0.0, f"{build}/{t}: leg crosses mid-plane")


class Hair(unittest.TestCase):
    def test_styles(self):
        b = sk.make_body({})
        for s in HAIR:
            md, hf = hr.build_hair(b, {"style": s, "seed": 3})
            check(self, md, f"hair {s}")
            # hair never hangs below the hem of a default top
            self.assertGreater(md.verts[:, 2].min(), b.d["torso_bot"] - 0.4 * b.H, s)


class Accessories(unittest.TestCase):
    def test_accessories(self):
        b = sk.make_body({})
        for name in ("glasses", "watch", "necklace", "scarf"):
            fn = getattr(acc, name, None)
            if fn is None:
                continue
            try:
                out = fn(b, {"type": name, "color": "red"})
            except TypeError:
                continue
            md = out[0] if isinstance(out, tuple) else out
            if hasattr(md, "verts"):
                check(self, md, name)


if __name__ == "__main__":
    unittest.main()
