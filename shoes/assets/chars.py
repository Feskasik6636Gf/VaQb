"""Рисует части 2D-человечков (PNG с альфой): голова-«булка» с лицом, торс, конечности.
Запуск: python3 assets/chars.py  -> assets/png/<char>/<part>.png"""
import math, os, random, json
from PIL import Image, ImageDraw, ImageFilter
INK=(46,28,44,255); HEAD=(252,249,240,255); SS=4
OUT=os.path.join(os.path.dirname(__file__),'png')

# имя: (цвет тела, цвет штанов, волосы/шапка, аксессуар)
CHARS={
 'hero':  dict(shirt=(70,120,200),pants=(60,64,90),hair=(120,70,40),acc='cuffs',size=1.0),
 'tyler': dict(shirt=(200,50,50),pants=(40,40,50),hair=(230,200,80),acc='spiky',size=1.08),
 'mia':   dict(shirt=(240,150,200),pants=(110,80,150),hair=(90,50,30),acc='pigtails',size=0.72),
 'dad':   dict(shirt=(110,150,90),pants=(90,80,70),hair=(60,40,30),acc='mustache',size=1.2),
 'coach': dict(shirt=(30,50,120),pants=(30,50,120),hair=(180,180,180),acc='shades',size=1.18),
 'marcus':dict(shirt=(240,200,60),pants=(70,90,140),hair=(30,25,25),acc='cap',size=1.0),
 'reporter':dict(shirt=(190,40,120),pants=(40,40,60),hair=(210,170,90),acc='mic',size=1.05),
 'kid1':  dict(shirt=(90,180,170),pants=(80,80,100),hair=(50,40,30),acc='none',size=0.95),
 'kid2':  dict(shirt=(230,130,60),pants=(60,90,70),hair=(150,90,40),acc='none',size=1.0),
 'kid3':  dict(shirt=(160,110,200),pants=(70,70,90),hair=(20,20,20),acc='none',size=1.04),
 'neighbor':dict(shirt=(150,120,90),pants=(80,100,120),hair=(100,100,100),acc='none',size=1.12),
}
EMO=['neutral','smile','shock','pain','smug','angry','sad','determined','laugh','blank']

def canvas(w,h): return Image.new('RGBA',(w*SS,h*SS),(0,0,0,0))
def fin(im,w,h): return im.resize((w,h),Image.LANCZOS)
def stroke(d,pts,w,fill=INK):
    d.line(pts,fill=fill,width=int(w*SS),joint='curve')
    for p in (pts[0],pts[-1]):
        r=w*SS/2; d.ellipse([p[0]-r,p[1]-r,p[0]+r,p[1]+r],fill=fill)

def blob(cx,cy,rx,ry,seed,n=64,wob=0.05):
    rnd=random.Random(seed); ph=[rnd.uniform(0,6.28) for _ in range(3)]
    pts=[]
    for i in range(n):
        a=i/n*6.2832
        k=1+wob*(math.sin(2*a+ph[0])*.6+math.sin(3*a+ph[1])*.4+math.sin(5*a+ph[2])*.2)
        sx=1+0.04*math.cos(a)  # низ полнее
        pts.append((cx+rx*k*math.cos(a)*sx, cy+ry*k*math.sin(a)*(1.04 if math.sin(a)>0 else 0.97)))
    return pts

