# -*- coding: utf-8 -*-
"""Дымовой тест: рендер 144 кадров композиции Smoke (другая тема — «сколько часов спал») + звук-проверка.
  python tools/smoke.py        (из папки проекта)  → out/smoke.mp4"""
import sys, os, subprocess, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env = dict(os.environ); tmp = os.path.join(root, ".tmp"); os.makedirs(tmp, exist_ok=True); env["TMP"] = env["TEMP"] = tmp
os.makedirs(os.path.join(root, "out"), exist_ok=True)
# движок звука на тишине
ev = {"duration_s": 4.8, "bpm": 112.5, "beat": 60 / 112.5, "voiceAt": 0.5, "events": [{"t": 0.0, "type": "cut", "id": "a"}, {"t": 0.8, "type": "click"}, {"t": 1.6, "type": "cut", "id": "b"}, {"t": 3.2, "type": "cut", "id": "class"}, {"t": 3.2, "type": "chapter", "name": "ТЕСТ"}]}
json.dump(ev, open(os.path.join(root, "out", "smoke_events.json"), "w"))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=220:d=2", "-ar", "24000", "-ac", "1", os.path.join(root, "out", "smoke_voice.wav")], check=True)
r = subprocess.run([sys.executable, os.path.join(root, "tools", "sound", "compose.py"), "out/smoke_events.json", "out/smoke_voice.wav", "out/smoke_mix.wav"], cwd=root)
print("звук:", "ok" if r.returncode == 0 else "ОШИБКА")
r2 = subprocess.run(["npx", "remotion", "render", "src/index.ts", "Smoke", "out/smoke.mp4", "--concurrency=4"], cwd=root, env=env, shell=(os.name == "nt"))
print("видео:", "ok out/smoke.mp4" if r2.returncode == 0 else "ОШИБКА рендера")
sys.exit(r.returncode or r2.returncode)
