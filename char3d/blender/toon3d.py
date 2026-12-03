# Stylized 3D cartoon character (Blender/bpy): объёмная геометрия, PBR-материалы, мягкий свет, арматура для поз. БЕЗ контуров и БЕЗ 2D-шейдеров.
import bpy, bmesh, math, sys
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def arg(k,d=None):
    for a in argv:
        if a.startswith(k+'='):return a.split('=',1)[1]
    return d
OUT=arg('out','/tmp/t.png');VIEW=arg('view','front');EXPR=arg('expr','smile');POSE=arg('pose','idle');SAMPLES=int(arg('s','48'));RES=int(arg('res','1000'))
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def lin(h):
    c=[((h>>s)&255)/255 for s in (16,8,0)];return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)
def pbr(h,rough=.6,sss=0,sheen=0,coat=0,name=None):
    m=bpy.data.materials.new(name or f'm{h:x}');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    def S(k,v):
        if k in b.inputs:b.inputs[k].default_value=v
    S('Base Color',(*lin(h),1));S('Roughness',rough);S('Subsurface Weight',sss);S('Subsurface Radius',(1.0,.4,.25));S('Subsurface Scale',.05)
    S('Sheen Weight',sheen);S('Sheen Roughness',.5);S('Coat Weight',coat);S('Coat Roughness',.1);S('Specular IOR Level',.35)
    return m
def smooth(o):
    for p in o.data.polygons:p.use_smooth=True
def obj(me,name,mats):
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o)
    for m in mats:o.data.materials.append(m)
    smooth(o);return o
def blob(name,loc,scale,mat,seg=48,sub=0):
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=1);me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
    o=obj(me,name,[mat]);o.location=loc;o.scale=scale;return o
# ===== палитра: простые, насыщенные, чистые цвета =====
SKIN=pbr(0xe9a27c,.55,sss=.25,name='skin');SKIN_D=pbr(0xd68a68,.6,sss=.2,name='skinD')
HOOD=pbr(0xf2a31c,.82,sheen=.5,name='hoodie');HOOD_D=pbr(0xd98a10,.85,sheen=.4,name='hoodieD')
PANTS=pbr(0x2d3f6b,.8,sheen=.3,name='pants');SHOE=pbr(0xf4f1ea,.5,coat=.3,name='shoe');SOLE=pbr(0x3a3a46,.6,name='sole')
HAIR=pbr(0x4a2c1e,.4,coat=.25,name='hair');EYEW=pbr(0xfbfbfb,.15,coat=.9,name='eyewhite');IRIS=pbr(0x6b3b22,.25,coat=.8,name='iris')
PUPIL=pbr(0x050407,.2,coat=1,name='pupil');MOUTH=pbr(0x7a1f2e,.5,name='mouth');TONGUE=pbr(0xe66a7a,.5,name='tongue')
HL=pbr(0xffffff,.1,name='hl');HL.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,1,1,1);HL.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=3
# ===== пропорции: компактное мультяшное тело, круглая голова (голова ≈ 40% роста) =====
HC=Vector((0,0,.90));HR=(.27,.255,.25)   # центр головы, радиусы (чуть шире, чем выше)
def body():
    sk=[('pelvis',(0,0,.34),(.175,.15)),('chest',(0,0,.50),(.20,.165)),('neck',(0,0,.64),(.075,.075)),
     ('shL',(-.20,0,.56),(.09,.09)),('elL',(-.27,-.01,.44),(.08,.08)),('haL',(-.30,-.035,.31),(.09,.085)),
     ('shR',(.20,0,.56),(.09,.09)),('elR',(.27,-.01,.44),(.08,.08)),('haR',(.30,-.035,.31),(.09,.085)),
     ('hipL',(-.095,0,.30),(.095,.095)),('knL',(-.095,0,.17),(.082,.082)),('anL',(-.095,0,.065),(.076,.076)),
     ('hipR',(.095,0,.30),(.095,.095)),('knR',(.095,0,.17),(.082,.082)),('anR',(.095,0,.065),(.076,.076))]
    ix={n:i for i,(n,_,_) in enumerate(sk)}
    ed=[('pelvis','chest'),('chest','neck'),('neck','shL'),('shL','elL'),('elL','haL'),('neck','shR'),('shR','elR'),('elR','haR'),
        ('pelvis','hipL'),('hipL','knL'),('knL','anL'),('pelvis','hipR'),('hipR','knR'),('knR','anR')]
    me=bpy.data.meshes.new('sk');me.from_pydata([p for _,p,_ in sk],[(ix[a],ix[b]) for a,b in ed],[])
    o=bpy.data.objects.new('sk',me);sc.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
    bpy.ops.object.modifier_add(type='SKIN')
    for i,(n,_,r) in enumerate(sk):
        d=me.skin_vertices[0].data[i];d.radius=r;d.use_root=(n=='pelvis')
    o.modifiers[0].use_smooth_shade=True;ss=o.modifiers.new('ss','SUBSURF');ss.levels=2;ss.render_levels=3
    ne=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o)
    b=obj(ne,'body',[HOOD,SKIN,PANTS])
    for p in ne.polygons:
        c=p.center;ax=abs(c.x)
        if c.z>.655 and ax<.07:m=1
        elif ax>.23 and c.z<.375:m=1           # кисти
        elif c.z<.285 and not(c.z>.25 and ax<.05):m=2
        else:m=0
        p.material_index=m
    return b