def head(name,spec,emo,W=300,H=300):
    im=canvas(W,H); d=ImageDraw.Draw(im); s=SS
    seed=hash(name)%1000
    cx,cy=W/2*s,H/2*s+8*s; rx,ry=108*s,104*s
    pts=blob(cx,cy,rx,ry,seed)
    hair=spec['hair']+(255,); acc=spec['acc']
    # волосы/шапка под головой
    if acc=='spiky':
        for i in range(7):
            x=cx+(-90+i*30)*s; d.polygon([(x-18*s,cy-70*s),(x,cy-160*s-(i%2)*14*s),(x+18*s,cy-70*s)],fill=hair,outline=INK)
    if acc=='pigtails':
        for sx in (-1,1): d.ellipse([cx+sx*118*s-26*s,cy-30*s,cx+sx*118*s+26*s,cy+50*s],fill=hair,outline=INK,width=4*s)
    d.polygon(pts,fill=HEAD)
    # тень снизу-слева
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sd=ImageDraw.Draw(sh)
    sd.polygon(blob(cx-14*s,cy+14*s,rx,ry,seed),fill=(225,215,225,90))
    mask=Image.new('L',im.size,0); ImageDraw.Draw(mask).polygon(pts,fill=255)
    im.paste(sh,(0,0),Image.composite(sh,Image.new('RGBA',im.size,(0,0,0,0)),mask).split()[3]) if False else None
    # волосы-чёлка (обрезаются маской головы)
    if acc not in('cap',):
        import numpy as np
        hl=Image.new('RGBA',im.size,(0,0,0,0)); hd=ImageDraw.Draw(hl)
        hd.polygon([(0,0),(W*s,0),(W*s,cy-ry*0.25),(cx+rx*0.5,cy-ry*0.12),(cx-rx*0.3,cy-ry*0.3),(0,cy-ry*0.1)],fill=hair)
        mk=Image.new('L',im.size,0); ImageDraw.Draw(mk).polygon(pts,fill=255)
        a=np.minimum(np.array(mk),np.array(hl)[:,:,3])
        im.paste(hl,(0,0),Image.fromarray(a))
    d.line(pts+[pts[0]],fill=INK,width=int(9*s),joint='curve')
    if acc=='cap':
        d.pieslice([cx-rx-6*s,cy-ry-10*s,cx+rx+6*s,cy+ry*0.9],180,360,fill=(200,50,50,255),outline=INK,width=9*s)
        d.rectangle([cx-10*s,cy-ry*0.25,cx+rx*1.25,cy-ry*0.05],fill=(160,30,30,255),outline=INK,width=6*s)
    # лицо
    ey=cy-8*s; ex=34*s
    def eye(x,kind):
        if kind=='line': stroke(d,[(x-16*s,ey),(x+16*s,ey)],7)
        elif kind=='half': d.pieslice([x-17*s,ey-17*s,x+17*s,ey+17*s],0,180,fill=INK)
        elif kind=='dot': d.ellipse([x-17*s,ey-17*s,x+17*s,ey+17*s],fill=(255,255,255,255),outline=INK,width=5*s); d.ellipse([x-6*s,ey-6*s,x+6*s,ey+6*s],fill=INK)
        elif kind=='arc': d.arc([x-17*s,ey-12*s,x+17*s,ey+16*s],190,350,fill=INK,width=7*s)
        elif kind=='x': stroke(d,[(x-13*s,ey-10*s),(x+10*s,ey+4*s)],6); stroke(d,[(x-13*s,ey+12*s),(x+10*s,ey+4*s)],6)
        elif kind=='open': d.ellipse([x-11*s,ey-14*s,x+11*s,ey+14*s],fill=INK)
    def brow(x,tilt,y=-30):
        stroke(d,[(x-18*s,cy+(y-tilt)*s),(x+18*s,cy+(y+tilt)*s)],8)
    my=cy+48*s
    def mouth(kind):
        if kind=='flat': stroke(d,[(cx-18*s,my),(cx+18*s,my)],6)
        elif kind=='smile': d.arc([cx-28*s,my-20*s,cx+28*s,my+14*s],20,160,fill=INK,width=7*s)
        elif kind=='o': d.ellipse([cx-12*s,my-10*s,cx+12*s,my+16*s],fill=INK)
        elif kind=='big': d.pieslice([cx-34*s,my-26*s,cx+34*s,my+30*s],0,180,fill=INK); d.rectangle([cx-26*s,my+0*s,cx+26*s,my+7*s],fill=(255,255,255,255))
        elif kind=='frown': d.arc([cx-26*s,my-2*s,cx+26*s,my+32*s],200,340,fill=INK,width=7*s)
        elif kind=='smirk': stroke(d,[(cx-20*s,my+4*s),(cx+6*s,my+6*s),(cx+24*s,my-8*s)],6)
        elif kind=='teeth': d.rectangle([cx-28*s,my-8*s,cx+28*s,my+16*s],fill=(255,255,255,255),outline=INK,width=5*s)
    E={'neutral':('half','flat',0,0),'smile':('arc','smile',-3,0),'shock':('dot','o',6,0),'pain':('x','teeth',-8,0),
       'smug':('half','smirk',-6,0),'angry':('half','teeth',-12,0),'sad':('dot','frown',8,0),'determined':('line','flat',-10,0),
       'laugh':('arc','big',-3,0),'blank':('dot','flat',0,0)}[emo]
    if acc=='shades':
        d.rounded_rectangle([cx-70*s,ey-22*s,cx+70*s,ey+20*s],radius=8*s,fill=(15,15,20,255),outline=INK,width=4*s)
    else:
        eye(cx-ex,E[0]); eye(cx+ex,E[0]); brow(cx-ex,E[2]); brow(cx+ex,-E[2]) if E[2] else brow(cx+ex,0)
    mouth(E[1])
    if acc=='mustache':
        d.pieslice([cx-48*s,my-34*s,cx+2*s,my-4*s],180,360,fill=hair,outline=INK); d.pieslice([cx-2*s,my-34*s,cx+48*s,my-4*s],180,360,fill=hair,outline=INK)
    return fin(im,W,H)

