# Stylized 3D cartoon hero (Blender/bpy). Один связный меш тела (Skin+Subsurf), форма головы, система лица, слоистые волосы, toon-шейдер.
import bpy, bmesh, math, sys, random
from mathutils import Vector, Matrix
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def arg(k,d=None):
    for a in argv:
        if a.startswith(k+'='):return a.split('=',1)[1]
    return d
OUT=arg('out','/tmp/hero.png');VIEW=arg('view','front');EXPR=arg('expr','joy');SAMPLES=int(arg('s','24'));RES=int(arg('res','1000'))
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
INKC=(0.012,0.02,0.07)
def srgb(h):
    c=[((h>>s)&255)/255 for s in (16,8,0)];return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)
_M={}
def toon(h,name=None,flat=False):
    key=(h,flat)
    if key in _M:return _M[key]
    m=bpy.data.materials.new(name or f'm{h:x}');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
    N=nt.nodes;L=nt.links
    out=N.new('ShaderNodeOutputMaterial');em=N.new('ShaderNodeEmission');L.new(em.outputs[0],out.inputs[0])
    base=N.new('ShaderNodeRGB');base.outputs[0].default_value=(*srgb(h),1)
    if flat:
        L.new(base.outputs[0],em.inputs[0]);_M[key]=m;return m
    geo=N.new('ShaderNodeNewGeometry');dot=N.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT'
    ld=Vector((-.55,-.65,.75)).normalized();dot.inputs[1].default_value=ld
    L.new(geo.outputs['Normal'],dot.inputs[0])
    mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=-1;mr.inputs[2].default_value=1;L.new(dot.outputs['Value'],mr.inputs['Value'])
    cr=N.new('ShaderNodeValToRGB');cr.color_ramp.interpolation='CONSTANT';e=cr.color_ramp.elements
    e[0].position=0;e[0].color=(.60,.62,.80,1);e[1].position=.5;e[1].color=(.86,.87,.96,1)
    e2=e.new(.72);e2.color=(1,1,1,1)
    L.new(mr.outputs[0],cr.inputs[0])
    mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1
    L.new(base.outputs[0],mx.inputs[6]);L.new(cr.outputs[0],mx.inputs[7]);L.new(mx.outputs[2],em.inputs[0])
    _M[key]=m;return m
def new_obj(me,name,mats=(),parent=None):
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o)
    for m in mats:o.data.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    if parent:o.parent=parent
    return o
NOINK=[]
# ---------- ТЕЛО: один связный меш ----------
C=dict(skin=0xf7efe4,hoodie=0x2f6fe0,hoodieD=0x2457b8,pants=0x23262e,shoe=0xf5f5f7,shoeA=0x2f6fe0,hair=0xd8591a,hairL=0xf08a3a,hairD=0xa8400f,beanie=0x3a7be8,ink=0x1b2347)
def body():
    skel=[ # name: (pos,(rx,ry))
     ('pelvis',(0,0,.84),(.15,.11)),('chest',(0,0,1.16),(.19,.135)),('nb',(0,0,1.40),(.062,.062)),('nt',(0,0,1.50),(.05,.05)),
     ('shL',(-.21,0,1.34),(.095,.095)),('elL',(-.31,0,1.10),(.082,.082)),('wrL',(-.335,0,.91),(.075,.075)),('hdL',(-.345,-.01,.80),(.075,.068)),
     ('shR',(.21,0,1.34),(.095,.095)),('elR',(.31,0,1.10),(.082,.082)),('wrR',(.335,0,.91),(.075,.075)),('hdR',(.345,-.01,.80),(.075,.068)),
     ('hipL',(-.10,0,.80),(.092,.092)),('knL',(-.10,0,.46),(.066,.066)),('anL',(-.10,0,.11),(.058,.058)),
     ('hipR',(.10,0,.80),(.092,.092)),('knR',(.10,0,.46),(.066,.066)),('anR',(.10,0,.11),(.058,.058))]
    idx={n:i for i,(n,_,_) in enumerate(skel)}
    ed=[('pelvis','chest'),('chest','nb'),('nb','nt'),('nb','shL'),('shL','elL'),('elL','wrL'),('wrL','hdL'),('nb','shR'),('shR','elR'),('elR','wrR'),('wrR','hdR'),
        ('pelvis','hipL'),('hipL','knL'),('knL','anL'),('pelvis','hipR'),('hipR','knR'),('knR','anR')]
    me=bpy.data.meshes.new('sk');me.from_pydata([p for _,p,_ in skel],[(idx[a],idx[b]) for a,b in ed],[])
    o=new_obj(me,'bodyskel');bpy.context.view_layer.objects.active=o;o.select_set(True)
    bpy.ops.object.modifier_add(type='SKIN');
    for i,(n,_,r) in enumerate(skel):
        sv=me.skin_vertices[0].data[i];sv.radius=r;sv.use_root=(n=='pelvis')
    sk=o.modifiers[0];sk.use_smooth_shade=True
    ss=o.modifiers.new('ss','SUBSURF');ss.levels=2;ss.render_levels=2
    dg=bpy.context.evaluated_depsgraph_get();ne=bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    mats=[toon(C['hoodie']),toon(C['skin']),toon(C['pants'])]
    bo=new_obj(ne,'body',mats)
    for p in ne.polygons:
        c=p.center;ax=abs(c.x)
        if c.z>1.44 and ax<.085:m=1
        elif ax>.215 and c.z<.935:m=1
        elif c.z<.775:m=2
        else:m=0
        p.material_index=m
    return bo
