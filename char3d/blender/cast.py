import bpy, bmesh, math, sys
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
OUT=argv[0] if argv else 'out.png'; NIGHT='night' in argv; ROT=next((float(a[4:]) for a in argv if a.startswith('rot=')),0)
SAMPLES=next((int(a[2:]) for a in argv if a.startswith('s=')),24)
CAMMODE=next((a[4:] for a in argv if a.startswith('cam=')),'wide')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def hexc(h): return tuple(((h>>s)&255)/255 for s in (16,8,0))+(1,)
def lin(c): return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c[:3])+(1,)
_m={}
def mat(h,rough=.9):
    if h in _m: return _m[h]
    m=bpy.data.materials.new(str(h));m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(hexc(h));b.inputs['Roughness'].default_value=rough
    for n in ('Specular IOR Level',):
        if n in b.inputs:b.inputs[n].default_value=.1
    _m[h]=m;return m
def finish(o,h,smooth=True,parent=None):
    o.data.materials.append(mat(h))
    if smooth:
        for p in o.data.polygons:p.use_smooth=True
    if parent:o.parent=parent
    return o
def sphere(loc,scale,h,parent=None,seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=1,location=loc);o=bpy.context.object;o.scale=scale;return finish(o,h,parent=parent)
def capsule(loc,r,length,h,parent=None,sx=1,sy=1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=r,location=loc);o=bpy.context.object
    me=o.data
    for v in me.vertices:
        v.co.z+= (length/2 if v.co.z>0 else -length/2)
        v.co.x*=sx;v.co.y*=sy
    return finish(o,h,parent=parent)
def cap_partial(loc,scale,h,zmin,parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=1,location=loc);o=bpy.context.object;o.scale=scale
    bm=bmesh.new();bm.from_mesh(o.data)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<zmin],context='VERTS')
    be=[e for e in bm.edges if e.is_boundary]
    if be:bmesh.ops.contextual_create(bm,geom=be)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    return finish(o,h,parent=parent)
def arc(center,r,a0,a1,th,parent,plane='xz',col=0x1b2347):
    pts=[(center[0]+r*math.cos(math.radians(a0+(a1-a0)*i/12)),center[1],center[2]+r*math.sin(math.radians(a0+(a1-a0)*i/12))) for i in range(13)]
    cu=bpy.data.curves.new('a','CURVE');cu.dimensions='3D';cu.bevel_depth=th;cu.bevel_resolution=2
    sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
    for p,c in zip(sp.points,pts):p.co=(c[0],c[1],c[2],1)
    o=bpy.data.objects.new('a',cu);sc.collection.objects.link(o);o.data.materials.append(mat(col));o.parent=parent;NOINK.append(o);return o
NOINK=[]
# ---- персонаж ----
HY=-.295  # лицо смотрит в -Y
def face_y(x,z):
    a,b,c=.30,.29,.32
    return -b*math.sqrt(max(0,1-(x/a)**2-(z/c)**2))-.003
def fs(*a,**k):
    o=sphere(*a,**k);NOINK.append(o);return o
def make(o,px,py,rz):
    G=bpy.data.objects.new('char',None);sc.collection.objects.link(G);G.location=(px,py,0);G.rotation_euler=(0,0,math.radians(rz)+math.radians(ROT))
    skin=o.get('skin',0xf6eee2);top=o['top'];pants=o['pants'];hair=o.get('hair',0x4a3340)
    for s in (-1,1):
        capsule((s*.1,0,.45),.065,.56,pants,G)
        sphere((s*.1,-.05,.075),(.1,.15,.075),o.get('shoe',0xf4f1ec),G)
    capsule((0,0,1.12),.21,.2,top,G,sx=1.05,sy=.85)
    capsule((0,0,1.58),.045,.06,skin,G)
    for s in (-1,1):
        arm=bpy.data.objects.new('arm',None);arm.parent=G;arm.location=(s*.255,0,1.36);sc.collection.objects.link(arm)
        capsule((0,0,-.17),.07,.26,top,arm);sphere((0,0,-.4),(.065,.06,.065),skin,arm)
        arm.rotation_euler=(0,math.radians(-s*8),0)
        if o.get('wave') and s>0:arm.rotation_euler=(0,math.radians(150),0)
    H=bpy.data.objects.new('head',None);H.parent=G;H.location=(0,0,1.8);H.scale=(1.14,1.14,1.14);sc.collection.objects.link(H)
    sphere((0,0,0),(.30,.29,.32),skin,H,seg=64)
    mood=o.get('mood','calm');INK=0x1b2347
    for s in (-1,1):
        x=s*.095;z=-.005;y=face_y(x,z)
        if mood in('shock','angry','sad'):
            fs((x,y+.004,z),(.045,.012,.055),0xffffff,H);fs((x,y-.002,z),(.022,.008,.026),o.get('iris',0x3a2a4a),H)
        else:
            arc((x,y,z+(.02 if mood=='joy' else 0)),.04,180 if mood!='joy' else 0,360 if mood!='joy' else 180,.007,H)
        by=face_y(x,.085);b=arc((x,by,.085),.035,20+(s*(-15 if mood=='angry' else 15 if mood=='sad' else 0)),160+(s*(-15 if mood=='angry' else 15 if mood=='sad' else 0)),.006,H)
    if mood in('joy','shock'):fs((0,face_y(0,-.1),-.1),(.03,.01,.04 if mood=='shock' else .03),0xa02a3a,H)
    elif mood=='sad':arc((0,face_y(0,-.11),-.11),.035,20,160,.007,H)
    else:arc((0,face_y(0,-.085),-.085),.035,200,340,.007,H)
    hs=o.get('hs','messy')
    if hs=='beanie':
        sphere((0,.02,0),(.31,.30,.325),hair,H)
        d=cap_partial((0,.01,.03),(.325,.32,.33),o['beanie'],0.0,H);d.rotation_euler=(math.radians(-10),0,0)
    else:
        cp=cap_partial((0,.03,.025),(.325,.32,.36),hair,-.02 if hs!='bald' else .17,H);cp.rotation_euler=(math.radians(-16),0,0)
        if hs=='bun':
            sphere((.0,.0,.37),(.09,.09,.09),hair,H)
            for s in (-1,1):sphere((s*.3,.01,-.05),(.07,.07,.1),hair,H)
        if hs=='bob':
            for s in (-1,1):sphere((s*.3,.0,-.04),(.07,.08,.14),hair,H)
    return G
