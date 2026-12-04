# Персонаж v2: те же пропорции референса, повышено качество исполнения (лицо, волосы-пряди, одежда, кисти, обувь, материалы, свет).
import bpy, bmesh, math, sys, random
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def arg(k,d=None):
    for a in argv:
        if a.startswith(k+'='):return a.split('=',1)[1]
    return d
OUT=arg('out','/tmp/r.png');VIEW=arg('view','front');SAMPLES=int(arg('s','32'));RES=int(arg('res','1000'));OUTLINE=arg('ol','1')=='1'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
H=2.0;LEG=.38*H;TORSO=.33*H;NECK=.03*H;HEAD_D=.30*H
HIP_Z=LEG;SHOULDER_Z=LEG+TORSO-.07;NECK_Z=LEG+TORSO

def sh(h,k):
    c=[(h>>16)&255,(h>>8)&255,h&255];c=[int(v+(255-v)*k) if k>0 else int(v*(1+k)) for v in c];return (c[0]<<16)|(c[1]<<8)|c[2]
CAST={ # персонажи каста: цвета, причёска, выражение
 'tema':dict(hood=0xd81f28,pants=0x2a2426,shoe=0xe3232c,hair=0x6e3c22,hairL=0xb8703e,hairD=0x4a2414,style='messy',expr='joy'),
 'aya': dict(hood=0xe9dccb,pants=0x353b66,shoe=0xf6f2ea,hair=0xb5451c,style='long',expr='sleep',pocket=False),
 'glasses':dict(hood=0x55657f,pants=0x2a2f3c,shoe=0x6a4228,hair=0xcfcfd6,style='cap',expr='angry',glasses=True),
 'blonde':dict(hood=0x8a5acb,pants=0xeee6dc,shoe=0xc2b5ee,hair=0xe3b04b,style='bob',expr='cheer',iris=(0x1f5e3c,0x3fae72)),
 'beanie':dict(hood=0x2f9a78,pants=0x30303c,shoe=0xf6f2ea,hair=0x1b1a24,style='beanie',beanie=0x3a7be8,expr='sad'),
}
S=CAST[arg('char','tema')];EXPR=arg('expr',S['expr'])
HXM,HXL,HXD=S['hair'],S.get('hairL',sh(S['hair'],.35)),S.get('hairD',sh(S['hair'],-.4))
HC=Vector((0,0,NECK_Z+NECK+HEAD_D/2+.025));HR=(HEAD_D/2*1.08,HEAD_D/2*.96,HEAD_D/2*.99)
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
SKIN=pbr(0xf6ece0,.55,sss=.30,sheen=.12,spec=.25,name='skin');SKIN_D=pbr(0xd9c3b1,.6,sss=.1,name='skinD');HSKIN=SKIN
HOOD=pbr(S['hood'],.86,sheen=.25,name='hoodie');HOOD_D=pbr(sh(S['hood'],-.18),.88,sheen=.4,name='hoodieD');HOOD_L=pbr(sh(S['hood'],.12),.86,sheen=.5,name='hoodieL')
PANTS=pbr(S['pants'],.84,sheen=.4,name='pants');PANTS_D=pbr(sh(S['pants'],-.25),.86,name='pantsD');SHOE=pbr(S['shoe'],.62,name='shoe');SOLE=pbr(0xd9d1c4,.7,name='sole');SHOE_A=pbr(sh(S['shoe'],-.2),.7,name='shoeA')
HAIR=pbr(HXM,.55,sheen=.25,spec=.3,name='hair');HAIR_L=pbr(HXL,.55,sheen=.25,spec=.3,name='hairL');HAIR_D=pbr(HXD,.6,name='hairD');BEAN=pbr(S.get('beanie',0x3a7be8),.9,sheen=.6,name='beanie');BEAN_D=pbr(sh(S.get('beanie',0x3a7be8),-.15),.9,sheen=.5,name='cuff')
INKM=pbr(0x1a1226,.5,name='ink');BROW=pbr(S.get('brow',sh(HXD,-.1)),.6,name='brow')
SCL=pbr(0xfdfaf6,.35,spec=.3,name='sclera');IRO=pbr(S.get('iris',(0x15101e,0x2a2038))[0],.4,name='irisO');IRI=pbr(S.get('iris',(0x15101e,0x2a2038))[1],.4,name='irisI');PUP=pbr(0x0a0710,.3,name='pupil')
HLM=pbr(0xffffff,.2,name='hl');HLM.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,1,1,1);HLM.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=2.2
TEAL=pbr(0x2fb59a,.8,sheen=.4,name='teal');WHITE=pbr(0xf6f2ec,.62,name='white');MLINE=pbr(0x3a1a28,.5,name='mline');MOUTHM=pbr(0x7d2233,.5,name='mouth');TONG=pbr(0xd9607a,.55,name='tongue');BLUSH=pbr(0xf7b3a8,.8,sss=.2,name='blush');LIP=pbr(0xd98f84,.55,sss=.15,name='lip')

