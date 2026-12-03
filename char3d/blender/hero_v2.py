# Персонаж v2: те же пропорции референса, повышено качество исполнения (лицо, волосы-пряди, одежда, кисти, обувь, материалы, свет).
import bpy, bmesh, math, sys, random
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def arg(k,d=None):
    for a in argv:
        if a.startswith(k+'='):return a.split('=',1)[1]
    return d
OUT=arg('out','/tmp/r.png');VIEW=arg('view','front');EXPR=arg('expr','calm');SAMPLES=int(arg('s','32'));RES=int(arg('res','1000'));OUTLINE=arg('ol','1')=='1'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
H=2.0;LEG=.38*H;TORSO=.33*H;NECK=.03*H;HEAD_D=.30*H
HIP_Z=LEG;SHOULDER_Z=LEG+TORSO-.07;NECK_Z=LEG+TORSO
HC=Vector((0,0,NECK_Z+NECK+HEAD_D/2-.03));HR=(HEAD_D/2,HEAD_D/2*.95,HEAD_D/2*.99)
def srgb(h):
    c=[((h>>s)&255)/255 for s in (16,8,0)];return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)
def pbr(h,rough=.78,sss=0,sheen=0,spec=.22,name=None):
    m=bpy.data.materials.new(name or f'p{h:x}');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    def S(k,v):
        if k in b.inputs:b.inputs[k].default_value=v
    S('Base Color',(*srgb(h),1));S('Roughness',rough);S('Subsurface Weight',sss);S('Subsurface Radius',(1,.45,.3));S('Subsurface Scale',.04)
    S('Sheen Weight',sheen);S('Sheen Roughness',.6);S('Specular IOR Level',spec);return m
def obj(me,name,mats):
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o)
    for m in mats:o.data.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    return o
NOINK=[]
def blob(name,loc,scale,mat,seg=32,noink=False,rot=(0,0,0)):
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=1);me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
    o=obj(me,name,[mat]);o.location=loc;o.scale=scale;o.rotation_euler=rot
    if noink:NOINK.append(o)
    return o
def capsule(name,loc,r,length,mat,rot=(0,0,0),noink=False):
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=14,radius=r)
    for v in bm.verts:v.co.z+=(length/2 if v.co.z>0 else -length/2)
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=obj(me,name,[mat]);o.location=loc;o.rotation_euler=rot
    if noink:NOINK.append(o)
    return o
SKIN=pbr(0xf3d3bd,.62,sss=.18,name='skin');SKIN_D=pbr(0xd6aa90,.65,sss=.15,name='skinD')
HOOD=pbr(0x2f6fe0,.86,sheen=.55,name='hoodie');HOOD_D=pbr(0x2457b8,.88,sheen=.4,name='hoodieD');HOOD_L=pbr(0x4a86ee,.86,sheen=.5,name='hoodieL')
PANTS=pbr(0x2b2e38,.84,sheen=.4,name='pants');PANTS_D=pbr(0x20232b,.86,name='pantsD');SHOE=pbr(0xf6f2ea,.62,name='shoe');SOLE=pbr(0xd9d1c4,.7,name='sole');SHOE_A=pbr(0x2f6fe0,.7,name='shoeA')
HAIR=pbr(0xd8591a,.55,sheen=.25,spec=.3,name='hair');HAIR_L=pbr(0xf08a3a,.55,sheen=.25,spec=.3,name='hairL');HAIR_D=pbr(0xa8400f,.6,name='hairD')
INKM=pbr(0x1a1226,.5,name='ink');BEAN=pbr(0x3a7be8,.9,sheen=.6,name='beanie');BEAN_D=pbr(0x2f6bd8,.9,sheen=.5,name='cuff');BROW=pbr(0xa8400f,.6,name='brow')
SCL=pbr(0xfdfaf6,.35,spec=.3,name='sclera');IRO=pbr(0x4a2a1a,.4,name='irisO');IRI=pbr(0x8a5230,.4,name='irisI');PUP=pbr(0x0a0710,.3,name='pupil')
HLM=pbr(0xffffff,.2,name='hl');HLM.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,1,1,1);HLM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=2.2
MOUTHM=pbr(0x7d2233,.5,name='mouth');TONG=pbr(0xd9607a,.55,name='tongue');BLUSH=pbr(0xf2a79a,.7,sss=.2,name='blush');LIP=pbr(0xd98f84,.55,sss=.15,name='lip')
def ss(t):
    t=max(0,min(1,t));return t*t*(3-2*t)
