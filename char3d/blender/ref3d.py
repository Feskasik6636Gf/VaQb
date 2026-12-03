# Персонаж по ИЗМЕРЕННЫМ пропорциям референса. Настоящая 3D-геометрия + матовый toon-шейдер + тонкий контур. Арматура для поз.
import bpy, bmesh, math, sys
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def arg(k,d=None):
    for a in argv:
        if a.startswith(k+'='):return a.split('=',1)[1]
    return d
OUT=arg('out','/tmp/r.png');VIEW=arg('view','front');EXPR=arg('expr','calm');POSE=arg('pose','idle');SAMPLES=int(arg('s','16'));RES=int(arg('res','1000'))
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
# ===== ПРОПОРЦИИ (рост H=2.0; доли из измерений референса) =====
H=2.0
LEG=.38*H          # 0.76  ноги (низ подола толстовки)
TORSO=.33*H        # 0.66  плечи -> подол
NECK=.03*H
HEAD_D=.30*H       # 0.54  диаметр головы (без волос), почти круг
HIP_Z=LEG;SHOULDER_Z=LEG+TORSO-.07;NECK_Z=LEG+TORSO
HC=Vector((0,0,NECK_Z+NECK+HEAD_D/2-.03))   # центр головы
HR=(HEAD_D/2*1.0,HEAD_D/2*.94,HEAD_D/2*1.0)
def srgb(h):
    c=[((h>>s)&255)/255 for s in (16,8,0)];return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)
_M={}
def toon(h,shadow=(.66,.66,.82),flat=False):
    k=(h,flat,shadow)
    if k in _M:return _M[k]
    m=bpy.data.materials.new(f't{h:x}');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=nt.nodes;L=nt.links
    out=N.new('ShaderNodeOutputMaterial');em=N.new('ShaderNodeEmission');L.new(em.outputs[0],out.inputs[0])
    base=N.new('ShaderNodeRGB');base.outputs[0].default_value=(*srgb(h),1)
    if flat:L.new(base.outputs[0],em.inputs[0]);_M[k]=m;return m
    geo=N.new('ShaderNodeNewGeometry');dot=N.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=Vector((-.5,-.6,.7)).normalized()
    L.new(geo.outputs['Normal'],dot.inputs[0])
    mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=-1;mr.inputs[2].default_value=1;L.new(dot.outputs['Value'],mr.inputs['Value'])
    cr=N.new('ShaderNodeValToRGB');cr.color_ramp.interpolation='LINEAR';e=cr.color_ramp.elements
    e[0].position=.30;e[0].color=(*shadow,1);e[1].position=.62;e[1].color=(1,1,1,1)     # один мягкий переход тени — как в референсе
    L.new(mr.outputs[0],cr.inputs[0])
    mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1
    L.new(base.outputs[0],mx.inputs[6]);L.new(cr.outputs[0],mx.inputs[7]);L.new(mx.outputs[2],em.inputs[0]);_M[k]=m;return m
def obj(me,name,mats):
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o)
    for m in mats:o.data.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    return o
NOINK=[]
def blob(name,loc,scale,mat,seg=32,noink=False):
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=1);me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
    o=obj(me,name,[mat]);o.location=loc;o.scale=scale
    if noink:NOINK.append(o)
    return o
SKIN=toon(0xf6eee3,(.72,.70,.84));HOOD=toon(0xe9a21c,(.62,.60,.78));HOOD_D=toon(0xcf8a10,(.62,.60,.78));PANTS=toon(0x38435e,(.6,.6,.78));SHOE=toon(0xf4f1ea);HAIR=toon(0x5b3322,(.6,.55,.72))
INK=toon(0x1b2347,flat=True)
# ===== тело одним мешем =====
def body():
    sk=[('pelvis',(0,0,HIP_Z+.06),(.225,.15)),('chest',(0,0,SHOULDER_Z-.10),(.235,.15)),('neck',(0,0,NECK_Z+.01),(.055,.055)),
     ('shL',(-.285,0,SHOULDER_Z-.04),(.085,.09)),('elL',(-.305,0,SHOULDER_Z-.33),(.085,.085)),('haL',(-.305,-.02,HIP_Z+.03),(.08,.075)),
     ('shR',(.285,0,SHOULDER_Z-.04),(.085,.09)),('elR',(.305,0,SHOULDER_Z-.33),(.085,.085)),('haR',(.305,-.02,HIP_Z+.03),(.08,.075)),
     ('hipL',(-.105,0,HIP_Z+.02),(.088,.09)),('knL',(-.105,0,.40),(.075,.075)),('anL',(-.105,0,.10),(.07,.07)),
     ('hipR',(.105,0,HIP_Z+.02),(.088,.09)),('knR',(.105,0,.40),(.075,.075)),('anR',(.105,0,.10),(.07,.07))]
    ix={n:i for i,(n,_,_) in enumerate(sk)}
    ed=[('pelvis','chest'),('chest','neck'),('chest','shL'),('shL','elL'),('elL','haL'),('chest','shR'),('shR','elR'),('elR','haR'),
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
        if c.z>NECK_Z+.02 and ax<.08:m=1
        elif ax>.25 and c.z<HIP_Z+.08:m=1
        elif c.z<HIP_Z-.01:m=2
        else:m=0
        p.material_index=m
    return b
def head():
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=160,v_segments=100,radius=1)
    for v in bm.verts:
        x,y,z=v.co
        if z<0:x*=1+z*.06      # почти идеальный круг, чуть мягче внизу
        v.co=Vector((x*HR[0],y*HR[1],z*HR[2]))+HC
    me=bpy.data.meshes.new('head');bm.to_mesh(me);bm.free();return obj(me,'head',[SKIN])