def zmix(m1,m2,zb,attr='zh',skin=None):
    """худи выше zb, штаны ниже: граница считается по интерполированному атрибуту вершин, поэтому она ровная при любой сетке"""
    m=bpy.data.materials.new('hoodpants');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=nt.nodes;L=nt.links
    out=N.new('ShaderNodeOutputMaterial');mx=N.new('ShaderNodeMixShader');L.new(mx.outputs[0],out.inputs[0])
    if skin is not None:
        mx2=N.new('ShaderNodeMixShader');L.new(mx2.outputs[0],out.inputs[0]);L.new(mx.outputs[0],mx2.inputs[1])
        a2=N.new('ShaderNodeAttribute');a2.attribute_name='nk';r2=N.new('ShaderNodeMapRange');r2.inputs[1].default_value=-.0015;r2.inputs[2].default_value=.0015
        L.new(a2.outputs['Fac'],r2.inputs['Value']);L.new(r2.outputs[0],mx2.inputs[0])
        b2=N.new('ShaderNodeBsdfPrincipled');sb=skin.node_tree.nodes['Principled BSDF']
        for k in sb.inputs:
            if k.name in b2.inputs and hasattr(k,'default_value') and k.name not in('Normal','Tangent'):
                try:b2.inputs[k.name].default_value=k.default_value
                except Exception:pass
        L.new(b2.outputs[0],mx2.inputs[2])
    at=N.new('ShaderNodeAttribute');at.attribute_name=attr;mr=N.new('ShaderNodeMapRange');mr.clamp=True
    mr.inputs[1].default_value=zb-.0012;mr.inputs[2].default_value=zb+.0012;L.new(at.outputs['Fac'],mr.inputs['Value']);L.new(mr.outputs[0],mx.inputs[0])
    for i,src in enumerate((m2,m1)):
        b=N.new('ShaderNodeBsdfPrincipled');sb=src.node_tree.nodes['Principled BSDF']
        for k in sb.inputs:
            if k.name in b.inputs and hasattr(k,'default_value') and k.name not in('Normal','Tangent'):
                try:b.inputs[k.name].default_value=k.default_value
                except Exception:pass
        L.new(b.outputs[0],mx.inputs[i+1])
    return m
def ss(t):
    t=max(0,min(1,t));return t*t*(3-2*t)
