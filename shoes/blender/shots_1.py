"""Глава 1: 0:00–1:06. Хук, тележка, вольфрам, тренер, ступени."""
import math
import engine as E
import sets as S
from shotlib import shot, mv

CAMZ = 1.3

def hero_wide(cam, pos=(0, 6, 0), heavy=True):
    return E.Char('hero', cam, pos, heavy=heavy)

@shot('s01', 0.0, 5.2)
def s01(cam, dur):
    S.yard(); h = hero_wide(cam); h.stand(0); h.emo(0, 'determined'); h.stand(dur)
    h.emo(3.2, 'smug')
    t = E.Char('tyler', cam, (-6, 9, 0)); t.stand(0); t.stand(dur); t.emo(0, 'smile')
    s = E.sign('100 LB', (0, 5.9, 2.7), 2.6, 0.8, S.C['yellow']); mv(s, 0, scale=(0.01, 0.01, 0.01)); mv(s, 3.3, scale=(0.01, 0.01, 0.01)); mv(s, 3.8, scale=(1.15, 1.15, 1.15)); mv(s, 4.1, scale=(1, 1, 1))
    E.set_interp(s, 'BEZIER')
    h.finish(); t.finish()
    return [(0, (0.9, 3.5, 0.28), (0.1, 6, 0.3), 52), (2.2, (0.7, 3.8, 0.35), (0.2, 6, 0.4), 52), (3.6, (0.2, 1.5, 1.7), (0, 6, 1.2), 50), (5.2, (0.3, -2.5, 2.0), (0, 6, 1.1), 44)]

@shot('s02', 5.2, 10.9)
def s02(cam, dur):
    S.yard(); h = hero_wide(cam, (0, 6.2, 0)); h.stand(0); h.emo(0, 'neutral'); h.stand(dur)
    t = E.Char('tyler', cam, (11, 8, 2.2)); t.stand(0, torso=-0.1); t.emo(0, 'smug'); t.stand(2.6, torso=0.0); t.pose(3.0, torso=0.25, shL=-1.4, shR=-1.4, elL=-0.2, elR=-0.2); t.stand(dur, shL=-0.6, shR=-0.6)
    c = S.cart(9.2, 6.6, 2.15, S.C['blue']); sl = 0.322
    for k in range(0, 12):
        tt = 2.6 + k * 0.26; x = 9.2 - k * 0.6
        if x < 2.4: break
        mv(c, tt, (x, 6.6, (x - 2.4) * math.tan(sl) + 0.03), (0, -sl, 0))
    mv(c, tt + 0.3, (1.9, 6.6, 0.03), (0, 0, 0))
    E.set_interp(c, 'LINEAR'); h.finish(); t.finish()
    return [(0, (0.2, 2.3, 0.2), (0, 6, 0.25), 50), (1.5, (0.5, 2.6, 0.3), (0.2, 6, 0.3), 50), (2.6, (-4, -4, 1.5), (4, 6.5, 1.3), 52), (dur, (-1.5, -3.5, 1.2), (3.5, 6.5, 1.3), 46)]

@shot('s03', 10.9, 15.5)
def s03(cam, dur):
    S.yard(); h = hero_wide(cam, (0, 6.2, 0)); h.stand(0); h.emo(0, 'determined'); h.stand(dur)
    t = E.Char('tyler', cam, (6.5, 8.6, 0.0)); t.stand(0); t.emo(0, 'smug'); t.emo(1.9, 'smile'); t.stand(dur, shL=-0.5, shR=-0.5)
    c = S.cart(3.4, 6.6, 0.03); mv(c, 0, (3.4, 6.6, 0.03), (0, 0, 0)); mv(c, 0.6, (0.95, 6.6, 0.03), (0, 0, 0)); mv(c, 0.75, (0.7, 6.6, 0.03), (0, 0.35, 0)); mv(c, 1.0, (0.78, 6.6, 0.03), (0, 0, 0))
    E.set_interp(c, 'BEZIER')
    h.pose(0.62, torso=0.02, hpL=0.0, rise=0.0); h.pose(0.8, torso=-0.03); h.finish(); t.finish()
    return [(0, (-2.5, -1.0, 0.6), (1.5, 6.4, 0.5), 46), (0.7, (-0.6, 1.2, 0.4), (0.8, 6.4, 0.3), 46), (1.6, (0.4, 1.3, 0.5), (0.8, 6.4, 0.4), 48), (dur, (1.2, -3.2, 1.3), (1.5, 6.4, 1.0), 44)]

@shot('s04', 15.5, 22.4)
def s04(cam, dur):
    S.yard(); h = hero_wide(cam, (0, 6.2, 0)); h.stand(0, shL=0.3); h.emo(0, 'neutral'); h.emo(2.6, 'blank'); h.emo(4.2, 'determined'); h.stand(dur)
    t = E.Char('tyler', cam, (3.6, 6.0, 0.0)); t.stand(0, shR=-1.0, elR=-0.3); t.emo(0, 'laugh'); t.emo(2.4, 'shock'); t.stand(dur)
    S.cart(0.9, 6.6, 0.03)
    s = E.sign('?', (0, 6.0, 2.9), 0.9, 0.9, S.C['yellow']); mv(s, 0, scale=(0.01, 0.01, 0.01)); mv(s, 2.6, scale=(0.01, 0.01, 0.01)); mv(s, 3.0, scale=(1.2, 1.2, 1.2)); mv(s, 3.2, scale=(1, 1, 1))
    h.finish(); t.finish()
    return [(0, (-1.5, -3.5, 1.4), (1.6, 6.2, 1.1), 44), (2.4, (0.6, -2.2, 1.5), (1.5, 6.2, 1.5), 42), (4.0, (0.3, 0.2, 0.3), (0.2, 6.2, 0.2), 52), (dur, (0.6, 0.5, 0.35), (0.3, 6.2, 0.3), 52)]

@shot('s05', 22.4, 26.9)
def s05(cam, dur):
    S.yard(); h = hero_wide(cam, (0, 6.2, 0)); h.stand(0); h.emo(0, 'determined'); h.stand(dur)
    t = E.Char('tyler', cam, (-2.6, 5.8, 0)); t.emo(0, 'angry'); t.emo(1.5, 'pain'); t.emo(2.6, 'sad')
    t.stand(0, torso=0.1); t.walk(0.0, 1.2, (-3.2, 5.8), (-0.9, 5.8), speed=1.2); t.stand(1.3, torso=0.2, hpR=-1.3, knR=0.4, shL=-1.5, shR=-1.5)
    t.pose(1.55, torso=-0.3, hpR=0.0, shL=0.8, shR=0.8); t.at(1.3, -0.9, 5.8, 0); t.at(1.8, -1.9, 5.8, 0.0); t.at(2.2, -2.3, 5.8, 0)
    t.pose(2.0, hpL=-0.9, knL=1.0, hpR=0.2, torso=0.35, shL=-1.2, shR=-1.2, elL=-1.2, elR=-1.2); t.pose(3.4, hpL=-0.9, knL=1.0, torso=0.35, rise=0.0)
    t.at(3.0, -2.2, 5.8, 0); t.at(3.4, -2.8, 5.8, 0); t.at(4.4, -3.4, 5.8, 0.0)
    h.finish(); t.finish()
    return [(0, (-2.0, -3.0, 0.9), (-0.5, 6, 0.6), 44), (1.4, (-0.2, 0.2, 0.4), (-0.4, 6, 0.4), 50), (2.4, (-3.5, -2.5, 1.2), (-1.5, 6, 0.9), 44), (dur, (-3, -3.2, 1.3), (-1.8, 6, 0.9), 44)]