def ray(h,x,z,off=0):
    hit,loc,n,_=h.ray_cast((x,-3,z),(0,1,0));return (loc+n*off) if hit else Vector((x,-.25,z))
def tube(pts,th,mat,taper=None,noink=True):
    cu=bpy.data.curves.new('t','CURVE');cu.dimensions='3D';cu.bevel_depth=th;cu.bevel_resolution=4;cu.use_fill_caps=True
    sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
    for q,v in zip(sp.points,pts):q.co=(v.x,v.y,v.z,1)
    if taper:
        t=bpy.data.curves.new('tp','CURVE');t.dimensions='2D';s2=t.splines.new('POLY');s2.points.add(len(taper)-1)
        for p,(x,y) in zip(s2.points,taper):p.co=(x,y,0,1)
        to=bpy.data.objects.new('tp',t);sc.collection.objects.link(to);cu.taper_object=to;NOINK.append(to)
    o=bpy.data.objects.new('t',cu);sc.collection.objects.link(o);o.data.materials.append(mat)
    if noink:NOINK.append(o)
    return o
def arcp(h,cx,cz,rx,rz,a0,a1,n=14,off=.003):
    return [ray(h,cx+rx*math.cos(math.radians(a0+(a1-a0)*i/(n-1))),cz+rz*math.sin(math.radians(a0+(a1-a0)*i/(n-1))),off) for i in range(n)]
# ===== лицо: как в референсе — всё в нижней половине, мелкое =====
EXPR_T={'calm':dict(eye='open',br=(0,0),mouth='smile'),'joy':dict(eye='happy',br=(0,.006),mouth='open'),'sad':dict(eye='open',br=(-.5,.004),mouth='frown'),
        'angry':dict(eye='open',br=(.6,-.004),mouth='frown'),'shock':dict(eye='wide',br=(0,.016),mouth='o'),'sleep':dict(eye='closed',br=(0,0),mouth='smile')}
def face(h,ex):
    E=EXPR_T[ex];parts=[];ez=HC.z-.065;exx=.072;dark=toon(0x2a1a2e,flat=True);iris=toon(0x5a3a5e,flat=True);white=toon(0xffffff,flat=True);brown=toon(0x5a3322,flat=True)
    for s in(-1,1):
        x=s*exx
        if E['eye'] in('open','wide'):
            k=1.3 if E['eye']=='wide' else 1.0
            parts.append(blob('iris',ray(h,x,ez,.002)+Vector((0,.0,0)),(.021*k,.006,.03*k),iris,24,True))
            parts.append(blob('pupil',ray(h,x,ez-.002,.004),(.011*k,.004,.017*k),dark,20,True))
            parts.append(blob('hl',ray(h,x-s*.006,ez+.01,.006),(.005,.003,.006),white,12,True))
            parts.append(tube(arcp(h,x,ez-.002,.028*k,.036*k,25,155,10),.0028,dark))
        elif E['eye']=='happy':parts.append(tube(arcp(h,x,ez-.008,.03,.026,20,160,10),.0038,dark))
        else:parts.append(tube(arcp(h,x,ez+.012,.03,.022,205,335,10),.0038,dark))
        t,r=E['br'];bz=ez+.062+r
        parts.append(tube([ray(h,s*(exx-.03),bz-t*.014,.003),ray(h,x,bz+.004,.003),ray(h,s*(exx+.03),bz+t*.007,.003)],.0035,brown,taper=[(0,.5),(.5,1),(1,.3)]))
    parts.append(tube(arcp(h,0,HC.z-.115,.012,.01,200,340,6),.0026,toon(0xb88a78,flat=True)))   # крошечный нос
    mz=HC.z-.165;m=E['mouth']
    if m=='smile':parts.append(tube(arcp(h,0,mz+.02,.03,.022,215,325,12),.0035,dark))
    elif m=='frown':parts.append(tube(arcp(h,0,mz-.02,.028,.02,35,145,12),.0035,dark))
    elif m=='open':
        parts.append(blob('cav',ray(h,0,mz,.002),(.03,.006,.02),toon(0x8a2433,flat=True),24,True));parts.append(tube(arcp(h,0,mz+.016,.034,.022,200,340,12),.0035,dark))
    elif m=='o':parts.append(blob('cav',ray(h,0,mz,.002),(.014,.006,.02),toon(0x8a2433,flat=True),20,True))
    return parts
