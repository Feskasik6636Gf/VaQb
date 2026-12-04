"""Build + bake a worldforge location into a web pack (model.glb + world.json) for the what-if-world skill.
  blender -b --factory-startup -P cli/build_world.py -- classroom OUT_DIR [--size 4096] [--spp 32] [--exposure 0] [--out-size 4096]
      [--mood day|morning|sunset|evening|night]   -> OUT_DIR/classroom_night/ (worldforge/moods.py)"""
import importlib
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
while not os.path.exists(os.path.join(ROOT, "worldforge", "__init__.py")) and os.path.dirname(ROOT) != ROOT:
    ROOT = os.path.dirname(ROOT)       # works from cli/ (repo) and from worldforge/cli/ (skill)
sys.path.insert(0, ROOT)
import bpy  # noqa
from worldforge import bake, light, moods  # noqa

argv = sys.argv[sys.argv.index("--") + 1:]
mood = None
if "--mood" in argv:
    i = argv.index("--mood"); mood = argv[i + 1]; del argv[i:i + 2]
opt = {"--size": 4096, "--spp": 32, "--exposure": None, "--out-size": 0, "--contrast": None, "--sat": None}
for k in list(opt):
    if k in argv:
        i = argv.index(k); opt[k] = (float if opt[k] is None else type(opt[k]))(argv[i + 1]); del argv[i:i + 2]
room, out_root = argv[0], os.path.abspath(argv[1])
wid = room if mood in (None, "day") else f"{room}_{mood}"
out = os.path.join(out_root, wid)
work = os.path.join(out_root, "_work_" + wid)
for d in (out, work):
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
info = moods.apply(importlib.import_module(f"worldforge.rooms.{room}").build(os.path.join(work, "tex")), mood)
light.setup(info, opt["--spp"])
objs = bake.prepare(info)
bake.lightmap_uv(objs)
img, raw = bake.bake(objs, opt["--size"], opt["--spp"], work)
dn = bake.denoise(raw, opt["--size"])
tone = {"exposure": -0.2, "contrast": 1.1, "sat": 1.12, **info.get("tone", {})}     # room file may set its own tone
for k in ("exposure", "contrast", "sat"):
    if opt["--" + k] is not None:
        tone[k] = opt["--" + k]
auto = None if opt["--exposure"] is not None else (info.get("lightmap_med") or moods.MOODS.get(info.get("mood", "day"), {}).get("lightmap_med"))
jpg = bake.tonemap(dn, os.path.join(work, "lightmap.jpg"), tone["exposure"], tone["contrast"], tone["sat"], opt["--out-size"] or None, target_med=auto)
tone["exposure"] = round(bake.tonemap.used, 3)     # the clip guard may have darkened it
info["tone"] = tone
bpy.context.window.scene = bpy.data.scenes["Scene"] if bpy.context.window else None
bake.export(objs, jpg, out, info)
print("WORLD_OK", out)
