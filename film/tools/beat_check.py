# -*- coding: utf-8 -*-
"""Проверка «всё под бит»: срезы планов — на целых долях, события — на четвертях доли (±1 кадр).
  python tools/beat_check.py [out/events.json]
Печатает нарушения и итог; код возврата 1, если есть нарушения или план короче 1 доли / длиннее 6 с."""
import json, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
E = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "out/events.json", encoding="utf-8"))
FPS = 30; beat = E["beat"]; q = beat / 4; tol = 1.0 / FPS + 1e-6
bad = 0
cuts = [e for e in E["events"] if e["type"] == "cut"]
for e in E["events"]:
    g = beat if e["type"] in ("cut", "chapter") else q
    k = round(e["t"] / g); d = abs(e["t"] - k * g)
    if d > tol: bad += 1; print(f"мимо сетки: {e['type']} {e.get('id', e.get('name', ''))} t={e['t']:.3f} откл {d*1000:.0f} мс")
for a, b in zip(cuts, cuts[1:] + [{"t": E["duration_s"], "id": "конец"}]):
    L = b["t"] - a["t"]
    if L < beat - tol or L > 6.0: bad += 1; print(f"длина плана {a['id']}: {L:.2f} c (норма {beat:.2f}…6 c)")
lens = [b["t"] - a["t"] for a, b in zip(cuts, cuts[1:])]
print(f"событий {len(E['events'])}, планов {len(cuts)}, средний план {sum(lens)/max(1,len(lens)):.2f} c, нарушений {bad}")
sys.exit(1 if bad else 0)
