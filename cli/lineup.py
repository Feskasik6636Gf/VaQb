"""Group shot: several characters side by side in one scene (style-consistency check + showcase).

  blender -b --factory-startup -P cli/lineup.py -- out.png presets/characters/*.json [--quality final]
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import numpy as np  # noqa: E402

from charforge import builder, post, stage, style  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
q = "preview"
if "--look" in argv:
    i = argv.index("--look")
    style.set_look(argv[i + 1])
    del argv[i:i + 2]
if "--quality" in argv:
    i = argv.index("--quality")
    q = argv[i + 1]
    del argv[i:i + 2]
out, files = argv[0], argv[1:]
specs = []
for f in files:
    d = builder.load_spec(f)
    specs += d if isinstance(d, list) else [d]

stage.reset_scene()
res = (1600, 900) if q == "preview" else (3200, 1800)
stage.render_settings(samples=24 if q == "preview" else 96, res=res)
stage.studio()
gap = float(os.environ.get("LINEUP_GAP", 0.90))
xs = (np.arange(len(specs)) - (len(specs) - 1) / 2) * gap
mins, maxs = [], []
for x, spec in zip(xs, specs):
    # gentle arc so nobody is hidden, everyone turned slightly toward the centre
    flat = bool(style.look("flat"))      # flat look: a straight catalogue row, everyone facing camera
    y = 0.18 * (abs(x) / max(1e-6, abs(xs).max())) ** 2 if len(specs) > 1 and not flat else 0
    ch = builder.build(spec, location=(float(x), float(y), 0.0), name=spec.get("name"))
    if not flat:
        ch.rig.rotation_euler.z = math.radians(-8 * x / max(1e-6, abs(xs).max()))
    mn, mx = ch.bbox()
    mins.append(mn)
    maxs.append(mx)
cam = stage.camera()
bmin, bmax = np.min(mins, 0), np.max(maxs, 0)
c = (bmin + bmax) / 2
lens, margin, pitch = 50.0 * style.look("lens_k", 1.0), 1.08, math.radians(2 if style.look("flat") else 5)
fov_h = 2 * math.atan(36 / 2 / lens)
fov_v = 2 * math.atan(36 / (res[0] / res[1]) / 2 / lens)
dist = max((bmax[0] - bmin[0]) / 2 * margin / math.tan(fov_h / 2),
           (bmax[2] - bmin[2]) / 2 * margin / math.tan(fov_v / 2)) + (c[1] - bmin[1])
loc = c + np.array([0, -math.cos(pitch), math.sin(pitch)]) * dist
cam.data.lens = lens
cam.data.sensor_fit = "HORIZONTAL"
cam.location = tuple(loc)
from mathutils import Vector  # noqa: E402
cam.rotation_euler = (Vector(tuple(c)) - Vector(tuple(loc))).to_track_quat("-Z", "Y").to_euler()
stage.render(out)
post.process(out)
print("wrote", out)
