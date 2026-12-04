"""Build + bake a worldforge location into a web pack (model.glb + world.json) for the what-if-world skill.
  blender -b --factory-startup -P cli/build_world.py -- classroom OUT_DIR [--size 4096] [--spp 32] [--exposure 0] [--out-size 4096]"""
import importlib
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import bpy  # noqa
from worldforge import bake, light  # noqa

argv = sys.argv[sys.argv.index("--") + 1:]
opt = {"--size": 4096, "--spp": 32, "--exposure": 0.0, "--out-size": 0, "--contrast": 1.0, "--sat": 1.0}
for k in list(opt):
    if k in argv:
        i = argv.index(k); opt[k] = type(opt[k])(argv[i + 1]); del argv[i:i + 2]
room, out_root = argv[0], os.path.abspath(argv[1])
out = os.path.join(out_root, room)
work = os.path.join(out_root, "_work_" + room)
for d in (out, work):
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
info = importlib.import_module(f"worldforge.rooms.{room}").build(os.path.join(work, "tex"))
light.setup(info, opt["--spp"])
objs = bake.prepare(info)
bake.lightmap_uv(objs)
img, raw = bake.bake(objs, opt["--size"], opt["--spp"], work)
dn = bake.denoise(raw, opt["--size"])
jpg = bake.tonemap(dn, os.path.join(work, "lightmap.jpg"), opt["--exposure"], opt["--contrast"], opt["--sat"], opt["--out-size"] or None)
bpy.context.window.scene = bpy.data.scenes["Scene"] if bpy.context.window else None
bake.export(objs, jpg, out, info)
print("WORLD_OK", out)
