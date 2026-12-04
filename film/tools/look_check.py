# -*- coding: utf-8 -*-
"""Автопроверка кадров против числовой планки стиля (references/style.md §Планка) + контактные листы.
  python tools/look_check.py out/film.mp4 [--every 0.5] [--sheets out/sheets]
  python tools/look_check.py out/stills            (папка с jpg — проверка пробных кадров до полного рендера)
Каждый кадр меряется так (на копии 480×270):
  contrast  — СКО яркости, планка ≥ 0.13 (плоский серый кадр — брак);
  detail    — доля пикселей-границ (Собель > 0.12), планка ≥ 0.035 (пустая стена/пол на весь кадр — брак);
  color     — «цветность» Hasler–Süsstrunk, планка ≥ 28;
  tones     — число различимых тонов яркости (гистограмма 16 корзин > 1 %), планка ≥ 7 (ступенчатый свет даёт 8–12);
  dark      — доля почти чёрных пикселей ≤ 0.45 (провал света/пустой кадр);
  ink       — v2 «рисованность»: доля пикселей-линий обводки на кадре 960×540 (тёмный гребень: оба соседа через 4 px
              светлее на 0.10, сам пиксель Y < 0.4). Планка ≥ 0.009. Замеры по кадрам: голое 3D v1 — 0.006,
              пример v2 — 0.012–0.013, рисованный оригинал жанра — 0.012;
  sat       — средняя насыщенность (HSV S), планка ≥ 0.30 («молочная дымка» даёт 0.2);
  bright    — медиана яркости ≤ 0.60 (пересвеченный мир: было 0.76 на рынке; эталон 0.38–0.47);
  milky     — доля «молочных» пикселей (Y > 0.8 и S < 0.15) ≤ 0.10 (было 33 % на рынке; эталон 0.5–4 %).
              Если ловит локацию — python tools/world_grade.py <id> (подгонка яркости мира), не трогая персонажей.
Эталон — кадры ролика-примера: средние значения записаны в EXAMPLE ниже; кадр, который хуже эталона более чем
на 35 % по двум мерам сразу, тоже помечается. Код возврата 1 — если брака больше 5 % кадров."""
import sys, os, subprocess, glob, json, argparse
import numpy as np
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BAR = {"contrast": 0.13, "detail": 0.035, "color": 28, "tones": 7, "ink": 0.009, "sat": 0.30}
EXAMPLE = {"contrast": 0.214, "detail": 0.061, "color": 60, "tones": 11}  # средние по ролику-примеру (счётчик лжи); оригинал жанра: 0.23 / 0.083 / 46 / 13.7

def measure(im):
    a = np.asarray(im.convert("RGB").resize((480, 270)), dtype=np.float32) / 255
    Y = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    gx = np.abs(np.diff(Y, axis=1))[:-1, :]; gy = np.abs(np.diff(Y, axis=0))[:, :-1]
    rg = a[..., 0] - a[..., 1]; yb = 0.5 * (a[..., 0] + a[..., 1]) - a[..., 2]
    col = (np.sqrt(rg.std() ** 2 + yb.std() ** 2) + 0.3 * np.sqrt(rg.mean() ** 2 + yb.mean() ** 2)) * 255
    h, _ = np.histogram(Y, 16, (0, 1))
    g = np.asarray(im.convert("L").resize((960, 540)), dtype=np.float32) / 255; k = 4; c = g[k:-k, k:-k]
    rx = np.minimum(g[k:-k, :-2 * k], g[k:-k, 2 * k:]) - c; ry = np.minimum(g[:-2 * k, k:-k], g[2 * k:, k:-k]) - c
    ink = float(((np.maximum(rx, ry) > 0.10) & (c < 0.4)).mean())
    mxc = a.max(axis=2); mnc = a.min(axis=2); sat = float(np.where(mxc > 0.02, (mxc - mnc) / np.maximum(mxc, 1e-3), 0).mean())
    milky = float(((Y > 0.8) & (np.where(mxc > 0.02, (mxc - mnc) / np.maximum(mxc, 1e-3), 0) < 0.15)).mean())
    return {"bright": float(np.median(Y)), "milky": milky, "ink": ink, "sat": sat, "contrast": float(Y.std()), "detail": float(((gx + gy) > 0.12).mean()), "color": float(col),
            "tones": int((h / h.sum() > 0.01).sum()), "dark": float((Y < 0.05).mean())}

def frames_from_video(path, every, tmp):
    os.makedirs(tmp, exist_ok=True)
    for f in glob.glob(os.path.join(tmp, "f_*.jpg")): os.remove(f)
    subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={1/every},scale=960:540", os.path.join(tmp, "f_%05d.jpg")], check=True)
    return sorted(glob.glob(os.path.join(tmp, "f_*.jpg")))

def sheets(files, out, every, cols=6, rows=5):
    os.makedirs(out, exist_ok=True); W, H = 320, 180; per = cols * rows
    for s in range(0, len(files), per):
        im = Image.new("RGB", (W * cols, H * rows), (20, 20, 30))
        for i, f in enumerate(files[s:s + per]):
            im.paste(Image.open(f).resize((W, H)), ((i % cols) * W, (i // cols) * H))
        p = os.path.join(out, f"sheet_{s // per + 1:02d}_{s * every:06.1f}s.jpg"); im.save(p, quality=85)
    print("листы:", out)

ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("--every", type=float, default=0.5); ap.add_argument("--sheets", default=None)
a = ap.parse_args()
if os.path.isdir(a.src): files = sorted(glob.glob(os.path.join(a.src, "*.jpg")) + glob.glob(os.path.join(a.src, "*.png")))
else: files = frames_from_video(a.src, a.every, os.path.join(os.path.dirname(a.src) or ".", "_lookframes"))
bad, allm = [], []
for i, f in enumerate(files):
    m = measure(Image.open(f)); allm.append(m)
    fails = [k for k, v in BAR.items() if m[k] < v] + (["dark"] if m["dark"] > 0.45 else []) + \
        (["bright (пересвет мира → tools/world_grade.py)"] if m["bright"] > 0.60 else []) + (["milky (молочная дымка → tools/world_grade.py)"] if m["milky"] > 0.10 else [])
    worse = [k for k in EXAMPLE if m[k] < EXAMPLE[k] * 0.65]
    if fails or len(worse) >= 2:
        bad.append(f); t = i * a.every
        print(f"{os.path.basename(f)} (~{t:.1f} c): ниже планки {fails} хуже эталона {worse}  " + " ".join(f"{k}={m[k]:.3f}" for k in m))
avg = {k: round(float(np.mean([m[k] for m in allm])), 3) for k in allm[0]} if allm else {}
print(f"кадров {len(files)}, брак {len(bad)} ({100*len(bad)/max(1,len(files)):.1f} %), средние {json.dumps(avg, ensure_ascii=False)}")
if a.sheets and files: sheets(files, a.sheets, a.every)
sys.exit(1 if len(bad) > 0.05 * max(1, len(files)) else 0)
