# -*- coding: utf-8 -*-
"""Рендер ролика: временные файлы — в папку проекта (.tmp), а не на системный диск.
  python tools/render.py [--out out/film.mp4] [--concurrency 4] [--comp Film] [--frames 0-149]
После рендера: python tools/finish.py out/film.mp4 --phone out/film_phone.mp4
Битрейт задан в remotion.config.ts (10 Мбит/с: минута ≈ 75 МБ). Не добавляй --crf: из-за зерна файл раздувается.
"""
import sys as _sys
try:
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import argparse, os, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("--out", default="out/film.mp4")
ap.add_argument("--concurrency", default="4")
ap.add_argument("--comp", default="Film")
ap.add_argument("--frames", default=None)
a = ap.parse_args()
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tmp = os.path.join(root, ".tmp"); os.makedirs(tmp, exist_ok=True)
env = dict(os.environ); env["TMP"] = env["TEMP"] = env["TMPDIR"] = tmp
for need in ("src/film/timeline.json", "public/audio/mix.wav"):
    if not os.path.exists(os.path.join(root, need)):
        print("нет", need, "— сначала tools/timeline.py и tools/sound/compose.py"); sys.exit(1)
cmd = ["npx", "remotion", "render", "src/index.ts", a.comp, a.out, f"--concurrency={a.concurrency}"]
if a.frames: cmd.append(f"--frames={a.frames}")
print(">", " ".join(cmd))
sys.exit(subprocess.run(cmd, cwd=root, env=env, shell=(os.name == "nt")).returncode)