# ===== тело одним мешем + складки =====
def body():
    sk=[('pelvis',(0,0,HIP_Z+.06),(.225,.15)),('chest',(0,0,SHOULDER_Z-.10),(.235,.15)),('neck',(0,0,NECK_Z+.01),(.055,.055)),
     ('shL',(-.285,0,SHOULDER_Z-.04),(.085,.09)),('elL',(-.305,0,SHOULDER_Z-.33),(.083,.083)),('haL',(-.305,-.02,HIP_Z+.04),(.074,.074)),
     ('shR',(.285,0,SHOULDER_Z-.04),(.085,.09)),('elR',(.305,0,SHOULDER_Z-.33),(.083,.083)),('haR',(.305,-.02,HIP_Z+.04),(.074,.074)),
     ('hipL',(-.105,0,HIP_Z+.02),(.088,.09)),('knL',(-.105,0,.40),(.074,.074)),('anL',(-.105,0,.10),(.072,.072)),
     ('hipR',(.105,0,HIP_Z+.02),(.088,.09)),('knR',(.105,0,.40),(.074,.074)),('anR',(.105,0,.10),(.072,.072))]
    ix={n:i for i,(n,_,_) in enumerate(sk)}
    ed=[('pelvis','chest'),('chest','neck'),('chest','shL'),('shL','elL'),('elL','haL'),('chest','shR'),('shR','elR'),('elR','haR'),('pelvis','hipL'),('hipL','knL'),('knL','anL'),('pelvis','hipR'),('hipR','knR'),('knR','anR')]
    me=bpy.data.meshes.new('sk');me.from_pydata([p for _,p,_ in sk],[(ix[a],ix[b]) for a,b in ed],[])
    o=bpy.data.objects.new('sk',me);sc.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
    bpy.ops.object.modifier_add(type='SKIN')
    for i,(n,_,r) in enumerate(sk):
        d=me.skin_vertices[0].data[i];d.radius=r;d.use_root=(n=='pelvis')
    o.modifiers[0].use_smooth_shade=True;s2=o.modifiers.new('ss','SUBSURF');s2.levels=3;s2.render_levels=3
    ne=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o)
    # складки: нависание подола, сгибы локтей и колен, лёгкая волна на рукаве
    ne.calc_normals_split() if hasattr(ne,'calc_normals_split') else None
    zE=SHOULDER_Z-.33
    for v in ne.vertices:
        n=v.normal;x,y,z=v.co;d=0
        if HIP_Z-.01<z<HIP_Z+.15 and abs(x)<.30:d+=.013*ss(1-abs(z-(HIP_Z+.04))/.11)*(1 if z>HIP_Z else .0)          # нависание
        if abs(x)>.22 and abs(z-zE)<.09:d+=.006*math.sin((z-zE)*60)*ss(1-abs(z-zE)/.09)                               # складки локтя
        if abs(x)>.22 and HIP_Z<z<SHOULDER_Z-.45:d+=.0035*math.sin(z*38+x*9)                                         # мягкая волна рукава
        if abs(x)<.17 and z<.45 and z>.34:d+=.0035*math.sin(z*70)*(1 if y<0 else .4)                                 # колено
        if d:v.co=v.co+n*d
    b=obj(ne,'body',[HOOD,SKIN,PANTS])
    for p in ne.polygons:
        c=p.center
        if c.z>NECK_Z+.02 and abs(c.x)<.08:m=1
        elif c.z<HIP_Z-.012:m=2
        else:m=0
        p.material_index=m
    return b
