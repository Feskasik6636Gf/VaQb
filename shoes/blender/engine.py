"""Мини-движок: сцена, материалы, обводка, картонные 2D-человечки с ригом, камера по сплайну.
Blender 5.x, без интерфейса. Единицы — метры, Z вверх."""
import bpy, math, os, json
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
PNG = os.path.join(HERE, '..', 'assets', 'png')
INK = (0.04, 0.022, 0.03, 1)
FPS = 30
PX = 0.0030          # метров на пиксель текстуры персонажа

# ---------- сцена ----------
def reset():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.materials): bpy.data.materials.remove(m)
    _mc.clear()
    global _ink; _ink = None

def setup(w=1920, h=1080, samples=8, fps=FPS):
    s = bpy.context.scene
    s.render.engine = 'BLENDER_EEVEE'
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.render.fps = fps
    s.eevee.taa_render_samples = samples
    s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'
    s.render.image_settings.file_format = 'PNG'
    return s

def world(top=(0.55, 0.75, 0.95), bottom=(0.9, 0.92, 0.95), strength=1.0):
    w = bpy.data.worlds.get('W') or bpy.data.worlds.new('W')
    bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground')
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], ramp.inputs[0])
    ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[0].color = (*bottom, 1); ramp.color_ramp.elements[1].color = (*top, 1)
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs[0])

def sun(rot=(0.9, 0.2, 0.6), energy=3.5, color=(1, 0.96, 0.9), soft=0.02):
    d = bpy.data.lights.new('sun', 'SUN'); d.energy = energy; d.color = color; d.angle = soft
    o = bpy.data.objects.new('sun', d); bpy.context.scene.collection.objects.link(o); o.rotation_euler = rot
    return o

def point(loc, energy=300, color=(1, .8, .5), r=0.1):
    d = bpy.data.lights.new('pt', 'POINT'); d.energy = energy; d.color = color; d.shadow_soft_size = r
    o = bpy.data.objects.new('pt', d); bpy.context.scene.collection.objects.link(o); o.location = loc
    return o

# ---------- материалы ----------
_mc = {}
def mat(color, rough=0.9, emit=0.0):
    k = (tuple(round(c, 3) for c in color[:3]), rough, emit)
    if k in _mc and _mc[k].name in bpy.data.materials: return _mc[k]
    m = bpy.data.materials.new('m'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color[:3], 1); b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*color[:3], 1); b.inputs['Emission Strength'].default_value = emit
    _mc[k] = m; return m

_ink = None
def ink_mat():
    global _ink
    if _ink and _ink.name in bpy.data.materials: return _ink
    m = bpy.data.materials.new('ink'); m.use_nodes = True; m.use_backface_culling = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = INK
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0])
    _ink = m; return m

def outline(o, t=0.03):
    """обводка инвертированной оболочкой (дешёвая, без Freestyle)"""
    if o.type != 'MESH': return o
    o.data.materials.append(ink_mat())
    idx = len(o.data.materials) - 1
    md = o.modifiers.new('ol', 'SOLIDIFY'); md.thickness = -t; md.offset = 1
    md.use_flip_normals = True; md.material_offset = idx; md.use_rim = False
    return o

def _link(o):
    bpy.context.scene.collection.objects.link(o); return o