# ===== тело одним мешем + складки =====
def body():
    sk=[('pelvis',(0,0,HIP_Z+.06),(.225,.15)),('chest',(0,0,SHOULDER_Z-.10),(.235,.15)),('neck',(0,0,NECK_Z+.07),(.062,.058)),
     ('clL',(-.16,0,SHOULDER_Z),(.095,.10)),('shL',(-.275,0,SHOULDER_Z-.045),(.098,.098)),('uaL',(-.298,.004,SHOULDER_Z-.19),(.088,.088)),('elL',(-.305,.008,SHOULDER_Z-.33),(.078,.078)),('faL',(-.306,-.006,SHOULDER_Z-.45),(.073,.073)),('haL',(-.305,-.02,HIP_Z+.04),(.066,.066)),
     ('clR',(.16,0,SHOULDER_Z),(.095,.10)),('shR',(.275,0,SHOULDER_Z-.045),(.098,.098)),('uaR',(.298,.004,SHOULDER_Z-.19),(.088,.088)),('elR',(.305,.008,SHOULDER_Z-.33),(.078,.078)),('faR',(.306,-.006,SHOULDER_Z-.45),(.073,.073)),('haR',(.305,-.02,HIP_Z+.04),(.066,.066)),
     ('hipL',(-.105,0,HIP_Z+.02),(.105,.10)),('knL',(-.105,0,.40),(.092,.092)),('anL',(-.105,0,.05),(.098,.098)),
     ('hipR',(.105,0,HIP_Z+.02),(.105,.10)),('knR',(.105,0,.40),(.092,.092)),('anR',(.105,0,.05),(.098,.098))]
    ix={n:i for i,(n,_,_) in enumerate(sk)}
    ed=[('pelvis','chest'),('chest','neck'),('chest','clL'),('clL','shL'),('shL','uaL'),('uaL','elL'),('elL','faL'),('faL','haL'),('chest','clR'),('clR','shR'),('shR','uaR'),('uaR','elR'),('elR','faR'),('faR','haR'),('pelvis','hipL'),('hipL','knL'),('knL','anL'),('pelvis','hipR'),('hipR','knR'),('knR','anR')]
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
    bmc=bmesh.new();bmc.from_mesh(ne)
    bmesh.ops.delete(bmc,geom=[v for v in bmc.verts if (abs(v.co.x)>.25 and v.co.z<HIP_Z+.035) or v.co.z<.07],context='VERTS')
    for v in bmc.verts:
        x,y,z=v.co
        if abs(x)>.255 and z<HIP_Z+.105:                       # рукав: ребристая манжета, плотно облегает запястье
            sg=1 if x>0 else -1;cx=sg*.305;cy=-.02;dx=x-cx;dy=y-cy
            f=1-.17*ss((HIP_Z+.105-z)/.07);f*=1+.025*math.cos(22*math.atan2(dy,dx))*ss((HIP_Z+.10-z)/.02)+.03*math.exp(-((z-(HIP_Z+.108))/.011)**2)
            v.co=Vector((cx+dx*f,cy+dy*f,z))
        elif abs(x)<.25 and .07<z<.17:                         # штанина: чуть собирается к щиколотке, без колец
            sg=1 if x>0 else -1;cx=sg*.105;f=1-.085*ss((.17-z)/.09)
            v.co=Vector((cx+(x-cx)*f,y*f,z))
        elif abs(x)<.25 and HIP_Z-.012<=z<HIP_Z+.055:          # подол худи: ребристая кромка из ткани
            n=(v.co-Vector((0,0,z))).normalized() if (x or y) else Vector((0,-1,0))
            v.co=v.co+n*.007*ss(min((z-(HIP_Z-.012))/.012,(HIP_Z+.055-z)/.02))
    for v in bmc.verts:                                          # ровная линия подола: вершины у границы штаны/худи ложатся на одну высоту
        if abs(v.co.x)<.25 and abs(v.co.z-(HIP_Z-.012))<.007:v.co.z=HIP_Z-.012
    bmesh.ops.recalc_face_normals(bmc,faces=bmc.faces)
    bmc.to_mesh(ne);bmc.free()
    at=ne.attributes.new('zh','FLOAT','POINT')
    for i,v in enumerate(ne.vertices):at.data[i].value=v.co.z
    an=ne.attributes.new('nk','FLOAT','POINT')
    for i,v in enumerate(ne.vertices):an.data[i].value=v.co.z-(NECK_Z+.012)-3*max(0,abs(v.co.x)-.075)
    b=obj(ne,'body',[zmix(HOOD,PANTS,HIP_Z-.012,skin=SKIN),SKIN,PANTS,HOOD_D])
    for p in ne.polygons:
        c=p.center
        if False:m=1
        elif c.z<.0:m=2
        else:m=0
        p.material_index=m
    return b
def head():
    """мультяшная голова: широкий свод черепа, полные щёки, сужающаяся челюсть и небольшой выдвинутый подбородок"""
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=192,v_segments=120,radius=1)
    for v in bm.verts:
        x,y,z=v.co;low=max(0,-z);jaw=ss(max(0,(low-.22)/.78))
        if z<0:                                              # нижняя часть: квадратнее (суперэллипс), а не конус
            rs=math.sqrt(max(1e-6,1-z*z));rt=(1-abs(z)**2.5)**(1/2.5);k=1+(rt/rs-1)*.85;x*=k;y*=k
        ch=math.exp(-((z+.30)/.26)**2)                      # щёки
        x*=1-.05*jaw+.04*ch+.02*ss(max(0,z))
        y*=1-.05*jaw+.03*ch
        if y>0 and z>0:y*=1+.04*z                           # затылок
        y-=.02*jaw*(1-min(1,abs(x)*1.3))                    # подбородок чуть вперёд
        v.co=Vector((x*HR[0],y*HR[1],z*HR[2]))+HC
    me=bpy.data.meshes.new('head');bm.to_mesh(me);bm.free();return obj(me,'head',[HSKIN])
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
        'angry':dict(eye='open',lid=.35,br=(.7,-.006),mouth='frown'),'shock':dict(eye='wide',br=(0,.02),mouth='o'),'smug':dict(eye='open',lid=.3,br=(.5,.004),mouth='smile'),'cheer':dict(eye='open',br=(0,.008),mouth='open'),'sleep':dict(eye='closed',br=(0,0),mouth='smile')}