CAST=[dict(top=0xe3363e,pants=0x2f2a30,hair=0x7a4424,hs='messy',mood='joy',shoe=0xe3363e,wave=('wave' in argv)),
 dict(top=0xf0d8e8,pants=0x3a3f5c,hair=0xb24a24,hs='bun',mood='calm',shoe=0xffffff),
 dict(top=0x5a6a86,pants=0x2e3340,hair=0xb9b9bd,hs='bald',mood='angry',shoe=0x6a4a32),
 dict(top=0x8a5ac8,pants=0xf1ece4,hair=0xe8b24a,hs='bob',mood='shock',shoe=0xc8b8f0),
 dict(top=0x2f9a7a,pants=0x3a3a48,hair=0x2b2230,hs='beanie',beanie=0x3a78d8,mood='sad',shoe=0xffffff)]
rots=[28,-14,6,-12,-32]
for i,c in enumerate(CAST):make(c,-2.6+i*1.4,(i%2)*.4,rots[i])
# ---- комната ----
Cc=dict(wall=0x4a5aa0,floor=0x6a5a7a,wood=0x8a6a7a,rug=0x2a6a8a) if NIGHT else dict(wall=0xeed9b8,floor=0xe0b68a,wood=0xc98f5a,rug=0x6aa89a)
def box(loc,size,h):
    bpy.ops.mesh.primitive_cube_add(location=loc);o=bpy.context.object;o.scale=(size[0]/2,size[1]/2,size[2]/2);return finish(o,h,smooth=False)
box((0,0,-.1),(24,16,.2),Cc['floor']);box((0,3.6,2.5),(24,.2,5),Cc['wall']);box((-8.5,0,2.5),(.2,16,5),Cc['wall']);box((0,.3,.015),(6,2.6,.03),Cc['rug'])
box((2.6,3.45,2.4),(2.4,.08,1.8),0x2a3a7a if NIGHT else 0xbfe3f5);box((2.6,3.4,2.4),(2.4,.12,.08),Cc['wood']);box((2.6,3.4,2.4),(.08,.12,1.8),Cc['wood'])
box((-3,3.4,2.5),(2.2,.4,.09),Cc['wood'])
for i,hc in enumerate([0xe86a5a,0x5a8ae8,0xf0c04a,0x6ab88a,0xa87ad8,0xe88a5a]):box((-3.8+i*.25,3.4,2.8+i%2*.06),(.18,.26,.5+i%2*.12),hc)
coll=bpy.data.collections.new('NoInk');sc.collection.children.link(coll)
for o in NOINK:
    for c in list(o.users_collection):c.objects.unlink(o)
    coll.objects.link(o)
# ---- свет ----
def light(kind,loc,energy,color,size=3):
    ld=bpy.data.lights.new('l',kind);ld.energy=energy;ld.color=color[:3]
    if kind=='AREA':ld.size=size
    o=bpy.data.objects.new('l',ld);o.location=loc;sc.collection.objects.link(o);return o
sun=bpy.data.lights.new('sun','SUN');sun.energy=1.7 if not NIGHT else 1.0;sun.color=(0.55,0.65,1) if NIGHT else (1,.94,.84);sun.angle=.1
so=bpy.data.objects.new('sun',sun);so.rotation_euler=(math.radians(50),0,math.radians(-30));sc.collection.objects.link(so)
if NIGHT:
    light('POINT',(4,-1.5,2.2),500,(1,.35,.65));light('POINT',(-4,-1.5,2.2),500,(.35,.85,1))
w=bpy.data.worlds.new('w');w.use_nodes=True;sc.world=w;bg=w.node_tree.nodes['Background']
bg.inputs['Color'].default_value=lin(hexc(0x1a2250)) if NIGHT else lin(hexc(0xfff0d8));bg.inputs['Strength'].default_value=.6 if NIGHT else .9
# ---- камера ----
cam=bpy.data.cameras.new('c');cam.lens=36;co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
if CAMMODE=='side':co.location=(.6,-8.2,2.0);look=Vector((.6,0,1.1))
else:co.location=(.6,-9,2.4);look=Vector((.6,0,1.15))
co.rotation_euler=(look-co.location).to_track_quat('-Z','Y').to_euler()
# ---- рендер + контур ----
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=SAMPLES;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3
sc.render.resolution_x=1600;sc.render.resolution_y=900;sc.render.filepath=OUT
sc.view_settings.view_transform='Standard'
sc.render.use_freestyle=True;sc.render.line_thickness=2.6
vl=sc.view_layers[0];vl.use_freestyle=True;ls=vl.freestyle_settings.linesets.new('ink');ls.select_silhouette=True;ls.select_border=True;ls.select_crease=False;ls.select_by_collection=True;ls.collection=coll;ls.collection_negation='EXCLUSIVE'
st=ls.linestyle;st.color=lin(hexc(0x1b2347))[:3];st.thickness=2.6
bpy.ops.render.render(write_still=True)
print('done',OUT)
