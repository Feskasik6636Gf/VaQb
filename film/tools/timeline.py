# -*- coding: utf-8 -*-
"""Раскладка плана по биту.
  python tools/timeline.py            (src/film/shots.json + src/film/words.json → src/film/timeline.json + out/events.json)
Срез плана = начало слова shots[i].w, округлённое до ЦЕЛОЙ доли такта (beat = 60/bpm);
события внутри плана (ev: имя → номер слова) — до ЧЕТВЕРТИ доли. bpm 112.5 → доля 16 кадров, четверть 4 кадра.
Срез никогда не уходит позже начала слова больше чем на 0,15 с (иначе берётся предыдущая доля).
events.json — для звука (tools/sound/compose.py) и проверки tools/beat_check.py.
"""
import json, os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open(os.path.join(root, "src/film/shots.json"), encoding="utf-8"))
W = json.load(open(os.path.join(root, "src/film/words.json"), encoding="utf-8"))
FPS = 30
beat = 60.0 / S["bpm"]; q = beat / 4
VO = S["voiceAt"]
words = W["words"]
def wt(i): return VO + words[i]["s"]
def snap(x, g, late=0.15):
    k = round(x / g); y = k * g
    if y - x > late: y -= g
    return round(round(y * FPS) / FPS, 4)
end = snap(VO + W["duration"] + S["tail"], beat)
shots = []
for i, s in enumerate(S["shots"]):
    if s["w"] == "end": t0 = snap(VO + W["duration"] + 0.6, beat)
    elif s["w"] < 0: t0 = 0.0
    else: t0 = snap(wt(s["w"]) - 0.12, beat)
    shots.append({"id": s["id"], "t0": t0, "ev": {k: snap(wt(v), q) for k, v in s.get("ev", {}).items()}})
for i, s in enumerate(shots):
    s["t1"] = shots[i + 1]["t0"] if i + 1 < len(shots) else end
    if s["t1"] - s["t0"] < beat * 1.5: print("КОРОТКИЙ план", s["id"], round(s["t1"] - s["t0"], 2))
chap = [{"t": snap(wt(c["w"]), beat) if c["w"] > 0 else 0.0, "name": c["name"]} for c in S["chapters"]]
tl = {"fps": FPS, "bpm": S["bpm"], "beat": beat, "voiceAt": VO, "duration": end, "shots": shots, "chapters": chap,
      "words": [{"w": w["w"], "t": round(VO + w["s"], 3), "e": round(VO + w["e"], 3)} for w in words]}
json.dump(tl, open(os.path.join(root, "src/film/timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
ev = [{"t": s["t0"], "type": "cut", "id": s["id"]} for s in shots]
for s in shots:
    for k, v in s["ev"].items():
        typ = "click" if k == "click" else ("strike" if k == "strike" else ("pop" if k.startswith("l") or k in ("big", "pct", "q") else k))
        ev.append({"t": v, "type": typ, "shot": s["id"], "name": k})
ev += [{"t": c["t"], "type": "chapter", "name": c["name"]} for c in chap]
os.makedirs(os.path.join(root, "out"), exist_ok=True)
json.dump({"duration_s": end, "bpm": S["bpm"], "beat": beat, "voiceAt": VO, "events": sorted(ev, key=lambda e: e["t"])},
          open(os.path.join(root, "out/events.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
lens = [s["t1"] - s["t0"] for s in shots]
print(f"планов {len(shots)}, длина {end:.2f} c, средний план {sum(lens)/len(lens):.2f} c, мин {min(lens):.2f}, макс {max(lens):.2f}")
