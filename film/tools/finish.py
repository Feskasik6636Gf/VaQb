# -*- coding: utf-8 -*-
"""Финальная проверка и копия для телефона.
  python tools/finish.py out/film.mp4 [--phone out/film_phone.mp4] [--max-mb 30]
Проверяет: 1920x1080, 30 к/с, есть звук, длительность, громкость (-14…-18 LUFS), чёрные и застывшие кадры.
Делает копию для телефона < 30 МБ (H.264 + AAC, faststart); при битрейте < 2,6 Мбит/с — в 1280×720 (чётче, чем 1080p на малом битрейте).
Лонг длиннее 4 мин: копия по «разумному битрейту» не ниже 1,1 Мбит/с (720p), размер тогда больше 30 МБ — это допустимо, скажи пользователю.
"""
import sys as _sys
try:  # русский вывод в любом терминале Windows
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    _sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import argparse, json, os, re, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("--phone", default=None)
ap.add_argument("--max-mb", type=float, default=30)
a = ap.parse_args()

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")

info = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", a.video]).stdout)
v = next(s for s in info["streams"] if s["codec_type"] == "video")
au = [s for s in info["streams"] if s["codec_type"] == "audio"]
dur = float(info["format"]["duration"])
ok = True
def check(cond, msg):
    global ok
    print(("  OK   " if cond else "  ОШИБКА ") + msg)
    ok = ok and cond
print(f"{a.video}: {v['width']}x{v['height']}, {v['r_frame_rate']} к/с, {dur:.2f} c, {os.path.getsize(a.video) / 1e6:.1f} МБ")
check(v["width"] == 1920 and v["height"] == 1080, "размер 1920x1080")
check(v["r_frame_rate"] in ("30/1", "30000/1000"), "30 кадров в секунду")
check(len(au) > 0, "звуковая дорожка есть")
check(60 <= dur <= 1200, "длительность 1–20 мин")
mbps = os.path.getsize(a.video) * 8 / 1e6 / dur
check(mbps <= 18, f"битрейт {mbps:.1f} Мбит/с (норма до 18; больше — убери --crf из команды рендера, в remotion.config.ts уже стоит 12M)")
ln = run(["ffmpeg", "-hide_banner", "-i", a.video, "-af", "loudnorm=print_format=json", "-f", "null", "-"]).stderr
m = re.search(r'"input_i"\s*:\s*"(-?[\d.]+)"', ln)
if m:
    lufs = float(m.group(1))
    check(-19.5 <= lufs <= -12.5, f"громкость {lufs:.1f} LUFS (норма -14…-18)")
bd = run(["ffmpeg", "-hide_banner", "-i", a.video, "-vf", "blackdetect=d=0.4:pix_th=0.06", "-an", "-f", "null", "-"]).stderr
blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", bd)
blacks = [(float(s), float(e)) for s, e in blacks if float(e) < dur - 0.6]
check(not blacks, "нет чёрных кадров в середине" + (f" (нашлись: {blacks})" if blacks else ""))
fz = run(["ffmpeg", "-hide_banner", "-i", a.video, "-vf", "freezedetect=n=0.002:d=1.2", "-an", "-f", "null", "-"]).stderr
frz = re.findall(r"freeze_start: ([\d.]+)", fz)
check(not frz, "нет застывшей картинки дольше 1,2 с" + (f" (на {frz} c)" if frz else ""))

phone = a.phone or os.path.splitext(a.video)[0] + "_phone.mp4"
kbps = int(min(5000, (a.max_mb * 0.92 * 8000) / dur - 128))
long_ = dur > 240
if long_: kbps = max(kbps, 1100)
vf = ["-vf", "scale=1280:720:flags=lanczos"] if kbps < 2600 else []
run(["ffmpeg", "-v", "error", "-y", "-i", a.video, *vf, "-c:v", "libx264", "-preset", "slow", "-b:v", f"{kbps}k", "-maxrate", f"{int(kbps * 1.4)}k", "-bufsize", f"{kbps * 2}k",
     "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", phone])
mb = os.path.getsize(phone) / 1e6
check(mb < a.max_mb or long_, f"копия для телефона {phone}: {mb:.1f} МБ (< {a.max_mb:.0f}" + (", лонг — допускается больше" if long_ else "") + ")")
print("ИТОГ:", "всё в порядке" if ok else "есть ошибки — исправить и перерендерить")
sys.exit(0 if ok else 1)