# ---------- ГОЛОВА ----------
HC=Vector((0,0,1.80))
def head_mesh():
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=96,v_segments=60,radius=1)
    for v in bm.verts:
        x,y,z=v.co
        a,b,c=.31,.285,.335
        if z<0:  # челюсть уже и подбородок
            k=1+z*.24;x*=k;y*=1+z*.10;z*=1.04
        else:
            y*=1+z*.05
        # щёки чуть шире на уровне глаз
        w=math.exp(-((z+.1)/.45)**2)*.05;x*=1+w
        v.co=Vector((x*a,y*b,z*c))+HC
    me=bpy.data.meshes.new('head');bm.to_mesh(me);bm.free()
    return new_obj(me,'head',[toon(C['skin'])])
# ---------- ЛИЦО: система эмоций ----------
HZ=1.80
def surf(head,x,z,off=.003):
    hit,loc,n,_=head.ray_cast((x,-2,z+HZ),(0,1,0))
    return (loc+n*off) if hit else Vector((x,-.29,z+HZ))
def curve(pts,th,mat,taper=None):
    cu=bpy.data.curves.new('c','CURVE');cu.dimensions='3D';cu.bevel_depth=th;cu.bevel_resolution=3;cu.use_fill_caps=True
    sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
    for p,v in zip(sp.points,pts):p.co=(v.x,v.y,v.z,1)
    if taper:
        t=bpy.data.curves.new('t','CURVE');t.dimensions='2D';s2=t.splines.new('POLY');s2.points.add(2)
        for p,(x,y) in zip(s2.points,taper):p.co=(x,y,0,1)
        to=bpy.data.objects.new('t',t);sc.collection.objects.link(to);cu.taper_object=to;NOINK.append(to)
    o=bpy.data.objects.new('c',cu);sc.collection.objects.link(o);o.data.materials.append(mat);NOINK.append(o);return o
def arc_pts(head,cx,cz,rx,rz,a0,a1,n=14,off=.004):
    return [surf(head,cx+rx*math.cos(math.radians(a0+(a1-a0)*i/(n-1))),cz+rz*math.sin(math.radians(a0+(a1-a0)*i/(n-1))),off) for i in range(n)]
def disc(head,x,z,rx,rz,mat,off=.002,depth=.006):
    p=surf(head,x,z,off);bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1,location=p);o=bpy.context.object
    o.scale=(rx,depth,rz);o.data.materials.append(mat);
    for q in o.data.polygons:q.use_smooth=True
    NOINK.append(o);return o
EXPRS={ # eye, brow(tilt inner, raise), mouth, blush, look
 'joy':dict(eye='happy',brow=(.0,.012),mouth='open',blush=1),
 'calm':dict(eye='open',brow=(0,0),mouth='smile',blush=1),
 'sad':dict(eye='open',brow=(-.5,.012),mouth='frown',blush=0),
 'angry':dict(eye='open',brow=(.7,-.006),mouth='frown',blush=0),
 'shock':dict(eye='wide',brow=(0,.03),mouth='o',blush=0),
 'smirk':dict(eye='open',brow=(.3,.0),mouth='smirk',blush=1),
 'sleep':dict(eye='closed',brow=(0,0),mouth='smile',blush=1)}