def face(h,ex):
    E=EXPR_T[ex];P=[];ez=HC.z-.07;exx=.077
    for s in(-1,1):
        x=s*exx;k=1.25 if E['eye']=='wide' else 1.0
        if E['eye'] in('open','wide'):
            c=ray(h,x,ez,.0)
            P.append(blob('scl',c+Vector((0,.004,0)),(.034*k,.010,.043*k),SCL,32,True))
            P.append(blob('irO',c+Vector((s*-.002,-.004,-.002)),(.0315*k,.008,.0405*k),IRO,32,True))
            P.append(blob('irI',c+Vector((s*-.002,-.0075,-.003)),(.0245*k,.006,.0315*k),IRI,32,True))
            P.append(blob('pup',c+Vector((s*-.002,-.0105,-.003)),(.0145*k,.005,.0205*k),PUP,24,True))
            P.append(blob('hl',c+Vector((s*-.002-.009,-.013,.01)),(.0062,.004,.0075),HLM,12,True))
            P.append(blob('hl2',c+Vector((s*-.002+.008,-.012,-.011)),(.0028,.003,.0032),HLM,10,True))
            P.append(tube(arcp(h,x,ez,.0365*k,.0465*k,0,360,36,.003),.0022,INKM))   # контур глаза
            if S.get('glasses'):P.append(tube(arcp(h,x,ez,.056,.056,0,360,44,.012),.0034,INKM))
            lidk=E.get('lid',0)
            # верхнее веко — густая линия с «хвостиком»
            P.append(tube(arcp(h,x,ez-.005+lidk*.02,.036*k,.046*k,18,158,12,.004)+[ray(h,x+s*.043,ez+.008,.004)],.0042,INKM,taper=[(0,.55),(.45,1),(1,.2)]))
            P.append(tube(arcp(h,x,ez,.033*k,.043*k,210,330,8,.003),.0017,SKIN_D))           # нижнее веко, едва заметное
            if lidk>0:P.append(blob('lidshade',c+Vector((0,-.006,.032)),(.034,.006,.008*(1+lidk)),HSKIN,24,True))
        elif E['eye']=='happy':P.append(tube(arcp(h,x,ez-.008,.037,.03,20,160,12,.004),.0048,INKM,taper=[(0,.5),(.5,1),(1,.3)]))
        else:P.append(tube(arcp(h,x,ez+.012,.037,.026,205,335,12,.004),.0048,INKM,taper=[(0,.4),(.5,1),(1,.4)]))
        t,r=E['br'];bz=ez+.075+r
        P.append(tube([ray(h,s*(exx-.036),bz-t*.016,.004),ray(h,s*(exx-.01),bz+.004-t*.004,.004),ray(h,s*(exx+.022),bz+.006,.004),ray(h,s*(exx+.048),bz+t*.009,.004)],.0058,BROW,taper=[(0,.55),(.4,1),(1,.35)]))
        P.append(blob('cheek',ray(h,s*.152,HC.z-.115,.0),(.028,.006,.018),BLUSH,24,True))
    # нос: объёмный кончик + мягкие крылья
    np_=ray(h,0,HC.z-.125,.0)
    P.append(blob('nosetip',np_+Vector((0,-.004,0)),(.017,.014,.0125),HSKIN,24))
    P.append(tube([ray(h,0,HC.z-.07,.002),ray(h,0,HC.z-.105,.0035)],.0028,SKIN_D,taper=[(0,.2),(1,.8)]))
    mz=HC.z-.178;m=E['mouth']
    if m=='smile':
        P.append(tube(arcp(h,0,mz+.022,.034,.024,212,328,14,.003),.0036,MLINE,taper=[(0,.3),(.5,1),(1,.3)]))
        for s in(-1,1):P.append(tube(arcp(h,s*.034,mz+.012,.007,.007,60+(0 if s>0 else 60),200+(0 if s>0 else 60),5,.002),.0019,MLINE))
        P.append(blob('lip',ray(h,0,mz-.012,.0),(.018,.006,.007),LIP,20,True))
    elif m=='frown':
        P.append(tube(arcp(h,0,mz-.02,.03,.02,35,145,14,.003),.0036,MLINE,taper=[(0,.3),(.5,1),(1,.3)]));P.append(blob('lip',ray(h,0,mz-.036,.0),(.016,.006,.006),LIP,20,True))
    elif m=='open':
        P.append(blob('cav',ray(h,0,mz,.0),(.036,.008,.024),MOUTHM,32,True));P.append(blob('tg',ray(h,0,mz-.012,.001),(.019,.006,.009),TONG,20,True))
        P.append(tube(arcp(h,0,mz+.018,.038,.026,200,340,14,.003),.0036,MLINE,taper=[(0,.3),(.5,1),(1,.3)]))
    elif m=='o':P.append(blob('cav',ray(h,0,mz-.004,.0),(.015,.008,.021),MOUTHM,24,True));P.append(tube(arcp(h,0,mz-.004,.019,.026,0,360,16,.003),.003,MLINE))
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
def hair_messy(h):
    parts=[]
    # 1) объёмная база-шапка (выше линии роста, с толщиной)
    bm=bmesh.new();bm.from_mesh(h.data)
    def cond(p):
        t=max(ss((p.y+.20)/.16),ss((abs(p.x)-.17)/.10))
        return p.z>HC.z+.12-.19*t-.30*ss((p.y+.0)/.14)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not cond(v.co)],context='VERTS')
    def cz(p):
        t=max(ss((p.y+.20)/.16),ss((abs(p.x)-.17)/.10));return HC.z+.12-.19*t-.30*ss((p.y+.0)/.14)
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
    # ахоге и растрёпанные вихры на макушке
    for i,(az,el0,az1,el1) in enumerate([(-6,86,-30,70),(12,84,52,62),(-34,76,-76,52)]):
        parts.append(lock(arcpath(az,el0,az1,el1,.085),.045,.022,[HAIR_L,HAIR,HAIR_L][i],'ahoge',prof=lambda t:min(1,.8+t)*(1-ss((t-.4)/.6)*.9)))
    # затылок
    for i,(az,el0,az1,el1) in enumerate([(160,60,150,-6),(190,62,200,-8),(130,64,126,-2),(-130,64,-128,-2),(-160,60,-152,-6)]):
        parts.append(lock(arcpath(az,el0,az1,el1,.012),.06,.026,HAIR_D if i%2 else HAIR,'back'))
    for s in(-1,1):parts.append(blob('ear',Vector((s*HR[0]*.995,.0,HC.z-.035)),(.02,.034,.046),HSKIN,32,rot=(0,0,s*.2)))
    return parts

