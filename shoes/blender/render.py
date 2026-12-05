"""blender -b -P render.py -- <shot> <f0> <f1> <outdir> [w h samples]   (f1 включительно; -1 = до конца)"""
import bpy, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine as E, shotlib
import shots_1  # noqa
for m in ('shots_2', 'shots_3', 'shots_4', 'shots_5', 'shots_6'):
    try: __import__(m)
    except ModuleNotFoundError: pass
a = sys.argv[sys.argv.index('--') + 1:]
sid, f0, f1, out = a[0], int(a[1]), int(a[2]), a[3]
w, h, spl = (int(a[4]), int(a[5]), int(a[6])) if len(a) >= 7 else (1920, 1080, 8)
step = int(a[7]) if len(a) >= 8 else 1
info = shotlib.SHOTS[sid]; dur = info['dur']; nfr = round(dur * E.FPS)
E.reset(); E.setup(w, h, spl); cam = E.make_camera(40)
keys = info['fn'](cam, dur)
E.camera_path(cam, keys, dur); E.anim_range(dur)
sc = bpy.context.scene
if f1 < 0 or f1 >= nfr: f1 = nfr - 1
os.makedirs(out, exist_ok=True); t0 = time.time()
for f in range(f0, f1 + 1, step):
    fp = os.path.join(out, f'{sid}_{f // step:05d}.png')
    if os.path.exists(fp): continue
    sc.frame_set(f); sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
open(os.path.join(out, f'{sid}.done'), 'a').write(f'{f0}-{f1} {time.time()-t0:.0f}s\n')