# ===== волосы: тонкий слой + волнистая чёлка (как в референсе, без длинных шипов) =====
def hair(h):
    bm=bmesh.new();bm.from_mesh(h.data)
    def ss_(t):
        t=max(0,min(1,t));return t*t*(3-2*t)
    def cond(p):
        t=max(ss_((p.y+.20)/.16),ss_((abs(p.x)-.17)/.10))
        return p.z>HC.z+.115-.21*t
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not cond(v.co)],context='VERTS')
    for v in bm.verts:
        n=(v.co-HC).normalized();v.co=v.co+n*.012
    me=bpy.data.meshes.new('hair');bm.to_mesh(me);bm.free()
    o=obj(me,'hair',[HAIR]);sd=o.modifiers.new('s','SOLIDIFY');sd.thickness=.012;sd.offset=-1
    parts=[o]
    # чёлка: короткие плоские пряди с мягко-острыми концами, лежат на лбу
    import random;random.seed(3)
    for i,x in enumerate([-.19,-.12,-.06,0,.06,.12,.19]):
        yy=-.255+abs(x)*.25;zz=HC.z+.115-abs(x)*.12;ln=.075+random.random()*.03
        bm2=bmesh.new();rings=[]
        for k in range(6):
            t=k/5;c=Vector((x+x*.5*t,yy-.002*t,zz-ln*t));w=.036*(1-t)**.7+.002;th=.006
            rings.append([bm2.verts.new(c+Vector((math.cos(a)*w,math.sin(a)*th,0))) for a in [q*math.tau/6 for q in range(6)]])
        for k in range(5):
            for q in range(6):bm2.faces.new((rings[k][q],rings[k][(q+1)%6],rings[k+1][(q+1)%6],rings[k+1][q]))
        bm2.faces.new(rings[0]);me2=bpy.data.meshes.new('lock');bm2.to_mesh(me2);bm2.free();parts.append(obj(me2,'lock',[HAIR]))
    for s in(-1,1):parts.append(blob('ear',Vector((s*HR[0]*1.0,.0,HC.z-.03)),(.02,.034,.045),SKIN,24))
    return parts
def clothes(bd):
    parts=[]
    # воротник — тонкое кольцо; подол — кольцо
    def ring(name,z,rx,ry,th,mat,tilt=0):
        tr=bpy.data.curves.new(name,'CURVE');tr.dimensions='3D';tr.bevel_depth=th;tr.bevel_resolution=6
        sp=tr.splines.new('POLY');sp.points.add(47);sp.use_cyclic_u=True
        for i,p in enumerate(sp.points):a=i/48*math.tau;p.co=(math.cos(a)*rx,math.sin(a)*ry,0,1)
        o=bpy.data.objects.new(name,tr);sc.collection.objects.link(o);o.data.materials.append(mat);o.location=(0,0,z);o.rotation_euler=(math.radians(tilt),0,0);return o
    parts.append(ring('collar',NECK_Z+.01,.095,.082,.022,HOOD_D,-8))
    parts.append(ring('hem',HIP_Z+.015,.232,.158,.022,HOOD))
    hit,loc,n,_=bd.ray_cast((0,-2,HIP_Z+.20),(0,1,0))
    bmx=bmesh.new();bmesh.ops.create_cube(bmx,size=1);mex=bpy.data.meshes.new('pk');bmx.to_mesh(mex);bmx.free();pk=obj(mex,'pocket',[HOOD_D]);pk.location=(loc+Vector((0,.006,0))) if hit else Vector((0,-.16,HIP_Z+.2));pk.scale=(.30,.025,.17)
    bv=pk.modifiers.new('b','BEVEL');bv.width=.25;bv.segments=3;pk.modifiers.new('ss','SUBSURF').levels=2;parts.append(pk)
    for s in(-1,1):
        sh=blob('shoe',Vector((s*.105,-.07,.045)),(.085,.19,.05),SHOE,32);parts.append(sh)
    return parts