def head():
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=192,v_segments=120,radius=1)
    for v in bm.verts:
        x,y,z=v.co
        if z<0:                                  # мягкая челюсть: щёки полнее, подбородок аккуратный
            x*=1+z*.10-.03*math.sin(abs(z)*3.1)*0;y*=1+z*.03;z*=1.02
        w=math.exp(-((z+.25)/.35)**2)*.035;x*=1+w      # скулы
        v.co=Vector((x*HR[0],y*HR[1],z*HR[2]))+HC
    me=bpy.data.meshes.new('head');bm.to_mesh(me);bm.free();return obj(me,'head',[SKIN])
def ray(h,x,z,off=0):
    hit,loc,n,_=h.ray_cast((x,-3,z),(0,1,0));return (loc+n*off) if hit else Vector((x,-.27,z))
def tube(pts,th,mat,taper=None,noink=True,res=4):
    cu=bpy.data.curves.new('t','CURVE');cu.dimensions='3D';cu.bevel_depth=th;cu.bevel_resolution=res;cu.use_fill_caps=True
    sp=cu.splines.new('BEZIER' if False else 'POLY');sp.points.add(len(pts)-1)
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
# ===== лицо =====
EXPR_T={'calm':dict(eye='open',lid=.0,br=(0,0),mouth='smile'),'joy':dict(eye='happy',br=(0,.008),mouth='open'),'sad':dict(eye='open',lid=.25,br=(-.6,.006),mouth='frown'),
        'angry':dict(eye='open',lid=.35,br=(.7,-.006),mouth='frown'),'shock':dict(eye='wide',br=(0,.02),mouth='o'),'sleep':dict(eye='closed',br=(0,0),mouth='smile')}