def head():
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=192,v_segments=120,radius=1)
    for v in bm.verts:
        x,y,z=v.co
        if z<0:x*=1+z*.12;y*=1+z*.06      # мягкий подбородок
        v.co=Vector((x*HR[0],y*HR[1],z*HR[2]))+HC
    me=bpy.data.meshes.new('head');bm.to_mesh(me);bm.free();return obj(me,'head',[SKIN])
def ray(h,x,z,off=0):
    hit,loc,n,_=h.ray_cast((x,-2,z),(0,1,0));return (loc+n*off) if hit else Vector((x,-.25,z))
def hemi(name,center,r,scale,rotx,mat,upper=True):
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=16,radius=1)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if (v.co.z<-.001 if upper else v.co.z>.001)],context='VERTS')
    be=[e for e in bm.edges if e.is_boundary]
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=obj(me,name,[mat]);o.location=center;o.scale=(r*scale[0],r*scale[1],r*scale[2]);o.rotation_euler=(rotx,0,0)
    sd=o.modifiers.new('s','SOLIDIFY');sd.thickness=-.004;sd.offset=-1;return o
EX={ # open(0..1), lowerLid, brow(tilt, raise), mouth
 'smile':dict(o=.95,ll=.15,br=(0,.004),mouth='smile'),
 'joy':dict(o=.55,ll=.45,br=(0,.012),mouth='open'),
 'sad':dict(o=.85,ll=0,br=(-.5,.01),mouth='frown'),
 'angry':dict(o=.8,ll=.1,br=(.55,-.006),mouth='frown'),
 'shock':dict(o=1.0,ll=0,br=(0,.03),mouth='o')}