def box(loc, size, color, rot=(0, 0, 0), ol=0.03, rough=0.9, emit=0.0):
    me = bpy.data.meshes.new('b')
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz), (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me.from_pydata(v, [], f); me.update()
    o = bpy.data.objects.new('box', me); _link(o); o.location = loc; o.rotation_euler = rot
    me.materials.append(mat(color, rough, emit))
    if ol: outline(o, ol)
    return o

def cyl(loc, r, h, color, rot=(0, 0, 0), seg=20, ol=0.03, top_r=None):
    me = bpy.data.meshes.new('c'); verts = []; faces = []
    tr = r if top_r is None else top_r
    for i in range(seg):
        a = i / seg * 6.2832
        verts.append((r * math.cos(a), r * math.sin(a), -h / 2)); verts.append((tr * math.cos(a), tr * math.sin(a), h / 2))
    for i in range(seg):
        j = (i + 1) % seg; faces.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    faces.append(tuple(2 * i for i in reversed(range(seg)))); faces.append(tuple(2 * i + 1 for i in range(seg)))
    me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new('cyl', me); _link(o); o.location = loc; o.rotation_euler = rot
    me.materials.append(mat(color))
    if ol: outline(o, ol)
    return o

def sphere(loc, r, color, ol=0.03, sq=(1, 1, 1), seg=16):
    me = bpy.data.meshes.new('s'); verts = []; faces = []
    rings = seg // 2
    for i in range(1, rings):
        a = math.pi * i / rings
        for j in range(seg):
            b = 6.2832 * j / seg
            verts.append((r * sq[0] * math.sin(a) * math.cos(b), r * sq[1] * math.sin(a) * math.sin(b), r * sq[2] * math.cos(a)))
    verts.append((0, 0, r * sq[2])); verts.append((0, 0, -r * sq[2])); t = len(verts) - 2; bt = t + 1
    for i in range(rings - 2):
        for j in range(seg):
            k = (j + 1) % seg; faces.append((i * seg + j, (i + 1) * seg + j, (i + 1) * seg + k, i * seg + k))
    for j in range(seg):
        k = (j + 1) % seg; faces.append((t, k, j)); faces.append((bt, (rings - 2) * seg + j, (rings - 2) * seg + k))
    me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('sph', me); _link(o); o.location = loc; me.materials.append(mat(color))
    if ol: outline(o, ol)
    return o

def plane(loc, size, color, rot=(0, 0, 0), ol=0, emit=0.0):
    return box(loc, (size[0], size[1], 0.02), color, rot, ol, emit=emit)

# ---------- картинки и надписи ----------
def img_mat(path, tint=(1, 1, 1), emit=1.0):
    m = bpy.data.materials.new('img'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True); t.interpolation = 'Linear'
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mx.inputs[0].default_value = 1.0; mx.inputs[7].default_value = (*tint, 1)
    nt.links.new(t.outputs['Color'], mx.inputs[6])
    em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(mx.outputs[2], em.inputs['Color']); em.inputs['Strength'].default_value = emit
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); ms = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(t.outputs['Alpha'], ms.inputs[0]); nt.links.new(tr.outputs[0], ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(ms.outputs[0], o.inputs[0])
    m.surface_render_method = 'BLENDED'; m.use_backface_culling = False
    return m

def card(path, w, h, pivot=(0.5, 0.5), tint=(1, 1, 1), parent=None, name='card'):
    """плоскость в XZ (нормаль -Y), pivot в долях (0..1, 0 — низ)"""
    me = bpy.data.meshes.new(name)
    x0, x1 = -pivot[0] * w, (1 - pivot[0]) * w; z0, z1 = -pivot[1] * h, (1 - pivot[1]) * h
    me.from_pydata([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='UVMap')
    for i, u in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = u
    me.update()
    o = bpy.data.objects.new(name, me); _link(o); me.materials.append(img_mat(path, tint))
    o.visible_shadow = False
    if parent: o.parent = parent
    return o

def sign(text, loc, w, h, bg=(1, 1, 1), fg=(0.05, 0.03, 0.04), rot=(0, 0, 0), parent=None):
    """табличка с надписью, нарисованная PIL на PNG"""
    from PIL import Image, ImageDraw, ImageFont
    key = (text, w, h, bg, fg)
    p = os.path.join(HERE, '..', 'out', 'tex'); os.makedirs(p, exist_ok=True)
    import hashlib
    fn = os.path.join(p, 'sg_' + hashlib.md5(repr(key).encode()).hexdigest()[:10] + '.png')
    if not os.path.exists(fn):
        W, H = int(w * 400), int(h * 400)
        im = Image.new('RGBA', (W, H), (*[int(c * 255) for c in bg], 255)); d = ImageDraw.Draw(im)
        fs = int(H * 0.7)
        while True:
            f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', fs)
            bb = d.textbbox((0, 0), text, font=f)
            if bb[2] - bb[0] < W * 0.9 and bb[3] - bb[1] < H * 0.8: break
            fs -= 4
        d.text(((W - bb[2] - bb[0]) / 2, (H - bb[3] - bb[1]) / 2), text, font=f, fill=(*[int(c * 255) for c in fg], 255))
        d.rectangle([0, 0, W - 1, H - 1], outline=(46, 28, 44, 255), width=10)
        im.save(fn)
    o = card(fn, w, h, parent=parent, name='sign'); o.location = loc; o.rotation_euler = rot
    return o

# ---------- keyframes (Blender 5: слои action) ----------
def fcurves_of(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    out = []
    for l in ad.action.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out

def set_interp(o, kind='LINEAR'):
    for fc in fcurves_of(o):
        for kp in fc.keyframe_points: kp.interpolation = kind

# ---------- персонажи ----------
EMOS = ['neutral', 'smile', 'shock', 'pain', 'smug', 'angry', 'sad', 'determined', 'laugh', 'blank']
_mp = os.path.join(PNG, 'meta.json')
META = json.load(open(_mp)) if os.path.exists(_mp) else {}

class Char:
    """Картонный человечек: корень на земле, лицом к камере (TRACK_TO), суставы вращаются вокруг оси взгляда."""
    def __init__(self, name, cam, loc=(0, 0, 0), tint=(1, 1, 1), scale=None, heavy=False):
        from PIL import Image
        self.name = name; self.cam = cam
        sc = (scale or 1.0) * META.get(name, {}).get('size', 1.0)
        self.heavy = heavy
        P = lambda f: os.path.join(PNG, name, f + '.png')
        E = bpy.data.objects.new(name + '_root', None); _link(E); E.location = loc; self.root = E
        c = E.constraints.new('TRACK_TO'); c.target = cam; c.track_axis = 'TRACK_NEGATIVE_Y'; c.up_axis = 'UP_Z'
        E.scale = (sc, sc, sc)
        K = PX
        def J(nm, parent, pos):
            j = bpy.data.objects.new(f'{name}_{nm}', None); _link(j); j.parent = parent; j.location = (pos[0] * K, 0, pos[1] * K); return j
        self.pelvis = J('pelvis', E, (0, 225))
        self.torsoj = J('torso', self.pelvis, (0, 0))
        self.neck = J('neck', self.torsoj, (0, 235))
        self.sh = [J('shL', self.torsoj, (-72, 215)), J('shR', self.torsoj, (72, 215))]
        self.el = [J('elL', self.sh[0], (0, -95)), J('elR', self.sh[1], (0, -95))]
        self.hp = [J('hpL', self.pelvis, (-34, 0)), J('hpR', self.pelvis, (34, 0))]
        self.kn = [J('knL', self.hp[0], (0, -105)), J('knR', self.hp[1], (0, -105))]
        def sz(f): return Image.open(P(f)).size
        def C(f, parent, z, pivot=None, dz=0):
            w, h = sz(f); pv = pivot or (0.5, 1 - 8 / h)
            o = card(P(f), w * K, h * K, pv, tint, parent, name=name + '_' + f); o.location = (0, -z * 0.004, dz * K); return o
        ll = 'lleg_heavy' if heavy and os.path.exists(P('lleg_heavy')) else 'lleg'
        for i, z in ((0, 1), (1, 5)):
            C('uleg', self.hp[i], z); C(ll, self.kn[i], z + 0.2)
        for i, z in ((0, 2), (1, 7)):
            C('uarm', self.sh[i], z); C('farm', self.el[i], z + 0.2); C('hand', self.el[i], z + 0.3, (0.5, 0.5), dz=-92)
        C('torso', self.torsoj, 3, (0.5, 0.5), dz=105)
        self.heads = {}
        for e in EMOS:
            o = C('head_' + e, self.neck, 6, (0.5, 0.5), dz=80)
            o.hide_render = o.hide_viewport = True; self.heads[e] = o
        self.emo(0, 'neutral')

    def at(self, t, x=None, y=None, z=None):
        f = round(t * FPS); r = self.root
        if x is not None: r.location.x = x
        if y is not None: r.location.y = y
        if z is not None: r.location.z = z
        r.keyframe_insert('location', frame=f)

    def pose(self, t, **a):
        """углы суставов (рад): torso neck shL shR elL elR hpL hpR knL knR; rise — подъём таза (м)"""
        f = round(t * FPS)
        for k, v in a.items():
            if k == 'rise':
                self.pelvis.location.z = 225 * PX + v; self.pelvis.keyframe_insert('location', index=2, frame=f); continue
            j = {'torso': self.torsoj, 'neck': self.neck, 'shL': self.sh[0], 'shR': self.sh[1], 'elL': self.el[0], 'elR': self.el[1],
                 'hpL': self.hp[0], 'hpR': self.hp[1], 'knL': self.kn[0], 'knR': self.kn[1]}[k]
            j.rotation_euler[1] = v; j.keyframe_insert('rotation_euler', index=1, frame=f)

    def emo(self, t, e):
        f = round(t * FPS)
        for k, o in self.heads.items():
            on = (k == e)
            o.hide_render = not on; o.hide_viewport = not on
            o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)

    def finish(self):
        for o in [self.root, self.pelvis, self.torsoj, self.neck] + self.sh + self.el + self.hp + self.kn: set_interp(o, 'BEZIER')
        for o in self.heads.values(): set_interp(o, 'CONSTANT')

    # --- готовые действия ---
    def stand(self, t, **kw):
        base = dict(torso=0, neck=0, shL=0.06, shR=-0.06, elL=0.1, elR=-0.1, hpL=0, hpR=0, knL=0, knR=0, rise=0)
        base.update(kw); self.pose(t, **base)

    def idle(self, t0, t1, amp=0.03):
        t = t0; i = 0
        while t <= t1 + 1e-6:
            s = math.sin(i * 1.7) * amp
            self.stand(t, torso=s * 0.5, neck=-s, shL=0.08 + s, shR=-0.08 - s)
            t += 0.5; i += 1

    def walk(self, t0, t1, p0, p1, speed=1.0, lean=0.0, stomp=False):
        n = max(2, int((t1 - t0) / (0.28 / speed)))
        a = 0.55 * (0.5 if self.heavy else 1.0)
        for i in range(n + 1):
            u = i / n; t = t0 + (t1 - t0) * u; sg = 1 if i % 2 == 0 else -1
            self.pose(t, hpL=sg * a, hpR=-sg * a, knL=max(0, -sg) * 0.7, knR=max(0, sg) * 0.7, shL=-sg * a * 0.8, shR=sg * a * 0.8,
                      elL=0.3, elR=0.3, torso=lean, rise=(0.02 if i % 2 else -0.015) + (-0.03 if stomp else 0))
            self.at(t, p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, 0)

    def run(self, t0, t1, p0, p1, lean=0.25):
        n = max(2, int((t1 - t0) / 0.17))
        for i in range(n + 1):
            u = i / n; t = t0 + (t1 - t0) * u; sg = 1 if i % 2 == 0 else -1
            self.pose(t, hpL=sg * 1.0, hpR=-sg * 1.0, knL=max(0, -sg) * 1.5, knR=max(0, sg) * 1.5, shL=-sg * 1.1, shR=sg * 1.1,
                      elL=1.3, elR=1.3, torso=lean, neck=-lean * .6, rise=0.05 if i % 2 else -0.02)
            self.at(t, p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, 0)

# ---------- камера ----------
def pchip(xs, ys):
    """монотонный кубический сплайн (Fritsch–Carlson)"""
    n = len(xs); h = [xs[i + 1] - xs[i] for i in range(n - 1)]; d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    if n == 2: m = [d[0], d[0]]
    else:
        m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, n - 1)] + [d[-1]]
    def f(x):
        x = min(max(x, xs[0]), xs[-1]); i = n - 2
        for k in range(n - 1):
            if x <= xs[k + 1]: i = k; break
        t = (x - xs[i]) / h[i]; t2 = t * t; t3 = t2 * t
        return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h[i] * m[i] + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h[i] * m[i + 1]
    return f