def face(h,ex):
    E=EXPR_T[ex];P=[];ez=HC.z-.07;exx=.077
    for s in(-1,1):
        x=s*exx;k=1.25 if E['eye']=='wide' else 1.0
        if E['eye'] in('open','wide'):
            c=ray(h,x,ez,.0)
            P.append(blob('scl',c+Vector((0,.004,0)),(.034*k,.010,.043*k),SCL,32,True))
            P.append(blob('irO',c+Vector((s*-.002,-.004,-.002)),(.0275*k,.008,.0355*k),IRO,32,True))
            P.append(blob('irI',c+Vector((s*-.002,-.0075,-.003)),(.0205*k,.006,.0275*k),IRI,32,True))
            P.append(blob('pup',c+Vector((s*-.002,-.0105,-.003)),(.0115*k,.005,.0165*k),PUP,24,True))
            P.append(blob('hl',c+Vector((s*-.002-.009,-.013,.01)),(.0062,.004,.0075),HLM,12,True))
            P.append(blob('hl2',c+Vector((s*-.002+.008,-.012,-.011)),(.0028,.003,.0032),HLM,10,True))
            lidk=E.get('lid',0)
            # верхнее веко — густая линия с «хвостиком»
            P.append(tube(arcp(h,x,ez-.005+lidk*.02,.036*k,.046*k,18,158,12,.004)+[ray(h,x+s*.043,ez+.008,.004)],.0042,INKM,taper=[(0,.55),(.45,1),(1,.2)]))
            P.append(tube(arcp(h,x,ez,.033*k,.043*k,210,330,8,.003),.0017,SKIN_D))           # нижнее веко, едва заметное
            if lidk>0:P.append(blob('lidshade',c+Vector((0,-.006,.032)),(.036,.007,.012*(1+lidk*2)),SKIN_D,24,True))
        elif E['eye']=='happy':P.append(tube(arcp(h,x,ez-.008,.037,.03,20,160,12,.004),.0048,INKM,taper=[(0,.5),(.5,1),(1,.3)]))
        else:P.append(tube(arcp(h,x,ez+.012,.037,.026,205,335,12,.004),.0048,INKM,taper=[(0,.4),(.5,1),(1,.4)]))
        t,r=E['br'];bz=ez+.075+r
        P.append(tube([ray(h,s*(exx-.036),bz-t*.016,.004),ray(h,s*(exx-.01),bz+.004-t*.004,.004),ray(h,s*(exx+.022),bz+.006,.004),ray(h,s*(exx+.048),bz+t*.009,.004)],.0046,BROW,taper=[(0,.55),(.4,1),(1,.35)]))
        P.append(blob('cheek',ray(h,s*.152,HC.z-.115,.0),(.034,.008,.022),BLUSH,24,True))
    # нос: объёмный кончик + мягкие крылья
    np_=ray(h,0,HC.z-.125,.0)
    P.append(blob('nosetip',np_+Vector((0,-.004,0)),(.017,.014,.0125),SKIN,24))
    for s in(-1,1):P.append(blob('nostril',np_+Vector((s*.013,.0,-.004)),(.0085,.008,.007),SKIN_D,16))
    P.append(tube([ray(h,0,HC.z-.07,.002),ray(h,0,HC.z-.105,.0035)],.0028,SKIN_D,taper=[(0,.2),(1,.8)]))
    mz=HC.z-.178;m=E['mouth']
    if m=='smile':
        P.append(tube(arcp(h,0,mz+.022,.034,.024,212,328,14,.003),.0036,INKM,taper=[(0,.3),(.5,1),(1,.3)]))
        for s in(-1,1):P.append(tube(arcp(h,s*.034,mz+.012,.007,.007,60+(0 if s>0 else 60),200+(0 if s>0 else 60),5,.002),.0019,INKM))
        P.append(blob('lip',ray(h,0,mz-.012,.0),(.018,.006,.007),LIP,20,True))
    elif m=='frown':
        P.append(tube(arcp(h,0,mz-.02,.03,.02,35,145,14,.003),.0036,INKM,taper=[(0,.3),(.5,1),(1,.3)]));P.append(blob('lip',ray(h,0,mz-.036,.0),(.016,.006,.006),LIP,20,True))
    elif m=='open':
        P.append(blob('cav',ray(h,0,mz,.0),(.036,.008,.024),MOUTHM,32,True));P.append(blob('tg',ray(h,0,mz-.012,.001),(.019,.006,.009),TONG,20,True))
        P.append(tube(arcp(h,0,mz+.018,.038,.026,200,340,14,.003),.0036,INKM,taper=[(0,.3),(.5,1),(1,.3)]))
    elif m=='o':P.append(blob('cav',ray(h,0,mz-.004,.0),(.015,.008,.021),MOUTHM,24,True));P.append(tube(arcp(h,0,mz-.004,.019,.026,0,360,16,.003),.003,INKM))
    return P
# ===== волосы: объёмная причёска из крупных прядей =====
def lock(path,w0,th,mat,name='lock',prof=None,sides=10):
    """объёмная прядь: эллиптическое сечение вдоль плавного пути, округлый кончик"""
    n=len(path);bm=bmesh.new();rings=[]
    def Wd(t):return w0*(prof(t) if prof else (min(1,.55+t*1.2)*(1-ss((t-.6)/.4)*.8)))
    for i,p in enumerate(path):
        t=i/(n-1);tan=(path[min(i+1,n-1)]-path[max(i-1,0)]).normalized();side=tan.cross(Vector((0,0,1)))
        if side.length<.2:side=tan.cross(Vector((0,1,0)))
        side.normalize();nrm=side.cross(tan).normalized();w=Wd(t);tt=th*(1-.75*t**3)
        rings.append([bm.verts.new(Vector(p)+side*math.cos(a)*w+nrm*math.sin(a)*tt) for a in [q*math.tau/sides for q in range(sides)]])
    for i in range(n-1):
        for q in range(sides):bm.faces.new((rings[i][q],rings[i][(q+1)%sides],rings[i+1][(q+1)%sides],rings[i+1][q]))
    bm.faces.new(rings[0]);bm.faces.new(rings[-1][::-1])
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=obj(me,name,[mat])
    sd=o.modifiers.new('ss','SUBSURF');sd.levels=2;sd.render_levels=2;return o