bd=body();hd=head();fc=face(hd,EXPR);hr=hair(hd);cl=clothes(bd)
# ===== арматура =====
bpy.ops.object.armature_add(enter_editmode=True,location=(0,0,0));arm=bpy.context.object;arm.name='rig';A=arm.data;A.edit_bones.remove(A.edit_bones[0])
def bone(n,h,t,par=None):
    b=A.edit_bones.new(n);b.head=h;b.tail=t
    if par:b.parent=A.edit_bones[par]
bone('hips',(0,0,HIP_Z),(0,0,HIP_Z+.2));bone('spine',(0,0,HIP_Z+.2),(0,0,NECK_Z),'hips');bone('neck',(0,0,NECK_Z),(0,0,NECK_Z+.08),'spine');bone('head',(0,0,NECK_Z+.08),(0,0,HC.z+HR[2]),'neck')
for s,n in((-1,'L'),(1,'R')):
    bone('uarm'+n,(s*.285,0,SHOULDER_Z-.04),(s*.305,0,SHOULDER_Z-.33),'spine');bone('larm'+n,(s*.305,0,SHOULDER_Z-.33),(s*.305,-.02,HIP_Z+.03),'uarm'+n)
    bone('thigh'+n,(s*.105,0,HIP_Z+.02),(s*.105,0,.40),'hips');bone('shin'+n,(s*.105,0,.40),(s*.105,0,.08),'thigh'+n)
bpy.ops.object.mode_set(mode='OBJECT')
def sel(objs,active):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.context.view_layer.objects.active=active
sel([bd,arm],arm);bpy.ops.object.parent_set(type='ARMATURE_AUTO')
def bone_parent(objs,bn):
    if not objs:return
    sel(objs+[arm],arm);bpy.ops.object.mode_set(mode='POSE');arm.data.bones.active=arm.data.bones[bn];bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.objects.active=arm;bpy.ops.object.parent_set(type='BONE')
bone_parent([hd]+fc+hr,'head');bone_parent([c for c in cl if c.name.startswith('collar')],'neck')
bone_parent([c for c in cl if c.name.startswith(('pocket','hem'))],'spine')
for s,n in((-1,'L'),(1,'R')):bone_parent([c for c in cl if c.name.startswith('shoe') and ((c.location.x<0)==(s<0))],'shin'+n)
def pose(n,**r):
    pb=arm.pose.bones[n];pb.rotation_mode='XYZ';pb.rotation_euler=tuple(math.radians(v) for v in (r.get('x',0),r.get('y',0),r.get('z',0)))
bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='POSE')
if POSE=='wave':pose('uarmR',y=-150);pose('larmR',y=-20);pose('head',z=-8)
elif POSE=='walk':pose('thighL',x=-22);pose('shinL',x=10);pose('thighR',x=22);pose('uarmL',x=20);pose('uarmR',x=-20)
bpy.ops.object.mode_set(mode='OBJECT')
# ===== сцена: мягкий нейтральный свет, пол-ловец теней =====
bpy.ops.mesh.primitive_plane_add(size=40);fl=bpy.context.object;fl.is_shadow_catcher=True;NOINK.append(fl)
sun=bpy.data.lights.new('s','SUN');sun.energy=3;sun.angle=.25;so=bpy.data.objects.new('s',sun);so.rotation_euler=(math.radians(55),0,math.radians(-35));sc.collection.objects.link(so)
w=bpy.data.worlds.new('w');w.use_nodes=True;sc.world=w;b=w.node_tree.nodes['Background'];b.inputs['Color'].default_value=(*srgb(0xd8ccb8),1);b.inputs[1].default_value=1
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;cam.lens=60
V={'front':((0,-7.2,1.05),(0,0,1.0)),'three':((3.6,-6.2,1.25),(0,0,1.0)),'side':((7.2,0,1.05),(0,0,1.0)),'head':((1.2,-2.6,1.75),(0,0,1.7))}
loc,look=V[VIEW];co.location=loc;co.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
coll=bpy.data.collections.new('NoInk');sc.collection.children.link(coll)
for o in NOINK:
    for c in list(o.users_collection):c.objects.unlink(o)
    coll.objects.link(o)
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=SAMPLES;sc.cycles.use_denoising=True;sc.cycles.max_bounces=1
sc.render.resolution_x=RES;sc.render.resolution_y=RES;sc.view_settings.view_transform='Standard';sc.render.filepath=OUT
sc.render.use_freestyle=True;sc.render.line_thickness=1.4
vl=sc.view_layers[0];vl.use_freestyle=True;ls=vl.freestyle_settings.linesets.new('ink');ls.select_silhouette=True;ls.select_border=True;ls.select_crease=False
ls.select_by_collection=True;ls.collection=coll;ls.collection_negation='EXCLUSIVE';ls.linestyle.color=srgb(0x1b2347);ls.linestyle.thickness=2.2
bpy.ops.render.render(write_still=True);print('done',OUT)