def arcpath(az0,el0,az1,el1,lift,n=9,off=.026):
    return [sphpt(az0+(az1-az0)*i/(n-1),el0+(el1-el0)*i/(n-1),off=off+lift*math.sin(math.pi*min(1,i/(n-1)*1.1))) for i in range(n)]
def base_shell(h,A,B,C,off=.02,thick=.018,mat=None,name='hairbase'):
    """объёмная база: часть головы выше линии роста, чуть выдвинутая и утолщённая"""
    def cz(p):
        t=max(ss((p.y+.20)/.16),ss((abs(p.x)-.17)/.10));return HC.z+A-B*t-C*ss((p.y+.0)/.14)
    bm=bmesh.new();bm.from_mesh(h.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<=cz(v.co)],context='VERTS')
    for e in bm.edges:
        if len(e.link_faces)==1:
            for v in e.verts:v.co.z=cz(v.co)
    for v in bm.verts:v.co=v.co+(v.co-HC).normalized()*off
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=obj(me,name,[mat or HAIR]);sd=o.modifiers.new('s','SOLIDIFY');sd.thickness=thick;sd.offset=-1;return o
def ears():
    return [blob('ear',Vector((s*HR[0]*.995,.0,HC.z-.035)),(.02,.034,.046),HSKIN,32,rot=(0,0,s*.2)) for s in(-1,1)]
def curtain(az,zend,s,wd,y_in=0.0,tuck=.0,th=.026,mat=None):
    """длинная прядь по боку/затылку: с головы вниз до zend"""
    top=sphpt(az,48,off=.03);mid=sphpt(az,0,off=.034);pts=[sphpt(az,40,off=.03),sphpt(az,12,off=.034),mid]
    for k in range(1,6):
        t=k/5;p=Vector(mid);p.z=mid.z+(zend-mid.z)*t;p.x=mid.x*(1-tuck*t);p.y=mid.y*(1-tuck*t*.6);pts.append(p)
    return lock(pts,wd,th,mat or HAIR,'curtain',prof=lambda t:min(1,.85+t)*(1-ss((t-.8)/.2)*.5))
def hair_long(h,zend,A=.10,fr_el=22,tuck=.0,part=-10):
    parts=[base_shell(h,A,.22,.35)]
    for i,az in enumerate((-66,-44,-22,0,22,44,66)):
        parts.append(lock(arcpath(az*.8+part,64,az*1.05+part*1.6,fr_el+(i%2)*3,.014),.07,.024,HAIR_L if i==3 else HAIR,'fringe',prof=lambda t:min(1,.85+t)*(1-ss((t-.55)/.45)*.7)))
    for s in(-1,1):
        for k,az in enumerate((84,96)):parts.append(curtain(s*az,zend,s,.07,tuck=tuck,mat=HAIR if k==0 else HAIR_D))
    for az in (125,150,180,210,235):parts.append(curtain(az,zend,1,.075,tuck=tuck*.8,mat=HAIR_D))
    return parts+ears()
def hair_cap(h):
    return [base_shell(h,.16,.20,.30,off=.012,thick=.012)]+ears()