def face(head,expr):
    E=EXPRS[expr];ink=toon(C['ink'],flat=True);white=toon(0xffffff,flat=True);iris=toon(0x4a2a1a,flat=True);dark=toon(0x0a0510,flat=True);red=toon(0xb02a3e,flat=True);pink=toon(0xf49a96,flat=True)
    ez=-.025;ex=.105
    for s in (-1,1):
        x=s*ex
        if E['eye'] in('open','wide'):
            k=1.25 if E['eye']=='wide' else 1
            disc(head,x,ez,.05*k,.062*k,white)
            disc(head,x,ez-.004,.032*k,.043*k,iris,.005);disc(head,x,ez-.004,.018*k,.026*k,dark,.007)
            disc(head,x-.01*s,ez+.012,.009,.011,white,.009)
            curve(arc_pts(head,x,ez,.052*k,.066*k,15,165,12),.0048,ink)           # верхнее веко
            curve(arc_pts(head,x,ez,.052*k,.066*k,15,-12,4),.0035,ink)
        elif E['eye']=='happy':
            curve(arc_pts(head,x,ez-.012,.05,.045,20,160,12),.006,ink)
        else:
            curve(arc_pts(head,x,ez+.02,.05,.04,200,340,12),.006,ink)
        # ресницы-акцент
        # брови
        t,r=E['brow'];bz=ez+.098+r
        p0=surf(head,s*(ex-.045),bz-t*.03*0,.004);p1=surf(head,s*ex,bz+.004,.004);p2=surf(head,s*(ex+.05),bz-t*.03*-1,.004)
        # t>0: внутренний край ниже (злость), t<0: выше (грусть)
        p0=surf(head,s*(ex-.045),bz-t*.025,.004);p2=surf(head,s*(ex+.05),bz+t*.012,.004)
        curve([p0,p1,p2],.0055,toon(0x5a2a10,flat=True),taper=[(0,.55),(.5,1),(1,.35)])
        if E['blush']:
            for k in range(3):
                q=surf(head,s*(.168+k*.011),-.1+(.0),.004);disc(head,s*(.15+k*.012),-.115-k*.004,.012,.003,pink,.0035,.003)
    # нос: маленькая тень-дуга
    curve(arc_pts(head,0,-.1,.012,.012,200,340,6),.0035,toon(0xc89a86,flat=True))
    mz=-.165
    m=E['mouth']
    if m=='open':
        pts=arc_pts(head,0,mz+.02,.052,.05,200,340,14)+[surf(head,0.0,mz+.012,.004)];p=surf(head,0,mz-.0,.003)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1,location=p);o=bpy.context.object;o.scale=(.05,.008,.042);o.data.materials.append(red)
        for q in o.data.polygons:q.use_smooth=True
        NOINK.append(o);curve(arc_pts(head,0,mz+.028,.056,.045,195,345,14),.0045,ink)
        disc(head,0,mz-.02,.022,.005,toon(0xf0707c,flat=True),.006,.004)
    elif m=='o':disc(head,0,mz-.01,.022,.032,red,.004,.006);curve(arc_pts(head,0,mz-.01,.026,.036,0,360,16),.0035,ink)
    elif m=='smile':curve(arc_pts(head,0,mz+.03,.04,.032,210,330,12),.0055,ink)
    elif m=='frown':curve(arc_pts(head,0,mz-.03,.036,.028,30,150,12),.0055,ink)
    elif m=='smirk':curve(arc_pts(head,.012,mz+.03,.04,.03,215,335,12),.0055,ink)
# ---------- ВОЛОСЫ ----------
def copy_region(head,cond,off,scale=1.0,bump=None,name='hair',mats=()):
    me=head.data.copy();me.materials.clear();bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not cond(v.co)],context='VERTS')
    bm.verts.ensure_lookup_table()
    for v in bm.verts:
        n=(v.co-HC);n.normalize();d=off+(bump(v.co) if bump else 0)
        v.co=HC+(v.co-HC)*scale+n*d
    bm.to_mesh(me);bm.free()
    o=new_obj(me,name,mats);sd=o.modifiers.new('sol','SOLIDIFY');sd.thickness=.012;sd.offset=1
    return o