def sphpt(az,el,r=1.0,off=.0):
    """точка на поверхности головы: az (0=вперёд, + вправо), el (0=экватор, + вверх), в радианах"""
    a=math.radians(az);e=math.radians(el)
    return HC+Vector((math.sin(a)*math.cos(e)*(HR[0]+off),-math.cos(a)*math.cos(e)*(HR[1]+off),math.sin(e)*(HR[2]+off)))
def hair_old(h):
    parts=[]
    # 1) объёмная база-шапка (выше линии роста, с толщиной)
    bm=bmesh.new();bm.from_mesh(h.data)
    def cond(p):
        t=max(ss((p.y+.20)/.16),ss((abs(p.x)-.17)/.10))
        return p.z>HC.z+.12-.19*t
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not cond(v.co)],context='VERTS')
    def cz(p):
        t=max(ss((p.y+.20)/.16),ss((abs(p.x)-.17)/.10));return HC.z+.12-.19*t
    for e in bm.edges:
        if len(e.link_faces)==1:
            for v in e.verts:v.co.z=cz(v.co)
    for v in bm.verts:
        n=(v.co-HC).normalized();v.co=v.co+n*.020
    me=bpy.data.meshes.new('hairbase');bm.to_mesh(me);bm.free();o=obj(me,'hairbase',[HAIR]);sd=o.modifiers.new('s','SOLIDIFY');sd.thickness=.018;sd.offset=-1;parts.append(o)
    random.seed(11)
    # 2) крупные пряди: чёлка (веером слева направо), боковые, макушка, затылок
    def arcpath(az0,el0,az1,el1,lift,n=9,off=.0):
        pts=[]
        for i in range(n):
            t=i/(n-1);az=az0+(az1-az0)*t;el=el0+(el1-el0)*t
            pts.append(sphpt(az,el,off=.026+lift*math.sin(math.pi*min(1,t*1.1))))
        return pts
    fr=[(-46,62,-62,18),(-30,66,-40,22),(-14,68,-14,26),(2,68,12,24),(18,66,34,18),(34,62,56,12),(48,56,70,6)]
    for i,(a0,e0,a1,e1) in enumerate(fr):
        p=arcpath(a0,e0,a1,e1,.018)
        parts.append(lock(p,.072+.006*(i%2),.03,HAIR_L if i%3==0 else HAIR,'fringe'))
    # боковые (закрывают верх ушей) и баки
    for s in(-1,1):
        for k,(a0,e0,a1,e1) in enumerate([(s*84,52,s*98,2),(s*70,60,s*92,-10)]):
            parts.append(lock(arcpath(a0,e0,a1,e1,.016),.055,.026,HAIR if k==0 else HAIR_D,'side'))
    # макушка: три объёмные пряди, загнутые назад и вбок (без шипов)
    for i,(az,el0,az1,el1) in enumerate([(-26,78,-70,60),(8,84,40,66),(34,74,86,52),(-4,88,-4,68)]):
        pts=arcpath(az,el0,az1,el1,.05)
        parts.append(lock(pts,.058,.03,HAIR_L if i==1 else HAIR,'crown'))
    # затылок
    for i,(az,el0,az1,el1) in enumerate([(160,60,150,-6),(190,62,200,-8),(130,64,126,-2),(-130,64,-128,-2),(-160,60,-152,-6)]):
        parts.append(lock(arcpath(az,el0,az1,el1,.012),.06,.026,HAIR_D if i%2 else HAIR,'back'))
    for s in(-1,1):parts.append(blob('ear',Vector((s*HR[0]*.995,.0,HC.z-.035)),(.02,.034,.046),SKIN,32,rot=(0,0,s*.2)))
    return parts