def hair_beanie(h):
    ZC=HC.z+.14;def_=None
    def shell(cond,off,mat,bump,thick,name):
        bm=bmesh.new();bm.from_mesh(h.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not cond(v.co)],context='VERTS')
        for v in bm.verts:v.co=v.co+(v.co-HC).normalized()*(off+bump(v.co))
        me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=obj(me,name,[mat]);sd=o.modifiers.new('s','SOLIDIFY');sd.thickness=thick;sd.offset=-1;return o
    parts=[shell(lambda p:p.z>ZC,.030,BEAN,lambda p:.0025*math.cos(46*math.atan2(p.y,p.x)),.02,'beanie'),
           shell(lambda p:ZC-.085<p.z<=ZC+.002,.042,BEAN_D,lambda p:.0045*math.cos(46*math.atan2(p.y,p.x)),.02,'cuff'),
           base_shell(h,.08,.16,.30,off=.016,thick=.014)]
    fr=[(-54,16,-64,-12),(-40,16,-48,-5),(-26,16,-16,-8),(-11,16,-3,2),(4,16,18,-6),(19,16,33,-2),(33,16,47,-12),(47,14,66,-10)]
    for i,(a0,e0,a1,e1) in enumerate(fr):parts.append(lock(arcpath(a0,e0,a1,e1,.012),.07,.024,HAIR,'fringe',prof=lambda t:min(1,.7+t)*(1-ss((t-.45)/.55)*.9)))
    for s in(-1,1):
        for k,(a0,e0,a1,e1) in enumerate([(s*78,14,s*92,-26),(s*66,16,s*88,-12)]):parts.append(lock(arcpath(a0,e0,a1,e1,.012),.05,.022,HAIR,'side',prof=lambda t:min(1,.8+t)*(1-ss((t-.5)/.5)*.85)))
    return parts+ears()
def hair_pieces(h):
    st=S['style']
    if st=='long':return hair_long(h,NECK_Z+.01)
    if st=='bob':return hair_long(h,HC.z-.21,A=.10,fr_el=24,tuck=.12,part=8)
    if st=='cap':return hair_cap(h)
    if st=='beanie':return hair_beanie(h)
    return hair_messy(h)
# ===== кисть =====
HAIRM=None
def hair_mat():
    m=bpy.data.materials.new('hairgrad');m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links;b=N.get('Principled BSDF')
    b.inputs['Roughness'].default_value=.62;b.inputs['Sheen Weight'].default_value=.3;b.inputs['Specular IOR Level'].default_value=.25
    tc=N.new('ShaderNodeTexCoord');sp=N.new('ShaderNodeSeparateXYZ');mr=N.new('ShaderNodeMapRange');cr=N.new('ShaderNodeValToRGB')
    L.new(tc.outputs['Object'],sp.inputs[0]);L.new(sp.outputs['Z'],mr.inputs['Value'])
    mr.inputs[1].default_value=HC.z-.18;mr.inputs[2].default_value=HC.z+.52
    e=cr.color_ramp.elements;e[0].position=0;e[0].color=(*srgb(HXD),1);e[1].position=1;e[1].color=(*srgb(HXL),1)
    mid=e.new(.52);mid.color=(*srgb(HXM),1);mid.position=.52
    # лёгкие прядевые полосы по азимуту
    at=N.new('ShaderNodeMath');at.operation='ARCTAN2';L.new(sp.outputs['X'],at.inputs[0]);L.new(sp.outputs['Y'],at.inputs[1])
    wv=N.new('ShaderNodeMath');wv.operation='SINE';mm=N.new('ShaderNodeMath');mm.operation='MULTIPLY';mm.inputs[1].default_value=14;L.new(at.outputs[0],mm.inputs[0]);L.new(mm.outputs[0],wv.inputs[0])
    ad=N.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';ad.inputs[1].default_value=.05;L.new(wv.outputs[0],ad.inputs[0]);L.new(mr.outputs[0],ad.inputs[2])
    L.new(ad.outputs[0],cr.inputs[0]);L.new(cr.outputs[0],b.inputs['Base Color']);return m
def hair(h):
    pieces=hair_pieces(h);ears=[p for p in pieces if p.name.startswith(('ear','beanie','cuff'))];rest=[p for p in pieces if not p.name.startswith(('ear','beanie','cuff'))]
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();bm=bmesh.new()
    for o in rest:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(o.matrix_world);bm.from_mesh(me);bpy.data.meshes.remove(me)
    for o in rest:bpy.data.objects.remove(o)
    me=bpy.data.meshes.new('hairraw');bm.to_mesh(me);bm.free();t=bpy.data.objects.new('hairraw',me);sc.collection.objects.link(t)
    rm=t.modifiers.new('rm','REMESH');rm.mode='VOXEL';rm.voxel_size=.0065;rm.use_smooth_shade=True
    sm=t.modifiers.new('sm','SMOOTH');sm.factor=.55;sm.iterations=10
    bpy.context.view_layer.update();fin=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(t)
    ho=obj(fin,'hair',[hair_mat()]);return [ho]+ears
