"""Re-tone a baked location without re-baking (brightness/contrast of the light atlas).
  blender -b --factory-startup -P cli/retone_world.py -- OUT_ROOT classroom [--exposure 0.3] [--contrast 1.05] [--sat 1.05] [--out-size 4096]"""
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
while not os.path.exists(os.path.join(ROOT, "worldforge", "__init__.py")) and os.path.dirname(ROOT) != ROOT:
    ROOT = os.path.dirname(ROOT)       # works from cli/ (repo) and from worldforge/cli/ (skill)
sys.path.insert(0, ROOT)
from worldforge import bake  # noqa

argv = sys.argv[sys.argv.index("--") + 1:]
opt = {"--exposure": 0.0, "--contrast": 1.0, "--sat": 1.0, "--out-size": 0}
for k in list(opt):
    if k in argv:
        i = argv.index(k); opt[k] = type(opt[k])(argv[i + 1]); del argv[i:i + 2]
root, room = os.path.abspath(argv[0]), argv[1]
dn = os.path.join(root, "_work_" + room, "lightmap_dn.exr")
bake.tonemap(dn, os.path.join(root, room, "lightmap.jpg"), opt["--exposure"], opt["--contrast"], opt["--sat"], opt["--out-size"] or None)
wj = os.path.join(root, room, "world.json")      # remember the tone with the location
if os.path.exists(wj):
    import json
    info = json.load(open(wj))
    info["tone"] = {"exposure": round(bake.tonemap.used, 3), "contrast": opt["--contrast"], "sat": opt["--sat"]}
    json.dump(info, open(wj, "w"), indent=1)
print("RETONE_OK")