def face(h,ex):
    E=EX[ex];parts=[]
    for s in(-1,1):
        ex_=s*.098;ez=HC.z+.015
        # глазное яблоко
        p=ray(h,ex_,ez)
        ec=Vector((ex_,p.y+.034,ez))
        parts.append(blob('eye',ec,(.056,.056,.058),EYEW,seg=40))
        parts.append(blob('iris',ec+Vector((s*-.004,-.047,0)),(.036,.012,.038),IRIS,seg=32))
        parts.append(blob('pupil',ec+Vector((s*-.004,-.052,0)),(.019,.010,.021),PUPIL,seg=24))
        parts.append(blob('hl',ec+Vector((s*-.004-.012,-.058,.014)),(.009,.006,.01),HL,seg=16))
        # веки (объёмные оболочки кожи)
        up=hemi('lidU',ec,.0585,(1,1,1),math.radians(15-65*E['o']),SKIN,True)
        if E['ll']>0:
            lo=hemi('lidL',ec,.0585,(1,1,1),-math.radians(E['ll']*55),SKIN,False);parts.append(lo)
        parts.append(up)
        # брови — мягкие капсулы
        t,r=E['br'];bp=ray(h,s*.098,HC.z+.095+r,.004)
        bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=8,radius=1);me=bpy.data.meshes.new('b');bm.to_mesh(me);bm.free()
        b=obj(me,'brow',[HAIR]);b.location=bp;b.scale=(.036,.011,.0085);b.rotation_euler=(0,s*(t*.6)*-1+(-s*.08),0);parts.append(b)
        # румянец-объём: чуть розоватый бугорок
        parts.append(blob('cheek',ray(h,s*.15,HC.z-.075,-.002),(.034,.01,.024),pbr(0xf08a7e,.6,sss=.3,name='blush'),seg=24))
    parts.append(blob('nose',ray(h,0,HC.z-.04,.0)+Vector((0,.003,0)),(.022,.02,.02),SKIN_D,seg=24))
    mz=HC.z-.105;m=E['mouth']
    def tube(pts,th,mat):
        cu=bpy.data.curves.new('m','CURVE');cu.dimensions='3D';cu.bevel_depth=th;cu.bevel_resolution=5;cu.use_fill_caps=True
        sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
        for q,v in zip(sp.points,pts):q.co=(v.x,v.y,v.z,1)
        o=bpy.data.objects.new('mouth',cu);sc.collection.objects.link(o);o.data.materials.append(mat);return o
    def arcp(cx,cz,rx,rz,a0,a1,n=14,off=.003):return [ray(h,cx+rx*math.cos(math.radians(a0+(a1-a0)*i/(n-1))),cz+rz*math.sin(math.radians(a0+(a1-a0)*i/(n-1))),off) for i in range(n)]
    if m=='smile':parts.append(tube(arcp(0,mz+.03,.05,.04,215,325),.0075,MOUTH))
    elif m=='frown':parts.append(tube(arcp(0,mz-.03,.04,.03,35,145),.0075,MOUTH))
    elif m=='open':
        parts.append(blob('cav',ray(h,0,mz,-.004)+Vector((0,-.004,0)),(.05,.018,.036),MOUTH,seg=32))
        parts.append(blob('tg',ray(h,0,mz-.016,-.004)+Vector((0,-.012,0)),(.028,.008,.014),TONGUE,seg=20))
        parts.append(tube(arcp(0,mz+.028,.054,.045,200,340),.0075,MOUTH))
    elif m=='o':
        parts.append(blob('cav',ray(h,0,mz-.01,-.002),(.028,.012,.034),MOUTH,seg=24))
    return parts
def hair(h):
    bm=bmesh.new();bm.from_mesh(h.data)
    def cond(p):
        t=max(0,min(1,(p.y+.10)/.16));t=max(t,max(0,min(1,(abs(p.x)-.17)/.07)))
        return p.z>HC.z+.135-.20*t
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not cond(v.co)],context='VERTS')
    for v in bm.verts:
        n=(v.co-HC).normalized();v.co=HC+(v.co-HC)*1.0+n*.017
    me=bpy.data.meshes.new('hair');bm.to_mesh(me);bm.free()
    o=obj(me,'hair',[HAIR]);sd=o.modifiers.new('s','SOLIDIFY');sd.thickness=.02;sd.offset=-1
    sub=o.modifiers.new('ss','SUBSURF');sub.levels=1
    parts=[o]
    # мягкая чёлка-прядь (округлая, без шипов)
    f=blob('fringe',Vector((.055,-.232,HC.z+.135)),(.16,.075,.062),HAIR,seg=40);f.rotation_euler=(math.radians(-8),math.radians(0),math.radians(-18));parts.append(f)
    f2=blob('tuft',Vector((-.10,-.225,HC.z+.15)),(.10,.06,.05),HAIR,seg=32);f2.rotation_euler=(math.radians(-6),0,math.radians(22));parts.append(f2)
    for s in(-1,1):parts.append(blob('ear',Vector((s*.265,.0,HC.z-.02)),(.026,.04,.05),SKIN,seg=24))
    return parts
