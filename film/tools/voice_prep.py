# -*- coding: utf-8 -*-
"""Подготовка озвучки: обрезать тишину по краям, подогнать темп, выровнять громкость.
  python tools/voice_prep.py voice/take.wav public/audio/voice.wav [--tempo 1.12] [--target-wps 2.9 --words 188]
Если задан --target-wps и --words, темп считается сам (не больше 1.18 — дальше голос портится).
"""
import sys as _sys
try:  # русский вывод в любом терминале Windows
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    _sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import argparse, subprocess, json, sys

def dur(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout
    return float(out.strip())

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--tempo", type=float, default=None)
ap.add_argument("--target-wps", type=float, default=None)
ap.add_argument("--words", type=int, default=None)
a = ap.parse_args()
tempo = a.tempo or 1.0
if a.tempo is None and a.target_wps and a.words:
    wps = a.words / dur(a.src)
    tempo = max(1.0, min(1.18, a.target_wps / wps))
    print(f"темп исходника {wps:.2f} сл/с -> ускоряю в {tempo:.2f} раза")
af = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,"
      "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.25,areverse,"
      f"atempo={tempo:.3f},highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.src, "-af", af, a.dst], check=True)
print(f"готово: {a.dst}, длина {dur(a.dst):.2f} c")
