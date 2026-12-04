"""Camera render of a worldforge location (look check before baking).
  blender -b --factory-startup -P cli/world_preview.py -- classroom out.png [samples] [x,y,z lx,ly,lz fov | auto front|corner] [--mood night]"""
import importlib
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
while not os.path.exists(os.path.join(ROOT, "worldforge", "__init__.py")) and os.path.dirname(ROOT) != ROOT:
    ROOT = os.path.dirname(ROOT)       # works from cli/ (repo) and from worldforge/cli/ (skill)
sys.path.insert(0, ROOT)
import bpy  # noqa
from worldforge import light, moods  # noqa

argv = sys.argv[sys.argv.index("--") + 1:]
mood = None
if "--mood" in argv:
    i = argv.index("--mood"); mood = argv[i + 1]; del argv[i:i + 2]
room, out = argv[0], os.path.abspath(argv[1])
spp = int(argv[2]) if len(argv) > 2 else 64
room_mod = importlib.import_module(f"worldforge.rooms.{room}")
info = moods.apply(room_mod.build(os.path.join(os.path.dirname(out), "tex_" + room)), mood)
from worldforge import kit as K  # noqa
K.stamp_object_coords([o for o in bpy.context.scene.objects if o.type == 'MESH'])
light.setup(info, spp)
sc = bpy.context.scene
sc.cycles.use_denoising = True
if len(argv) > 3 and argv[3] != "auto":
    pos = [float(v) for v in argv[3].split(",")]; look = [float(v) for v in argv[4].split(",")]; fov = float(argv[5])
else:   # automatic: "front" (from the viewer's side into the room) or "corner"
    x0, _, z0, x1, _, z1 = info["bounds"]
    cx = (x0 + x1) / 2
    if (argv[4] if len(argv) > 4 else "front") == "corner":
        pos, look, fov = [x1 - 0.7, 2.3, z1 - 0.7], [x0 + (x1 - x0) * 0.3, 0.9, z0 + (z1 - z0) * 0.3], 50
    else:
        pos, look, fov = [cx, 1.7, z1 - 0.6], [cx, 1.1, z0], 50
light.camera(pos, look, fov)
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("PREVIEW_OK", out)