def shell(h,cond,off,mat,bump=None,thick=.016,name='shell'):
    bm=bmesh.new();bm.from_mesh(h.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not cond(v.co)],context='VERTS')
    for v in bm.verts:
        n=(v.co-HC).normalized();v.co=v.co+n*(off+(bump(v.co) if bump else 0))
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=obj(me,name,[mat]);sd=o.modifiers.new('s','SOLIDIFY');sd.thickness=thick;sd.offset=-1
    return o
def hair(h):
    P=[];ZC=HC.z+.14
    # шапка: купол + ребристый отворот, чуть сдвинута назад
    P.append(shell(h,lambda p:p.z>ZC,.030,BEAN,lambda p:.0025*math.cos(46*math.atan2(p.y,p.x)),.02,'beanie'))
    P.append(shell(h,lambda p:ZC-.085<p.z<=ZC+.002,.042,BEAN_D,lambda p:.0045*math.cos(46*math.atan2(p.y,p.x)),.02,'cuff'))
    P.append(blob('pom',HC+Vector((0,.02,HR[2]*.99+.03)),(.045,.045,.04),BEAN_D,24))
    def arcpath(az0,el0,az1,el1,lift,n=9):
        return [sphpt(az0+(az1-az0)*i/(n-1),el0+(el1-el0)*i/(n-1),off=.022+lift*math.sin(math.pi*min(1,i/(n-1)*1.1))) for i in range(n)]
    # чёлка: рваные разноцветные пряди из-под отворота, концы острее и в разные стороны
    fr=[(-54,16,-64,-12),(-40,16,-48,-5),(-26,16,-16,-8),(-11,16,-3,2),(4,16,18,-6),(19,16,33,-2),(33,16,47,-12),(47,14,66,-10)]
    for i,(a0,e0,a1,e1) in enumerate(fr):
        P.append(lock(arcpath(a0,e0,a1,e1,.012),.07+.006*(i%2),.024,[HAIR,HAIR_L,HAIR_D][i%3],'fringe',prof=lambda t:min(1,.7+t)*(1-ss((t-.45)/.55)*.9)))
    # боковые пряди поверх ушей и висков
    for s in(-1,1):
        for k,(a0,e0,a1,e1) in enumerate([(s*78,14,s*92,-26),(s*66,16,s*88,-12),(s*96,10,s*104,-30)]):
            P.append(lock(arcpath(a0,e0,a1,e1,.012),.05,.022,[HAIR,HAIR_D,HAIR_L][k],'side',prof=lambda t:min(1,.8+t)*(1-ss((t-.5)/.5)*.85)))
    # затылок под шапкой
    for i,(az,az1) in enumerate([(150,146),(172,176),(194,198),(-150,-146),(-172,-176),(130,126),(-130,-126)]):
        P.append(lock(arcpath(az,12,az1,-18,.012),.058,.024,[HAIR_D,HAIR][i%2],'back',prof=lambda t:min(1,.8+t)*(1-ss((t-.5)/.5)*.85)))
    for s in(-1,1):P.append(blob('ear',Vector((s*HR[0]*.99,.0,HC.z-.035)),(.02,.034,.046),SKIN,32,rot=(0,0,s*.2)))
    return P