def clothes_and_shoes(bd):
    parts=[]
    # воротник капюшона — объёмное кольцо
    tr=bpy.data.curves.new('hr','CURVE');tr.dimensions='3D';tr.bevel_depth=.05;tr.bevel_resolution=8
    sp=tr.splines.new('POLY');sp.points.add(47);sp.use_cyclic_u=True
    for i,p in enumerate(sp.points):a=i/48*math.tau;p.co=(math.cos(a)*.11,math.sin(a)*.09+.012,0,1)
    ho=bpy.data.objects.new('hoodring',tr);sc.collection.objects.link(ho);ho.data.materials.append(HOOD_D);ho.location=(0,0,.635);ho.rotation_euler=(math.radians(-10),0,0);parts.append(ho)
    # подол толстовки — мягкое кольцо поверх шва
    hm=bpy.data.curves.new('hem','CURVE');hm.dimensions='3D';hm.bevel_depth=.03;hm.bevel_resolution=8
    sp2=hm.splines.new('POLY');sp2.points.add(47);sp2.use_cyclic_u=True
    for i,p in enumerate(sp2.points):a=i/48*math.tau;p.co=(math.cos(a)*.19,math.sin(a)*.165,0,1)
    hmo=bpy.data.objects.new('hem',hm);sc.collection.objects.link(hmo);hmo.data.materials.append(HOOD_D);hmo.location=(0,0,.295);parts.append(hmo)
    # карман кенгуру — мягкий объём
    hit,loc,n,_=bd.ray_cast((0,-2,.43),(0,1,0))
    pk=blob('pocket',(loc+Vector((0,.0,0))) if hit else Vector((0,-.16,.43)),(.115,.045,.062),HOOD_D,seg=40);parts.append(pk)
    # кроссовки — крупные округлые
    for s in(-1,1):
        sh=blob('shoe',Vector((s*.095,-.04,.05)),(.095,.15,.06),SHOE,seg=40);parts.append(sh)
        so=blob('sole',Vector((s*.095,-.04,.012)),(.10,.16,.022),SOLE,seg=40);parts.append(so)
    return parts
# ===== сборка =====
bd=body();hd=head();fc=face(hd,EXPR);hr=hair(hd);cl=clothes_and_shoes(bd)
# ===== арматура (для поз) =====
bpy.ops.object.armature_add(enter_editmode=True,location=(0,0,0));arm=bpy.context.object;arm.name='rig';A=arm.data;A.edit_bones.remove(A.edit_bones[0])
def bone(n,h,t,par=None):
    b=A.edit_bones.new(n);b.head=h;b.tail=t
    if par:b.parent=A.edit_bones[par]
    return b
bone('hips',(0,0,.30),(0,0,.42));bone('spine',(0,0,.42),(0,0,.60),'hips');bone('neck',(0,0,.60),(0,0,.70),'spine');bone('head',(0,0,.70),(0,0,1.18),'neck')
for s,n in((-1,'L'),(1,'R')):
    bone('uarm'+n,(s*.20,0,.56),(s*.27,-.01,.44),'spine');bone('larm'+n,(s*.27,-.01,.44),(s*.30,-.03,.32),'uarm'+n)
    bone('thigh'+n,(s*.095,0,.30),(s*.095,0,.17),'hips');bone('shin'+n,(s*.095,0,.17),(s*.095,0,.06),'thigh'+n)
