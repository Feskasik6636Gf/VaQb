# -*- coding: utf-8 -*-
"""Автокалибровка яркости запечённых локаций по НАСТОЯЩИМ кадрам ролика (чтобы мир не был пересвеченным и блёклым).

  python tools/world_grade.py              # все локации из public/worlds/index.json
  python tools/world_grade.py market cafe  # выбранные
  python tools/world_grade.py --check      # только измерить и сказать, что не так (ничего не менять)

Как работает: снимает каждую локацию с 2 ракурсов (композиция WorldCheck, без людей), меряет кадр и подбирает
цветокоррекцию мира grade = {gain, gamma, sat, con} (world.json), пока кадр не попадёт в планку эталона (кадры конкурента):
  цель своего времени суток (world.json "mood" → worldforge/moods.py: день, утро, закат, вечер, ночь — яркость,
  насыщенность, теплота R−B) · «молочных» пикселей ≤ 5 % · у белого ≤ 4 % · контраст (СКО яркости) ≥ 0,10.
  Поправка мягкая (LIM): сильный фильтр делает мир «грязным и бесцветным» — тогда нужно перепекать со светом.
Первая поправка считается от «сырого» кадра (WorldCheck, кадр +500 — без grade), следующие — уточняют.
Запускается сам из tools/make_world.py после запекания. Персонажей не трогает.
"""
import itertools
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(PROJ, "public", "worlds")
OUT = os.path.join(PROJ, "out", "world_grade")
WIN = os.name == "nt"
# планка — по кадрам эталона (класс конкурента: медиана 0,47, насыщенность 0,47, молочных 0,5 %)
TARGET = {"med": (0.38, 0.52), "sat": (0.38, 0.62), "milky": 0.05, "hi": 0.04, "con": 0.10, "warm": (-1, 1)}
KEYS = ("med", "sat", "milky", "hi", "con", "warm")
sys.path.insert(0, PROJ)
try:
    from worldforge.moods import MOODS     # цели по времени суток (замер по кадрам эталона)
except Exception:
    MOODS = {}
# поправка только мягкая: если локацию в планку не загнать в этих пределах — дело в свете/материалах, а не в фильтре
# (сильный фильтр делает картинку «грязной» и бесцветной — так уже было)
LIM = {"gain": (0.55, 1.6), "gamma": (0.9, 1.2), "sat": (0.9, 1.35), "con": (1.0, 1.3), "temp": (-0.25, 0.08)}


def target_for(wid):
    info = json.load(open(os.path.join(PUB, wid, "world.json"), encoding="utf-8"))
    m = MOODS.get(info.get("mood", "day"), {}).get("target", {})
    T = dict(TARGET)
    T.update({k: tuple(v) for k, v in m.items()})
    T.update({k: tuple(v) for k, v in info.get("target", {}).items()})     # своя цель комнаты (стадион с прожекторами)
    return T
LUM = np.array([0.2126, 0.7152, 0.0722])


def stats(rgb):
    """rgb: float [H, W, 3] в 0..1 (sRGB)."""
    a = rgb.reshape(-1, 3)
    a = a[~((a[:, 0] > 0.55) & (a[:, 2] > 0.55) & (a[:, 1] < 0.4))]   # пурпурная пустота за краем локации (WorldCheck)
    if len(a) < 100:
        a = rgb.reshape(-1, 3)
    lum = a @ LUM
    mx, mn = a.max(1), a.min(1)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    return {"med": float(np.median(lum)), "sat": float(sat.mean()), "milky": float(((lum > 0.8) & (sat < 0.15)).mean()),
            "hi": float((lum > 0.85).mean()), "con": float(lum.std()), "warm": float((a[:, 0] - a[:, 2]).mean())}


def ok(s, T=TARGET):
    return (T["med"][0] <= s["med"] <= T["med"][1] and T["sat"][0] <= s["sat"] <= T["sat"][1] and T["warm"][0] <= s["warm"] <= T["warm"][1]
            and s["milky"] <= T["milky"] and s["hi"] <= T["hi"] and s["con"] >= T["con"])


