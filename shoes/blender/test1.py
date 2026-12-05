import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import engine as E
E.reset(); E.setup(960, 540, 8); E.world(); E.sun((0.9, 0.3, 0.5), 3.5)
cam = E.make_camera(40)
E.plane((0, 8, 0), (80, 60), (0.45, 0.7, 0.3))                       # газон
E.box((0, 14, 3), (14, 6, 6), (0.85, 0.5, 0.35))                     # школа
E.box((0, 11, 1.2), (3, 0.2, 2.4), (0.3, 0.2, 0.15))
E.box((-6, 11, 0.025), (24, 4, 0.06), (0.6, 0.6, 0.62))              # дорожка
E.box((9, 7, 0.5), (8, 12, 1.0), (0.65, 0.65, 0.68), rot=(0, 0, 0))
h = E.Char('hero', cam, (0, 4, 0), heavy=True); t = E.Char('tyler', cam, (1.5, 4.2, 0))
h.stand(0); h.stand(1.0); t.stand(0, torso=-0.2, shL=-1.2, shR=-1.2); t.stand(1.0)
h.emo(0, 'determined'); t.emo(0, 'smug'); t.emo(0.6, 'pain')
h.finish(); t.finish()
E.camera_path(cam, [(0, (3, -3, 1.4), (0.3, 4, 1.0), 40), (1.0, (2.2, -2.5, 1.2), (0.5, 4, 1.0), 40)], 1.0)
E.anim_range(1.0)
sc = bpy.context.scene; sc.frame_set(int(sys.argv[-1]))
sc.render.filepath = '/tmp/claude-0/s/604711026336/scratchpad/test1.png'
import time; t0 = time.time(); bpy.ops.render.render(write_still=True); open('/tmp/claude-0/s/604711026336/scratchpad/t.log', 'w').write(str(time.time() - t0))
