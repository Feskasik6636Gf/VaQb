# -*- coding: utf-8 -*-
"""Склейка частей голоса: подготовка каждой части (обрезка тишины, темп, громкость) и пауза между частями.
  python tools/voice_join.py [--tempo 1.07] [--gap 0.55] [--chapter-gap 0.8]
Берёт voice/take01.wav, take02.wav … (или take1.wav …) по порядку, тексты voice/part01.txt … → voice/vo.txt,
результат public/audio/voice.wav (24 кГц моно). Затем: python tools/align.py voice/vo.txt public/audio/voice.wav src/film/words.json ru
Части, которые начинают новую главу, перечисли в voice/chapters.txt номерами (1 2 4 …) — перед ними пауза --chapter-gap."""
import sys, os, glob, subprocess, argparse, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ap = argparse.ArgumentParser(); ap.add_argument("--tempo", type=float, default=1.07); ap.add_argument("--gap", type=float, default=0.55); ap.add_argument("--chapter-gap", type=float, default=0.8)
a = ap.parse_args()
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V = os.path.join(root, "voice")
num = lambda p: int(re.findall(r"(\d+)", os.path.basename(p))[-1])
takes = sorted(glob.glob(os.path.join(V, "take*.wav")), key=num)
parts = sorted(glob.glob(os.path.join(V, "part*.txt")), key=num)
if not takes: print("нет voice/take*.wav"); sys.exit(1)
chap = set()
cp = os.path.join(V, "chapters.txt")
if os.path.exists(cp): chap = {int(x) for x in open(cp).read().split()}
lst = []
for i, tk in enumerate(takes):
    n = num(tk); out = os.path.join(V, f"_p{n:02d}.wav")
    subprocess.run([sys.executable, os.path.join(root, "tools", "voice_prep.py"), tk, out, "--tempo", str(a.tempo)], check=True)
    r = out.replace(".wav", "_24k.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-ar", "24000", "-ac", "1", r], check=True)
    if i > 0:
        g = a.chapter_gap if n in chap else a.gap
        gp = os.path.join(V, f"_gap{n:02d}.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", str(g), gp], check=True)
        lst.append(gp)
    lst.append(r)
with open(os.path.join(V, "_list.txt"), "w") as f:
    for p in lst: f.write(f"file '{os.path.basename(p)}'\n")
os.makedirs(os.path.join(root, "public", "audio"), exist_ok=True)
dst = os.path.join(root, "public", "audio", "voice.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(V, "_list.txt"), dst], check=True)
if parts:
    with open(os.path.join(V, "vo.txt"), "w", encoding="utf-8") as f:
        for p in parts: f.write(open(p, encoding="utf-8").read().strip() + "\n")
d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dst], capture_output=True, text=True).stdout.strip()
print(f"готово: {dst}, частей {len(takes)}, длина {float(d):.1f} c")