def problems(s, TARGET=TARGET):
    p = []
    if s["warm"] < TARGET["warm"][0]: p.append(f"холоднее нужного (R−B {s['warm']:+.2f} < {TARGET['warm'][0]:+.2f}) — свет не того времени суток")
    if s["warm"] > TARGET["warm"][1]: p.append(f"теплее нужного (R−B {s['warm']:+.2f} > {TARGET['warm'][1]:+.2f}) — свет не того времени суток")
    if s["med"] > TARGET["med"][1]: p.append(f"слишком светло (медиана {s['med']:.2f} > {TARGET['med'][1]})")
    if s["med"] < TARGET["med"][0]: p.append(f"слишком темно (медиана {s['med']:.2f} < {TARGET['med'][0]})")
    if s["sat"] < TARGET["sat"][0]: p.append(f"блёкло (насыщенность {s['sat']:.2f} < {TARGET['sat'][0]})")
    if s["sat"] > TARGET["sat"][1]: p.append(f"кислотно (насыщенность {s['sat']:.2f} > {TARGET['sat'][1]})")
    if s["con"] < TARGET["con"]: p.append(f"плоско (контраст {s['con']:.3f} < {TARGET['con']})")
    if s["milky"] > TARGET["milky"]: p.append(f"«молочная дымка» {s['milky'] * 100:.0f} % > {TARGET['milky'] * 100:.0f} %")
    if s["hi"] > TARGET["hi"]: p.append(f"пересвет {s['hi'] * 100:.0f} % > {TARGET['hi'] * 100:.0f} %")
    return p