def hand(side,pos):
    """кисть одним мешем (Skin+Subsurf): круглая ладонь, 4 слегка разведённых пальца из 3 суставов, большой палец отходит от ладони"""
    s=side;V=[('wr',(0,0,.06),(.054,.046)),('palm',(0,-.004,-.034),(.058,.032))]
    E=[('wr','palm')]
    for i,(fx,k) in enumerate(((-.045,.80),(-.015,1.0),(.015,1.05),(.045,.9))):
        sp=1+.16*abs(fx)/.045*0+.12;fl=.032*k
        V+=[(f'fb{i}',(fx,-.008,-.064),(.0150,.0135)),(f'fm{i}',(fx*sp,-.014,-.064-fl),(.0135,.0125)),(f'ft{i}',(fx*sp*1.05,-.024,-.064-fl-.026*k),(.0108,.0108))]
        E+=[('palm',f'fb{i}'),(f'fb{i}',f'fm{i}'),(f'fm{i}',f'ft{i}')]
    V+=[('tb',(s*.040,-.016,-.026),(.0165,.0165)),('tm',(s*.058,-.026,-.044),(.0140,.0140)),('tt',(s*.066,-.032,-.064),(.0120,.0120))]
    E+=[('palm','tb'),('tb','tm'),('tm','tt')]
    ix={n:i for i,(n,_,_) in enumerate(V)}
    me=bpy.data.meshes.new('hsk');me.from_pydata([p for _,p,_ in V],[(ix[a_],ix[b_]) for a_,b_ in E],[])
    o=bpy.data.objects.new('hsk',me);sc.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
    bpy.ops.object.modifier_add(type='SKIN')
    for i,(n,_,r) in enumerate(V):
        d=me.skin_vertices[0].data[i];d.radius=r;d.use_root=(n=='wr')
    o.modifiers[0].use_smooth_shade=True;o.modifiers.new('ss','SUBSURF').levels=3
    ne=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o)
    h=obj(ne,'hand',[SKIN]);h.location=pos;return [h]
def shoe(s):
    """цельный кроссовок: полюса сферы вдоль длины (чистый шов носка), подошва — нижняя половина"""
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=96,v_segments=64,radius=1)
    for v in bm.verts:v.co=Vector((v.co.x,v.co.z,v.co.y))          # полюса вдоль y (носок/пятка)
    me=bpy.data.meshes.new('shoe');bm.to_mesh(me);bm.free()
    for p in me.polygons:
        c=p.center;p.material_index=1 if c.z<0 else (2 if c.y<-.52 else 0)
    pw=lambda t,k:math.copysign(abs(t)**k,t)
    for v in me.vertices:
        x,y,z=v.co;x=pw(x,.8);y=pw(y,.9);f=ss(max(0,-y));hk=ss(max(0,y))
        w=.098*(1-.10*hk-.06*f)
        if z>=0:zz=.026+pw(z,.85)*.094*(1-.42*f)*(1-.05*hk)
        else:zz=.026+z*.026
        w*=1.03 if z<0 else 1
        v.co=Vector((x*w,y*.162-.055,zz))
    o=obj(me,'shoe',[SHOE,SOLE,WHITE]);o.location=(s*.105,0,0);return o
def clothes(bd):
    parts=[]
    def ring(name,z,rx,ry,th,mat,tilt=0,cx=0,cy=0):
        tr=bpy.data.curves.new(name,'CURVE');tr.dimensions='3D';tr.bevel_depth=th;tr.bevel_resolution=8
        sp=tr.splines.new('POLY');sp.points.add(47);sp.use_cyclic_u=True
        for i,p in enumerate(sp.points):a=i/48*math.tau;p.co=(math.cos(a)*rx,math.sin(a)*ry,0,1)
        o=bpy.data.objects.new(name,tr);sc.collection.objects.link(o);o.data.materials.append(mat);o.location=(cx,cy,z);o.rotation_euler=(math.radians(tilt),0,0);return o
    parts.append(ring('collar',NECK_Z-.016,.098,.086,.020,HOOD_D,-6))                # воротник
    hb=ring('hoodback',NECK_Z-.035,.135,.085,.05,HOOD,18,0,.045);parts.append(hb)     # опущенный капюшон
    # карман: объёмная рамка + линия шва + «губа» проёма
    if S.get('pocket',True):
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
    if S.get('bp',False) or arg('bp','0')=='1':
        pkm=obj(bpy.data.meshes.new('bp'),'backpack',[TEAL]);bmx=bmesh.new();bmesh.ops.create_cube(bmx,size=1);bmx.to_mesh(pkm.data);bmx.free();pkm.location=(0,.20,LEG+TORSO*.55);pkm.scale=(.30,.10,.34);pkm.modifiers.new('b','BEVEL').width=.25;pkm.modifiers['b'].segments=4;pkm.modifiers.new('ss','SUBSURF').levels=2;parts.append(pkm)
        for sx in(-1,1):parts.append(tube([Vector((sx*.12,.10,SHOULDER_Z+.03)),Vector((sx*.13,-.10,SHOULDER_Z-.05)),Vector((sx*.15,-.13,LEG+TORSO*.45)),Vector((sx*.15,.0,LEG+TORSO*.3))],.016,TEAL,noink=False))
    # штанины: манжеты у щиколоток; кроссовки
    for s,n in((-1,'L'),(1,'R')):
        x=s*.105
        parts.append(shoe(s))
        for k in range(3):parts.append(capsule('lace',Vector((x,-.108-.03*k,.104-.007*k)),.0055,.054,WHITE,rot=(0,math.radians(90),0)))
    return parts