def make_camera(fov=40):
    cd = bpy.data.cameras.new('cam'); cd.angle = math.radians(fov); cd.clip_start = 0.05; cd.clip_end = 800
    co = bpy.data.objects.new('cam', cd); _link(co); bpy.context.scene.camera = co
    return co

def camera_path(cam, keys, dur, shake=0.0):
    """keys: [(t, (x,y,z) позиция, (x,y,z) цель, fov°)], t в сек от начала плана"""
    ts = [k[0] for k in keys]
    fp = [pchip(ts, [k[1][i] for k in keys]) for i in range(3)]
    ft = [pchip(ts, [k[2][i] for k in keys]) for i in range(3)]
    ff = pchip(ts, [k[3] for k in keys])
    for f in range(int(dur * FPS) + 1):
        t = f / FPS
        p = Vector([fp[i](t) for i in range(3)]); tg = Vector([ft[i](t) for i in range(3)])
        if shake: p += Vector((math.sin(f * 1.3) * shake, math.sin(f * 0.9 + 1) * shake, math.cos(f * 1.1) * shake))
        q = (tg - p).to_track_quat('-Z', 'Y')
        cam.location = p; cam.rotation_euler = q.to_euler(); cam.data.lens = 18.0 / math.tan(math.radians(ff(t)) / 2)
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cam.data.keyframe_insert('lens', frame=f)
    set_interp(cam, 'LINEAR'); set_interp(cam.data, 'LINEAR')

def anim_range(dur):
    s = bpy.context.scene; s.frame_start = 0; s.frame_end = int(dur * FPS)