# ===== кисть: ладонь, 4 пальца и большой палец (обобщённо, мягко) =====
def hand(side,pos):
    P=[];s=side
    P.append(blob('palm',pos,(.052,.036,.056),SKIN,32))
    for i,fx in enumerate((-.03,-.01,.01,.03)):
        L=.050-abs(fx)*.4;f=capsule('fing',pos+Vector((fx*1.0,-.008,-.06)),.0135,L,SKIN,rot=(math.radians(-14),0,0));P.append(f)
    th=capsule('thumb',pos+Vector((-s*.055,-.018,-.015)),.016,.045,SKIN,rot=(math.radians(-18),0,math.radians(-s*28)));P.append(th)
    return P
def clothes(bd):
    parts=[]
    def ring(name,z,rx,ry,th,mat,tilt=0,cx=0,cy=0):
        tr=bpy.data.curves.new(name,'CURVE');tr.dimensions='3D';tr.bevel_depth=th;tr.bevel_resolution=8
        sp=tr.splines.new('POLY');sp.points.add(47);sp.use_cyclic_u=True
        for i,p in enumerate(sp.points):a=i/48*math.tau;p.co=(math.cos(a)*rx,math.sin(a)*ry,0,1)
        o=bpy.data.objects.new(name,tr);sc.collection.objects.link(o);o.data.materials.append(mat);o.location=(cx,cy,z);o.rotation_euler=(math.radians(tilt),0,0);return o
    parts.append(ring('collar',NECK_Z+.012,.098,.085,.026,HOOD_D,-8))                # воротник
    hb=ring('hoodback',NECK_Z-.015,.135,.085,.05,HOOD,18,0,.045);parts.append(hb)     # опущенный капюшон
    parts.append(ring('hem',HIP_Z+.012,.232,.158,.03,HOOD_D))                         # ребристый подол
    for s,n in((-1,'L'),(1,'R')):parts.append(ring('cuff'+n,HIP_Z+.075,.082,.077,.022,HOOD_D,0,s*.305,-.02))   # манжеты
    # карман: объёмная рамка + линия шва + «губа» проёма
    hit,loc,nn,_=bd.ray_cast((0,-2,HIP_Z+.22),(0,1,0));pos=(loc+Vector((0,.003,0))) if hit else Vector((0,-.16,HIP_Z+.22))
    bmx=bmesh.new();bmesh.ops.create_cube(bmx,size=1);mex=bpy.data.meshes.new('pk');bmx.to_mesh(mex);bmx.free();pk=obj(mex,'pocket',[HOOD_L]);pk.location=pos;pk.scale=(.30,.026,.16)
    bv=pk.modifiers.new('b','BEVEL');bv.width=.3;bv.segments=4;pk.modifiers.new('ss','SUBSURF').levels=2;parts.append(pk)
    pts=[Vector((pos.x+x,pos.y-.016,pos.z+.075)) for x in (-.15,-.075,0,.075,.15)]
    parts.append(tube(pts,.004,HOOD_D,noink=False))
    # шнурки
    for s in(-1,1):
        pp=[]
        for t in range(7):
            z=NECK_Z-.02-.045*t;hit,lc,nm,_=bd.ray_cast((s*(.05+.008*t),-2,z),(0,1,0));pp.append((lc+nm*.007) if hit else Vector((s*.05,-.14,z)))
        parts.append(tube(pp,.0062,pbr(0xf3f0e6,.7),res=5,noink=False));parts.append(blob('aglet',pp[-1]+Vector((0,-.002,-.01)),(.0075,.0075,.016),pbr(0xf3f0e6,.5),12))
    # штанины: манжеты у щиколоток; кроссовки
    for s,n in((-1,'L'),(1,'R')):
        parts.append(ring('pcuff'+n,.115,.078,.077,.02,PANTS_D,0,s*.105,0))
        x=s*.105
        sh=blob('shoe',Vector((x,-.075,.062)),(.088,.205,.062),SHOE,40);parts.append(sh)
        parts.append(blob('toecap',Vector((x,-.19,.055)),(.082,.085,.052),SHOE,32))
        parts.append(blob('sole',Vector((x,-.075,.016)),(.093,.215,.02),SOLE,40))
        parts.append(blob('tongue',Vector((x,-.03,.108)),(.045,.05,.03),SHOE_A,24,rot=(math.radians(-25),0,0)))
        parts.append(blob('stripe',Vector((x,-.075,.075)),(.0905,.12,.012),SHOE_A,24))
        parts.append(blob('heel',Vector((x,.07,.07)),(.052,.04,.04),SHOE_A,24))
    return parts
