# -*- coding: utf-8 -*-
"""Запасная бесплатная озвучка edge-tts (когда Gemini / ElevenLabs / Fish недоступны).
  python tools/tts_edge.py voice/vo.txt voice/take.wav [--voice ru-RU-DmitryNeural] [--rate +30%]
Каждая строка vo.txt озвучивается отдельно и склеивается с паузой 0,25 с — так ровнее интонация.
Сервис иногда не отвечает (NoAudioReceived) или зависает: на каждую строку 5 попыток с тайм-аутом 45 с.
Скорость по умолчанию +30 %: при +12 % выходит около 2,1 слова/с, а цель ролика — 2,8–3,1.
"""
import sys as _sys
try:  # русский вывод в любом терминале Windows
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    _sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import argparse, asyncio, os, subprocess, sys, tempfile

ap = argparse.ArgumentParser()
ap.add_argument("txt"); ap.add_argument("out")
ap.add_argument("--voice", default="ru-RU-DmitryNeural")
ap.add_argument("--rate", default="+30%")
ap.add_argument("--pitch", default="-2Hz")
ap.add_argument("--pause", type=float, default=0.25)
ap.add_argument("--tries", type=int, default=5)
ap.add_argument("--timeout", type=float, default=45)
a = ap.parse_args()

async def say(text, path):
    import edge_tts
    last = None
    for attempt in range(1, a.tries + 1):
        try:
            if os.path.exists(path):
                os.remove(path)
            await asyncio.wait_for(edge_tts.Communicate(text, a.voice, rate=a.rate, pitch=a.pitch).save(path), timeout=a.timeout)
            if os.path.exists(path) and os.path.getsize(path) > 2000:
                return
            last = "пустой файл"
        except asyncio.TimeoutError:
            last = f"тайм-аут {a.timeout:.0f} с"
        except Exception as e:  # NoAudioReceived, обрыв сети и т. п.
            last = f"{type(e).__name__}: {e}"
        print(f"  попытка {attempt}/{a.tries} не удалась ({last}), повтор…")
        await asyncio.sleep(1.5 * attempt)
    raise RuntimeError(f"edge-tts не ответил за {a.tries} попыток: {last}")

async def main():
    lines = [l.strip() for l in open(a.txt, encoding="utf-8").read().splitlines() if l.strip()]
    tmp = tempfile.mkdtemp(prefix="yih_tts_")
    parts = []
    for i, l in enumerate(lines):
        p = os.path.join(tmp, f"{i:02d}.mp3")
        print(f"[{i + 1}/{len(lines)}] {l[:50]}")
        await say(l, p)
        parts.append(p)
    lst = os.path.join(tmp, "list.txt")
    sil = os.path.join(tmp, "sil.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(a.pause), sil], check=True)
    wavs = []
    for p in parts:
        w = p[:-4] + ".wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-ar", "44100", "-ac", "1",
                        "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse", w], check=True)
        wavs.append(w)
    with open(lst, "w", encoding="utf-8") as f:
        for i, w in enumerate(wavs):
            f.write("file '%s'\n" % w.replace("\\", "/"))
            if i < len(wavs) - 1:
                f.write("file '%s'\n" % sil.replace("\\", "/"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-ar", "44100", "-ac", "1", a.out], check=True)
    words = sum(len(l.split()) for l in lines)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.out], capture_output=True, text=True).stdout.strip() or 0)
    if dur:
        print(f"готово: {a.out}, {dur:.1f} с, темп {words / dur:.2f} сл/с (цель 2,8–3,1; остаток доберёт voice_prep.py --target-wps 2.9)")

try:
    asyncio.run(main())
except RuntimeError as e:
    print("ОШИБКА:", e)
    print("Проверь интернет и повтори; если сервис лежит — вернись к голосу в браузере (references/VOICE.md).")
    sys.exit(1)
