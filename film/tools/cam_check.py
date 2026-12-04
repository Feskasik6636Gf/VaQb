# -*- coding: utf-8 -*-
"""Проверка камеры и монтажа готового ролика по меркам конкурента (references/CAMERA_LIGHT.md §2, §4).
  python tools/cam_check.py out/film.mp4
Меряет каждый кадр (оптический поток): сколько времени камера стоит, как часто меняется ракурс (склейка или пролёт),
есть ли медленный наезд. Нужен opencv: pip install opencv-python-headless (иначе проверка пропускается).
Планка (у конкурента): статика ≤ 15 % (у него 4 %), смена ракурса каждые ≤ 4 с (у него 2–3,5 с),
быстрых пролётов ≥ 6 в минуту (у него ≈ 22), наезд/отъезд на ≥ 50 % спокойных участков (у него 90 %)."""
import json
import subprocess
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
try:
    import cv2
except ImportError:
    print("cam_check: нет opencv (pip install opencv-python-headless) — проверка камеры пропущена"); sys.exit(0)

BAR = {"static": 0.15, "change_sec": 4.0, "fast_per_min": 6, "push_share": 0.5}


def main(src):
    W, H = 384, 216
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                                      "-of", "json", src], capture_output=True, text=True).stdout)
    a, b = info["streams"][0]["r_frame_rate"].split("/"); fps = float(a) / float(b)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    prev = None; flow = []; scale = []; cut = []; dxs = []; M = None; lk = dict(winSize=(21, 21), maxLevel=3)
    while True:
        buf = p.stdout.read(W * H)
        if len(buf) < W * H: break
        g = np.frombuffer(buf, np.uint8).reshape(H, W)
        if prev is not None:
            pd = float(np.abs(g.astype(np.int16) - prev.astype(np.int16)).mean() / 255)
            pts = cv2.goodFeaturesToTrack(prev, 250, 0.01, 6)
            v, sc, inl, M = 99.0, 1.0, 0.0, None
            if pts is not None and len(pts) >= 12:
                nx, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, pts, None, **lk)
                ok = st.ravel() == 1
                if ok.sum() >= 10:
                    M, il = cv2.estimateAffinePartial2D(pts[ok], nx[ok], method=cv2.RANSAC, ransacReprojThreshold=1.5)
                    if M is not None and il is not None:
                        inl = float(il.mean()); sc = float(np.hypot(M[0, 0], M[1, 0]))
                        v = float(np.median(np.linalg.norm((nx[ok] - pts[ok]).reshape(-1, 2), axis=1)))
            flow.append(v if inl > 0.25 else (30.0 if pd > 0.06 else 0.0)); scale.append(sc); cut.append(pd > 0.12 and inl < 0.3)
            dxs.append(float(M[0, 2]) if inl > 0.25 and M is not None else 0.0)
        prev = g
    flow = np.array(flow); scale = np.array(scale); n = len(flow); dur = n / fps
    dxs = np.array(dxs)
    fast = flow >= 4
    segs = []; i = 0
    while i < n:
        if fast[i]:
            j = i
            while j < n and fast[j]: j += 1
            if j - i >= 4:
                if segs and i - segs[-1][1] < 0.4 * fps: segs[-1] = (segs[-1][0], j)   # один пролёт, не два
                else: segs.append((i, j))
            i = j
        else: i += 1
    fast_n = len(segs)
    infast = np.zeros(n, bool)
    for a, b in segs: infast[a:b] = True
    cuts = []
    for i in np.nonzero(np.array(cut))[0]:
        if not infast[i] and (not cuts or i - cuts[-1] > 0.4 * fps): cuts.append(i)
    change = dur / max(fast_n + len(cuts), 1)
    # наезд/отъезд на спокойных участках ≥ 1,5 с
    slow = flow < 4; spans = []; i = 0
    while i < n:
        if slow[i]:
            j = i
            while j < n and slow[j]: j += 1
            if j - i >= 1.5 * fps: spans.append((i, j))
            i = j
        else: i += 1
    zs = [abs(np.log(np.clip(scale[a:b], 0.9, 1.1)).sum()) / ((b - a) / fps) * 100 for a, b in spans]
    pans = [abs(dxs[a:b].sum()) * 1920 / W / ((b - a) / fps) for a, b in spans]
    push = float(np.mean([z > 0.5 for z in zs])) if zs else 0.0
    # статика: спокойный участок без наезда (< 0,5 %/с) и без панорамы (< 8 px/с) — доля времени
    tot = sum(b - a for a, b in spans) or 1
    static = sum((b - a) for (a, b), z, pp in zip(spans, zs, pans) if z < 0.5 and pp < 8) / n
    res = {"static": static, "change_sec": change, "fast_per_min": fast_n / dur * 60, "push_share": push}
    bad = []
    if res["static"] > BAR["static"]: bad.append(f"камера стоит {static * 100:.0f} % времени (≤ 15 %): на каждом плане медленный наезд 2–4 %/с (engine/camera.ts plan)")
    if res["change_sec"] > BAR["change_sec"]: bad.append(f"ракурс меняется раз в {change:.1f} с (≤ 4 с): добавь пролёты 0,3 с между крупным/средним/через плечо")
    if res["fast_per_min"] < BAR["fast_per_min"]: bad.append(f"пролётов {res['fast_per_min']:.0f}/мин (≥ 6): смена ракурса внутри локации — пролётом, не склейкой")
    if res["push_share"] < BAR["push_share"]: bad.append(f"наезд/отъезд на {push * 100:.0f} % спокойных планов (≥ 50 %)")
    print(f"камера: статика {static * 100:.0f} % · смена ракурса раз в {change:.1f} с · пролётов {res['fast_per_min']:.0f}/мин · наезд на {push * 100:.0f} % планов")
    print("  эталон: статика 4 % · раз в 2–3,5 с · ≈ 22/мин · 90 %")
    for b in bad: print("  ✗", b)
    print("OK — камера как у эталона" if not bad else "Камера ниже планки (references/CAMERA_LIGHT.md)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    if len(sys.argv) < 2: print(__doc__); sys.exit(1)
    main(sys.argv[1])