bd=body();hd=head();fc=face(hd,EXPR);hr=hair(hd);cl=clothes(bd)
hands=[]
for s in(-1,1):hands+=hand(s,Vector((s*.305,-.025,HIP_Z-.035)))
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
bone_parent([hd]+fc+hr,'head');bone_parent([c for c in cl if c.name.startswith(('collar','hoodback'))],'neck')
bone_parent([c for c in cl if c.name.startswith(('pocket','hem','t','aglet'))and not c.name.startswith(('toecap','tongue'))],'spine')
for s,n in((-1,'L'),(1,'R')):
    bone_parent([c for c in cl if c.name.startswith(('shoe','sole','toecap','tongue','heel','pcuff')) and ((c.location.x<0)==(s<0))],'shin'+n)
    bone_parent([c for c in cl if c.name==('cuff'+n)]+[h_ for h_ in hands if ((h_.location.x<0)==(s<0))],'larm'+n)
# ===== сцена: мягкий кинематографичный свет, контактные тени =====
bpy.ops.mesh.primitive_plane_add(size=40);fl=bpy.context.object;fl.is_shadow_catcher=True;NOINK.append(fl)
def area(loc,e,col,size,tgt=(0,0,1.0)):
    ld=bpy.data.lights.new('a','AREA');ld.energy=e;ld.color=col;ld.size=size;o=bpy.data.objects.new('a',ld);o.location=loc;sc.collection.objects.link(o)
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-4.2,-5.6,5.0),650,(1,.93,.84),5.0);area((5.5,-3.5,2.4),200,(.78,.86,1),4.0);area((3.0,5.0,4.2),450,(1,.9,.8),3.5)
w=bpy.data.worlds.new('w');w.use_nodes=True;sc.world=w;b=w.node_tree.nodes['Background'];b.inputs['Color'].default_value=(*srgb(0xd8ccb8),1);b.inputs[1].default_value=.6
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;cam.lens=60
V={'front':((0,-5.0,1.0),(0,0,1.0)),'three':((2.6,-4.4,1.1),(0,0,1.0)),'side':((5.0,0,1.0),(0,0,1.0)),'head':((.8,-2.5,1.78),(0,0,1.72)),'headf':((0,-2.3,1.76),(0,0,1.72)),'hand':((.9,-1.9,.8),(-.15,-.02,.75))}
loc,look=V[VIEW];co.location=loc;co.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
coll=bpy.data.collections.new('NoInk');sc.collection.children.link(coll)
for o in NOINK:
    for c in list(o.users_collection):c.objects.unlink(o)
    coll.objects.link(o)
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=SAMPLES;sc.cycles.use_denoising=True;sc.cycles.max_bounces=4;sc.cycles.sample_clamp_indirect=3
sc.render.resolution_x=RES;sc.render.resolution_y=RES;sc.view_settings.view_transform='Standard';sc.render.filepath=OUT
if OUTLINE:
    sc.render.use_freestyle=True;sc.render.line_thickness=1.3
    vl=sc.view_layers[0];vl.use_freestyle=True;ls=vl.freestyle_settings.linesets.new('ink');ls.select_silhouette=True;ls.select_border=True;ls.select_crease=False
    ls.select_by_collection=True;ls.collection=coll;ls.collection_negation='EXCLUSIVE';ls.linestyle.color=srgb(0x2a1a2a);ls.linestyle.thickness=1.8
bpy.ops.render.render(write_still=True);print('done',OUT)