bd=body();hd=head();fc=face(hd,EXPR);hr=hair(hd);cl=clothes(bd)
hands=[]
for s in(-1,1):hands+=hand(s,Vector((s*.308,-.02,HIP_Z+.02)))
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
    bone_parent([c for c in cl if c.name.startswith(('shoe','lace','tongue','pcuff')) and ((c.location.x<0)==(s<0))],'shin'+n)
    bone_parent([c for c in cl if c.name==('cuff'+n)]+[h_ for h_ in hands if ((h_.location.x<0)==(s<0))],'larm'+n)
# ===== поза: rot=кость:ось:градусы;... (напр. rot=uarmR:z:150;thighL:x:-25) =====
PRESETS={'idle':'','wave':'uarmR:z:-150;larmR:z:-25;head:z:6','walk':'thighL:x:-25;shinL:x:20;thighR:x:25;uarmL:x:25;uarmR:x:-25','sit':'thighL:x:-90;thighR:x:-90;shinL:x:90;shinR:x:90'}
ROT=arg('rot',PRESETS.get(arg('pose','idle'),''))
if ROT:
    bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='POSE')
    for it in ROT.split(';'):
        bn,ax,dg=it.split(':');pb=arm.pose.bones[bn];pb.rotation_mode='XYZ';e=list(pb.rotation_euler);e['xyz'.index(ax)]=math.radians(float(dg));pb.rotation_euler=e
    bpy.ops.object.mode_set(mode='OBJECT')
# ===== сцена: мягкий кинематографичный свет, контактные тени =====
bpy.ops.mesh.primitive_plane_add(size=40);fl=bpy.context.object;fl.is_shadow_catcher=True;NOINK.append(fl)
def area(loc,e,col,size,tgt=(0,0,1.0)):
    ld=bpy.data.lights.new('a','AREA');ld.energy=e;ld.color=col;ld.size=size;o=bpy.data.objects.new('a',ld);o.location=loc;sc.collection.objects.link(o)
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-4.2,-5.6,5.0),650,(1,.93,.84),5.0);area((5.5,-3.5,2.4),200,(.78,.86,1),4.0);area((3.0,5.0,4.2),450,(1,.9,.8),3.5)
w=bpy.data.worlds.new('w');w.use_nodes=True;sc.world=w;b=w.node_tree.nodes['Background'];b.inputs['Color'].default_value=(*srgb(0xd8ccb8),1);b.inputs[1].default_value=.6
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;cam.lens=60
V={'front':((0,-5.0,1.0),(0,0,1.0)),'three':((2.6,-4.4,1.1),(0,0,1.0)),'side':((5.0,0,1.0),(0,0,1.0)),'head':((.7,-2.4,1.72),(0,0,1.62)),'headf':((0,-2.3,1.76),(0,0,1.72)),'hand':((.9,-1.9,.8),(-.15,-.02,.75)),'shoes':((.55,-1.35,.42),(0,0,.1)),'handL':((-.75,-1.1,.9),(-.305,-.02,.77)),'handR':((.75,-1.1,.9),(.305,-.02,.77)),'handLs':((-1.3,.2,.85),(-.305,-.02,.77)),'wrist':((.0,-.95,.78),(.0,0,.76)),'ankle':((.0,-1.1,.2),(0,0,.14)),'handsF':((0,-1.35,.82),(0,0,.76)),'handsS':((1.35,-.05,.80),(.305,-.02,.76)),'handsB':((1.0,-1.0,.95),(.2,-.02,.8)),'h_front':((0,-2.3,1.74),(0,0,1.72)),'h_45':((1.63,-1.63,1.76),(0,0,1.72)),'h_side':((2.3,0,1.74),(0,0,1.72)),'back':((0,5.0,1.0),(0,0,1.0)),'hback':((.0,2.3,1.74),(0,0,1.72)),'hback45':((-1.6,1.6,1.74),(0,0,1.7)),'torso':((0,-2.0,1.12),(0,0,1.1)),'shoeside':((1.3,-.3,.35),(0,0,.08)),'shoeback':((-.9,1.2,.45),(0,0,.1))}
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
    ls.select_by_collection=True;ls.collection=coll;ls.collection_negation='EXCLUSIVE';ls.linestyle.color=srgb(0x1b2347);ls.linestyle.thickness=2.2
bpy.ops.render.render(write_still=True);print('done',OUT)