def tuft(base,dirv,length,width,bend,mat,seg=7,name='tuft'):
    """острая прядь-коготь: изогнутый конус сплюснутый по толщине"""
    dirv=Vector(dirv).normalized();side=dirv.cross(Vector((0,-1,0)))
    if side.length<.01:side=Vector((1,0,0))
    side.normalize();up=side.cross(dirv).normalized()
    bm=bmesh.new();rings=[]
    for i in range(seg+1):
        t=i/seg;c=Vector(base)+dirv*length*t+bend*length*(t**2)
        w=width*(1-t)**.8*(1 if t<.98 else .02);th=w*.55
        ring=[bm.verts.new(c+side*math.cos(a)*w+up*math.sin(a)*th) for a in [k*math.tau/8 for k in range(8)]];rings.append(ring)
    for i in range(seg):
        for k in range(8):
            bm.faces.new((rings[i][k],rings[i][(k+1)%8],rings[i+1][(k+1)%8],rings[i+1][k]))
    bm.faces.new(rings[0]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
    return new_obj(me,name,[mat])
def hair_messy(head):
    hc=toon(C['hair']);hl=toon(C['hairL']);hd=toon(C['hairD'])
    hl_z=lambda p:HC.z+.075-(.14 if p.y>-.02 else 0)*0 + (-.0 if p.y<-.1 else -.05) # линия роста: спереди выше
    cap=copy_region(head,lambda p:p.z>HC.z+.17-.23*max(0,min(1,(p.y+.16)/.22)),.012,1.0,mats=[hc],name='hairCap')
    T=[]
    random.seed(4)
    # чёлка: пряди вдоль линии роста, острые концы вниз/вбок
    for i,x in enumerate([-.22,-.15,-.075,0,.075,.15,.22]):
        y=-.285+abs(x)*.62;z=HC.z+.15-abs(x)*.22
        d=(x*2.4+(.25 if abs(x)<.01 else 0),-.12,-1);T.append(tuft((x,y,z),d,.09+abs(x)*.55+random.random()*.02,.046,Vector((x*1.4+.04,-.05,0)),hd if i%2 else hc,name='bang'))
    # боковые и затылочные
    for x,y,z,d in [(-.30,-.06,HC.z+.12,(-1,0,-.8)),(.30,-.06,HC.z+.12,(1,0,-.8)),(-.28,.12,HC.z+.1,(-.8,.5,-.9)),(.28,.12,HC.z+.1,(.8,.5,-.9)),(0,.27,HC.z+.05,(0,1,-.7)),(-.16,.24,HC.z+.02,(-.5,.8,-.8)),(.16,.24,HC.z+.02,(.5,.8,-.8))]:
        T.append(tuft((x,y,z),d,.14,.05,Vector((d[0]*.1,0,-.05)),hc,name='side'))
    # блики-пряди поверх (светлее) — слой
    for x,z,d in [(-.1,HC.z+.27,(-.5,-.4,.2)),(.08,HC.z+.28,(.5,-.3,.3)),(0,HC.z+.30,(0,-.5,.2))]:
        T.append(tuft((x,-.12,z),d,.16,.04,Vector((0,-.02,-.08)),hl,name='hl'))
    return [cap]+T
def beanie(head):
    bm=toon(C['beanie']);ribs=lambda p:0
    ZC=HC.z+.195
    dome=copy_region(head,lambda p:p.z>ZC,.030,1.035,bump=ribs,mats=[bm],name='beanie')
    cuff=copy_region(head,lambda p:ZC-.095<p.z<=ZC+.001,.040,1.05,bump=lambda p:.003*math.cos(30*math.atan2(p.y,p.x)),mats=[toon(0x2f6bd8)],name='cuff')
    return [dome,cuff]
# ---------- ОДЕЖДА-ДЕТАЛИ (минимум): шнурки и карман ----------
def bsurf(o,x,z,off=.003):
    hit,loc,n,_=o.ray_cast((x,-2,z),(0,1,0))
    return (loc+n*off) if hit else Vector((x,-.2,z))
def hoodie_bits(bodyo):
    out=[]
    white=toon(0xf3f1ea,flat=True)
    for s in(-1,1):
        pts=[]
        for t in range(6):
            z=1.40-.045*t;pts.append(bsurf(bodyo,s*(.04+.012*t),z,.006))
        out.append(curve(pts,.0075,white));NOINK.remove(out[-1])
    bm_=bmesh.new();bmesh.ops.create_circle(bm_,radius=.1,segments=40);me_=bpy.data.meshes.new('hc');bm_.to_mesh(me_);bm_.free()
    tr=bpy.data.curves.new('tr','CURVE');tr.dimensions='3D';tr.bevel_depth=.042;tr.bevel_resolution=6
    sp=tr.splines.new('POLY');sp.points.add(39)
    for i,p in enumerate(sp.points):a=i/40*math.tau;p.co=(math.cos(a)*.105,math.sin(a)*.085+.01,0,1)
    sp.use_cyclic_u=True;ho=bpy.data.objects.new('hoodring',tr);sc.collection.objects.link(ho);ho.data.materials.append(toon(C['hoodieD']));ho.location=(0,0,1.40);ho.rotation_euler=(math.radians(-8),0,0);out.append(ho)
    # карман: плоская закруглённая плашка на животе
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);me=bpy.data.meshes.new('pk');bm.to_mesh(me);bm.free()
    pk=new_obj(me,'pocket',[toon(0x4a86ee)]);
    p=bsurf(bodyo,0,.92,.0);pk.location=p+Vector((0,-.003,0));pk.scale=(.17,.02,.085)
    bev=pk.modifiers.new('b','BEVEL');bev.width=.4;bev.segments=4;bev.affect='EDGES'
    sd=pk.modifiers.new('s','SUBSURF');sd.levels=2
    out.append(pk);return out