def torso(spec,W=200,H=260):
    im=canvas(W,H); d=ImageDraw.Draw(im); s=SS
    d.rounded_rectangle([W/2*s-78*s,10*s,W/2*s+78*s,(H-8)*s],radius=64*s,fill=spec['shirt']+(255,),outline=INK,width=8*s)
    d.rectangle([W/2*s-80*s,H*s-80*s,W/2*s+80*s,H*s-62*s],fill=(40,30,40,255))  # ремень
    if spec['acc']=='mic': d.rectangle([W/2*s+10*s,60*s,W/2*s+40*s,130*s],fill=(240,240,240,255),outline=INK,width=4*s)
    return fin(im,W,H)

def limb(name,length,w,color,foot=False,cuff=False,heavy=False,W=None):
    """сегмент, ось вниз от верхнего центра"""
    Wd=int(w*3+60); H=int(length+(52 if foot else 20)); im=canvas(Wd,H); d=ImageDraw.Draw(im); s=SS
    x=Wd/2*s; top=8*s; bot=(length+8)*s
    d.rounded_rectangle([x-w*s/2,top,x+w*s/2,bot],radius=int(w*s/2),fill=color+(255,),outline=INK,width=int(5*s))
    if cuff:
        d.rounded_rectangle([x-w*s*0.75,bot-62*s,x+w*s*0.75,bot-14*s],radius=10*s,fill=(255,128,0,255),outline=INK,width=6*s)
        d.rectangle([x-8*s,bot-50*s,x+8*s,bot-26*s],fill=(220,220,230,255),outline=INK,width=3*s)
    if foot:
        fw=w*(1.9 if heavy else 1.5)
        d.rounded_rectangle([x-w*s*0.5,bot-22*s,x+fw*s*1.5,bot+34*s],radius=20*s,fill=((70,70,80,255) if heavy else (245,245,245,255)),outline=INK,width=6*s)
    return fin(im,Wd,H)

def hand(W=60): 
    im=canvas(W,W); d=ImageDraw.Draw(im); s=SS; d.ellipse([8*s,8*s,(W-8)*s,(W-8)*s],fill=HEAD,outline=INK,width=6*s); return fin(im,W,W)

def build():
    meta={}
    for n,sp in CHARS.items():
        p=os.path.join(OUT,n); os.makedirs(p,exist_ok=True)
        for e in EMO: head(n,sp,e).save(f'{p}/head_{e}.png')
        torso(sp).save(f'{p}/torso.png')
        limb('arm',95,26,sp['shirt']).save(f'{p}/uarm.png')
        limb('farm',90,24,HEAD[:3]).save(f'{p}/farm.png')
        hand().save(f'{p}/hand.png')
        limb('uleg',105,32,sp['pants']).save(f'{p}/uleg.png')
        limb('lleg',100,30,sp['pants'],foot=True,cuff=(sp['acc']=='cuffs')).save(f'{p}/lleg.png')
        if sp['acc']=='cuffs': limb('lleg',100,30,sp['pants'],foot=True,cuff=True,heavy=True).save(f'{p}/lleg_heavy.png')
        meta[n]=dict(size=sp['size'])
    json.dump(meta,open(f'{OUT}/meta.json','w'))
if __name__=='__main__': build(); print('ok')