bpy.ops.object.mode_set(mode='OBJECT')
# тело — автовеса; голова/лицо/волосы — жёсткая привязка к кости головы; обувь — к голеням
def sel(objs,active):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.context.view_layer.objects.active=active
sel([bd,arm],arm);bpy.ops.object.parent_set(type='ARMATURE_AUTO')
def bone_parent(objs,bn):
    sel(objs+[arm],arm);bpy.ops.object.mode_set(mode='POSE');arm.data.bones.active=arm.data.bones[bn];bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.objects.active=arm;bpy.ops.object.parent_set(type='BONE')
bone_parent([hd]+fc+hr,'head')
bone_parent([c for c in cl if c.name.startswith('hoodring')],'neck')
bone_parent([c for c in cl if c.name.startswith(('pocket','hem'))],'spine')
for s,n in((-1,'L'),(1,'R')):
    bone_parent([c for c in cl if c.name.startswith(('shoe','sole')) and ((c.location.x<0)==(s<0))],'shin'+n)
# ===== поза =====
def pose(n,**r):
    pb=arm.pose.bones[n];pb.rotation_mode='XYZ';pb.rotation_euler=tuple(math.radians(v) for v in (r.get('x',0),r.get('y',0),r.get('z',0)))
bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='POSE')
if POSE=='idle':pose('uarmL',y=-8);pose('uarmR',y=8)
elif POSE=='wave':pose('uarmR',y=-150);pose('larmR',y=-25);pose('uarmL',y=-8);pose('head',z=-8)
bpy.ops.object.mode_set(mode='OBJECT')
# ===== сцена: мягкий кинематографичный свет =====
bpy.ops.mesh.primitive_plane_add(size=40);fl=bpy.context.object;fl.data.materials.append(pbr(0xe6d8c4,.9,name='floor'))
def area(loc,e,col,size,tgt=(0,0,.6)):
    ld=bpy.data.lights.new('a','AREA');ld.energy=e;ld.color=col;ld.size=size;o=bpy.data.objects.new('a',ld);o.location=loc;sc.collection.objects.link(o)
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
area((-2.4,-3.2,3.0),260,(1,.93,.84),3.5)      # ключевой: тёплый, мягкий
area((3.0,-2.0,1.6),70,(.78,.86,1),3.0)       # заполняющий: холодный
area((1.8,3.0,2.6),220,(1,.9,.8),2.5)          # контровой
w=bpy.data.worlds.new('w');w.use_nodes=True;sc.world=w;nt=w.node_tree;bg=nt.nodes['Background']
tc=nt.nodes.new('ShaderNodeTexCoord');gr=nt.nodes.new('ShaderNodeTexGradient');gr.gradient_type='LINEAR';mp=nt.nodes.new('ShaderNodeMapping');cr=nt.nodes.new('ShaderNodeValToRGB')
cr.color_ramp.elements[0].color=(*lin(0xd9cdbd),1);cr.color_ramp.elements[1].color=(*lin(0xf4ebdd),1)
nt.links.new(tc.outputs['Generated'],mp.inputs[0]);nt.links.new(mp.outputs[0],gr.inputs[0]);nt.links.new(gr.outputs[0],cr.inputs[0]);nt.links.new(cr.outputs[0],bg.inputs['Color']);bg.inputs[1].default_value=.55
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;cam.lens=75
V={'front':((0,-4.3,.66),(0,0,.62)),'three':((2.4,-3.6,.80),(0,0,.62)),'side':((4.3,0,.66),(0,0,.62)),'head':((.9,-1.9,1.0),(0,0,.90)),'headf':((0,-1.8,.96),(0,0,.90))}
loc,look=V[VIEW];co.location=loc;co.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=SAMPLES;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5;sc.cycles.sample_clamp_indirect=4
sc.render.resolution_x=RES;sc.render.resolution_y=RES;sc.view_settings.view_transform='AgX' if 'AgX' in [x.identifier for x in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
sc.render.filepath=OUT;sc.render.use_freestyle=False
bpy.ops.render.render(write_still=True);print('done',OUT)