def shoes():
    out=[]
    for s in(-1,1):
        bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=18,radius=1)
        for v in bm.verts:
            x,y,z=v.co;z=z if z>0 else z*.55;y=y*(1.05 if y<0 else .8)
            v.co=Vector((x*.085,y*.165-.045,z*.06))
        me=bpy.data.meshes.new('sh');bm.to_mesh(me);bm.free()
        o=new_obj(me,'shoe',[toon(C['shoe'])]);o.location=(s*.10,0,.055);out.append(o)
    return out
def ears(head):
    out=[]
    for s in(-1,1):
        bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=1);me=bpy.data.meshes.new('e');bm.to_mesh(me);bm.free()
        o=new_obj(me,'ear',[toon(C['skin'])]);o.scale=(.02,.035,.05);o.location=(s*.30,.0,HC.z-.04);out.append(o)
    return out
# ---------- СБОРКА ----------
bo=body();head=head_mesh();parts=[bo,head]
parts+=shoes();parts+=ears(head);parts+=hoodie_bits(bo)
face(head,EXPR)
parts+=hair_messy(head)
if arg('hat','1')=='1':parts+=beanie(head)
# ---------- СЦЕНА ----------
bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,0));fl=bpy.context.object;fm=bpy.data.materials.new('f');fm.use_nodes=True;fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*srgb(0xd9c4a8),1);fm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1;fl.data.materials.append(fm)
sun=bpy.data.lights.new('s','SUN');sun.energy=2.2;sun.angle=.12;so=bpy.data.objects.new('s',sun);so.rotation_euler=(math.radians(52),0,math.radians(-34));sc.collection.objects.link(so)
w=bpy.data.worlds.new('w');w.use_nodes=True;sc.world=w;b=w.node_tree.nodes['Background'];b.inputs['Color'].default_value=(*srgb(0xd9c4a8),1);b.inputs[1].default_value=1.0
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
V={'front':((0,-3.7,1.0),(0,0,1.0),38),'three':((2.1,-3.1,1.05),(0,0,1.0),38),'side':((3.7,0,1.0),(0,0,1.0),38),'head':((.0,-1.9,1.84),(0,0,1.8),38),'head3':((.9,-1.7,1.86),(0,0,1.8),38)}
loc,look,fov=V[VIEW];cam.lens=fov;co.location=loc;co.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
coll=bpy.data.collections.new('NoInk');sc.collection.children.link(coll)
for o in NOINK:
    for c in list(o.users_collection):c.objects.unlink(o)
    coll.objects.link(o)
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=SAMPLES;sc.cycles.use_denoising=True;sc.cycles.max_bounces=2
sc.render.resolution_x=RES;sc.render.resolution_y=RES;sc.render.filepath=OUT;sc.view_settings.view_transform='Standard'
sc.render.use_freestyle=True;sc.render.line_thickness=1.6
vl=sc.view_layers[0];vl.use_freestyle=True;ls=vl.freestyle_settings.linesets.new('ink');ls.select_silhouette=True;ls.select_border=True;ls.select_crease=False;ls.select_by_collection=True;ls.collection=coll;ls.collection_negation='EXCLUSIVE'
ls.linestyle.color=INKC;ls.linestyle.thickness=2.8;vl.freestyle_settings.crease_angle=math.radians(120)
fl.is_shadow_catcher=True;NOINK.append(fl)
for c in list(fl.users_collection):c.objects.unlink(fl)
coll.objects.link(fl)
bpy.ops.render.render(write_still=True);print('done',OUT)
