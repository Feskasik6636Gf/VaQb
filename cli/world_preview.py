"""Camera render of a worldforge location (look check before baking).
  blender -b --factory-startup -P cli/world_preview.py -- classroom out.png [samples] [x,y,z lx,ly,lz fov]"""
import importlib
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import bpy  # noqa
from worldforge import light  # noqa

argv = sys.argv[sys.argv.index("--") + 1:]
room, out = argv[0], os.path.abspath(argv[1])
spp = int(argv[2]) if len(argv) > 2 else 64
room_mod = importlib.import_module(f"worldforge.rooms.{room}")
info = room_mod.build(os.path.join(os.path.dirname(out), "tex_" + room))
from worldforge import kit as K  # noqa
K.stamp_object_coords([o for o in bpy.context.scene.objects if o.type == 'MESH'])
light.setup(info, spp)
sc = bpy.context.scene
sc.cycles.use_denoising = True
if len(argv) > 3:
    pos = [float(v) for v in argv[3].split(",")]; look = [float(v) for v in argv[4].split(",")]; fov = float(argv[5])
else:
    pos, look, fov = [4.2, 2.6, 2.6], [-0.8, 0.9, -4], 46
light.camera(pos, look, fov)
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("PREVIEW_OK", out)