def to_lin(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def to_srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


def apply(rgb, gain, gamma, sat, con=1.0, temp=0.0):
    """То же, что шейдер Baked.tsx (в линейном цвете), — для подбора без перерендера."""
    c = to_lin(rgb) ** gamma * gain * np.array([1 + temp, 1.0, 1 - temp])
    lum = (c @ LUM)[..., None]
    c = np.maximum(lum + (c - lum) * sat, 0)
    p = np.maximum(0.45 + (c ** (1 / 2.2) - 0.45) * con, 0)
    return to_srgb(p ** 2.2)


def loss(s, TARGET=TARGET):
    lo, hi = TARGET["med"]
    mid = (lo + hi) / 2
    return (abs(s["med"] - mid) * 2) ** 2 + max(0, TARGET["sat"][0] + 0.04 - s["sat"]) ** 2 * 8 + \
        max(0, s["sat"] - TARGET["sat"][1] + 0.06) ** 2 * 8 + max(0, TARGET["con"] + 0.03 - s["con"]) ** 2 * 30 + \
        max(0, s["milky"] - TARGET["milky"] * 0.5) ** 2 * 40 + max(0, s["hi"] - TARGET["hi"] * 0.5) ** 2 * 40 + \
        (max(0, TARGET["warm"][0] + 0.015 - s["warm"]) + max(0, s["warm"] - TARGET["warm"][1] + 0.015)) ** 2 * 25


def search(pair, coarse, T=TARGET, cur=None):
    """Сетка поправок: на сыром кадре — весь диапазон, на уже подправленном — мелкие шаги."""
    small = [p[::3, ::3] for p in pair]
    if coarse:
        grid = itertools.product(np.linspace(*LIM["gain"], 12), np.linspace(*LIM["gamma"], 4), np.linspace(*LIM["sat"], 6), np.linspace(*LIM["con"], 4), np.linspace(*LIM["temp"], 7))
    else:
        grid = itertools.product(np.linspace(0.85, 1.15, 5), np.linspace(0.92, 1.08, 3), np.linspace(0.9, 1.1, 5), np.linspace(0.95, 1.1, 3), np.linspace(-0.08, 0.08, 5))
    best = None
    for g, gm, st, cn, tp in grid:
        sim = [stats(apply(p, g, gm, st, cn, tp)) for p in small]
        ss = {k: float(np.mean([x[k] for x in sim])) for k in KEYS}
        if cur is not None:   # уточнение не должно вывести за пределы LIM
            tot = {"gain": cur["gain"] ** gm * g, "gamma": cur["gamma"] * gm, "sat": cur["sat"] * st, "con": cur["con"] * cn, "temp": cur["temp"] + tp}
            if any(not (LIM[k][0] - 1e-6 <= tot[k] <= LIM[k][1] + 1e-6) for k in LIM):
                continue
        L = loss(ss, T) + 0.02 * abs(gm - 1) + 0.01 * abs(st - 1) + 0.02 * abs(cn - 1) + 0.02 * abs(tp)
        if best is None or L < best[0]:
            best = (L, g, gm, st, cn, tp)
    return best[1:] if best else (1.0, 1.0, 1.0, 1.0, 0.0)


def render(frames, raw=False):
    env = dict(os.environ)
    cmd = ["node", "tools/stills.mjs", "WorldCheck", ",".join(str(f + (500 if raw else 0)) for f in frames), OUT, "0.25"]
    r = subprocess.run(cmd, cwd=PROJ, capture_output=True, text=True, env=env, shell=WIN)
    if r.returncode:
        print(r.stdout[-2000:], r.stderr[-2000:]); sys.exit("Не удалось снять кадры WorldCheck.")
    return [np.asarray(Image.open(os.path.join(OUT, f"WorldCheck_{f + (500 if raw else 0):05d}.jpg")).convert("RGB"), dtype=np.float32) / 255 for f in frames]


def main():
    argv = sys.argv[1:]
    check = "--check" in argv
    argv = [a for a in argv if a != "--check"]
    ids = sorted(json.load(open(os.path.join(PUB, "index.json"))))
    want = argv or ids
    os.makedirs(OUT, exist_ok=True)
    bad = []
    for rnd in range(4):          # 3 поправки + последний круг — только проверка
        last = rnd == 3
        frames = [ids.index(w) * 2 + k for w in want for k in (0, 1)]
        imgs = render(frames)
        nxt = []
        for i, w in enumerate(want):
            pair = imgs[i * 2:i * 2 + 2]
            s = {k: float(np.mean([stats(p)[k] for p in pair])) for k in KEYS}
            T = target_for(w)
            tag = (f"{w:22s} R−B {s['warm']:+.2f} медиана {s['med']:.2f} насыщ. {s['sat']:.2f} молочн. {s['milky'] * 100:4.1f}% "
                   f"пересвет {s['hi'] * 100:4.1f}% контраст {s['con']:.3f}")
            if ok(s, T):
                print("  OK ", tag); continue
            print("  ✗  ", tag, "—", "; ".join(problems(s, T)))
            if check or last:
                bad.append(w); continue
            nxt.append(w)
        if check or last or not nxt:
            break
        raw = render([ids.index(w) * 2 + k for w in nxt for k in (0, 1)], raw=True) if rnd == 0 else None
        for w in nxt:
            i = want.index(w)
            pair = imgs[i * 2:i * 2 + 2]
            wj = os.path.join(PUB, w, "world.json")
            info = json.load(open(wj, encoding="utf-8"))
            if rnd == 0:     # с нуля: от кадра без цветокоррекции
                j = nxt.index(w)
                g, gm, st, cn, tp = search(raw[j * 2:j * 2 + 2], True, target_for(w))
                new = {"gain": g, "gamma": gm, "sat": st, "con": cn, "temp": tp}
            else:            # уточнение поверх текущей (приближённая композиция)
                cur = {"gain": 1.0, "gamma": 1.0, "sat": 1.0, "con": 1.0, "temp": 0.0, **info.get("grade", {})}
                g, gm, st, cn, tp = search(pair, False, target_for(w), cur)
                new = {"gain": cur["gain"] ** gm * g, "gamma": cur["gamma"] * gm, "sat": cur["sat"] * st, "con": cur["con"] * cn, "temp": cur["temp"] + tp}
            info["grade"] = {k: round(float(v), 3) for k, v in new.items()}
            json.dump(info, open(wj, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
            print(f"       → {w}: grade {info['grade']}")
        want = nxt
    if check and bad:
        print("Не в планке:", ", ".join(bad), "→ python tools/world_grade.py", " ".join(bad)); sys.exit(1)
    if not check and bad:
        print("После 3 поправок не в планке:", ", ".join(bad), "— мягкой поправкой не исправить: поправь свет (worldforge/moods.py / комната) или светлые материалы и перепеки."); sys.exit(1)
    print("Все локации в планке.")


if __name__ == "__main__":
    main()
