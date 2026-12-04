# -*- coding: utf-8 -*-
"""Звук ролика «Что если — мир» целиком по out/events.json + голос.
  python tools/sound/compose.py out/events.json public/audio/voice.wav public/audio/mix.wav
Слои:
  1) МУЗЫКА кодом: весёлый «мультяшный» поп 112,5 BPM (доля = 16 кадров), аккорды по 1 такту, маримба-мотив,
     пиццикато-бас, лёгкие ударные; на смене главы — сбивка и подъём; 4 варианта мотива по главам.
     Под голосом музыка на 18–22 дБ тише речи (огибающая голоса), без голоса — вровень со звуками.
  2) ЗВУКИ событий: click (счётчик +1) = щелчок выключателя (CC0) + гул неона (CC0) + «динь» + саб;
     pop (строка на листе) = поп + шорох бумаги (CC0); strike = маркер; zero/zeros/burn = россыпь колокольчиков;
     turn = «ооо» толпы; cut = тихий свист (CC0), через раз.
  3) ФОН по плану: класс/коридор — гомон (CC0), стадион — ликование (CC0), город — гул.
Итог: стерео 48 кГц; громкость −14 LUFS делает ffmpeg loudnorm в конце."""
import json, sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sd
from sd import SR, load, norm, lp, hp, bp, reverb, stereo, sat, blip, ui_pop, kick, hat, clap, noise_riser, sub_drop
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

EV = json.load(open(sys.argv[1], encoding="utf-8"))
VOICE, OUT = sys.argv[2], sys.argv[3]
DUR = float(EV["duration_s"]); N = int(DUR * SR) + SR
BEAT = float(EV["beat"]); VO = float(EV["voiceAt"])
rng = np.random.default_rng(11)
ev = sorted(EV["events"], key=lambda e: e["t"])
bus = {k: np.zeros((N, 2)) for k in ("music", "fx", "amb")}
def put(name, x, t, gain=1.0, pan=0.0, width=0.0):
    if x is None or len(x) == 0: return
    if x.ndim == 1: x = stereo(x, width=width, pan=pan)
    a = int(t * SR); b = min(N, a + len(x))
    if a < 0: x = x[-a:]; a = 0
    if b > a: bus[name][a:b] += x[:b - a] * gain
_c = {}
def L(name):
    if name not in _c:
        try: _c[name] = load(name)
        except Exception: _c[name] = np.zeros(SR // 10)
    return _c[name]

# ---------------- 1. МУЗЫКА ----------------
def mar(f, dur=0.45):  # маримба: синус + обертон ×4, быстрый спад
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 4.0 * t) * np.exp(-t * 30) + 0.12 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 60)
    return x * np.exp(-t * 7.5) * (1 - np.exp(-t * 2500))
def pizz(f, dur=0.32):
    n = int(dur * SR); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * h * t) / h ** 1.3 for h in (1, 2, 3, 4))
    return lp(x, 1600) * np.exp(-t * 11) * (1 - np.exp(-t * 1800))
def pad(freqs, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * t + i) + 0.3 * np.sin(2 * np.pi * f * 2.003 * t) for i, f in enumerate(freqs)) / len(freqs)
    env = np.minimum(1, t / 0.25) * np.minimum(1, (dur - t) / 0.3).clip(0)
    return lp(x, 1800) * env
hzm = lambda m: 440 * 2 ** ((m - 69) / 12)
# C – Am – F – G (а в главе «СЕМЬЯ» — F – G – Em – Am, мягче)
PROG = [[48, 52, 55], [45, 48, 52], [41, 45, 48], [43, 47, 50]]
PROG2 = [[41, 45, 48], [43, 47, 50], [40, 43, 47], [45, 48, 52]]
MOT = [  # мотивы на такт (доли 0..3.5 шаг 0.5): смещение от тоники аккорда в полутонах, None — пауза
    [12, None, 16, 19, 16, None, 24, None], [19, 16, None, 12, 14, 16, None, None],
    [12, 14, 16, None, 19, None, 16, 14], [24, None, 19, None, 16, 19, 21, None]]
chap = [e for e in ev if e["type"] == "chapter"]
chap_t = [c["t"] for c in chap] + [DUR + 1]
bar = BEAT * 4
nbar = int(DUR / bar) + 1
for b in range(nbar):
    t0 = b * bar
    ci = max(0, sum(1 for x in chap_t if x <= t0) - 1)
    name = chap[ci]["name"] if chap else ""
    prog = PROG2 if name in ("СЕМЬЯ", "ТЫ") else PROG
    ch = prog[b % 4]; root = ch[0]
    calm = name in ("ЦИФРЫ", "ТЫ")
    put("music", pad([hzm(n + 12) for n in ch], bar), t0, 0.16, width=0.6)
    for k in range(4):  # бас на каждую долю, на 3-ю — квинта
        put("music", pizz(hzm(root - 12 + (7 if k == 2 else 0))), t0 + k * BEAT, 0.55)
    mot = MOT[(b + ci) % 4]
    for k, m in enumerate(mot):
        if m is None or (calm and k % 2): continue
        put("music", mar(hzm(root + m)), t0 + k * BEAT / 2, 0.30, pan=0.25 * np.sin(k), width=0.2)
    if not calm:
        for k in range(4): put("music", kick(0.3), t0 + k * BEAT, 0.42 if k % 2 == 0 else 0.0)
        for k in (1, 3): put("music", clap(), t0 + k * BEAT, 0.16, width=0.4)
    for k in range(8): put("music", hat(0.05), t0 + k * BEAT / 2, 0.10 if k % 2 else 0.05, pan=0.3)
for c in chap[1:]:  # сбивка-подъём в главу
    put("music", noise_riser(bar * 0.5, 400, 7000), c["t"] - bar * 0.5, 0.10, width=0.8)
    put("music", sub_drop(0.9), c["t"], 0.35)
# финальный аккорд и затухание
end_t = DUR - 2.4
m = bus["music"]; tt = np.arange(N) / SR
m *= np.clip((DUR - 0.2 - tt) / 2.2, 0, 1)[:, None]

# ---------------- 2. ЗВУКИ СОБЫТИЙ ----------------
def ding(f=1320):
    a = mar(f, 0.6) * 0.7 + mar(f * 1.5, 0.6) * 0.4
    return reverb(a, 1.2, 7000, 0.3)
def sparkle(n=6, base=1800):
    out = np.zeros(int(1.0 * SR))
    for i in range(n):
        b = blip(base * (1 + 0.18 * (i % 4)), 0.08) * (0.8 - i * 0.07)
        a = int(i * 0.06 * SR); out[a:a + len(b)] += b
    return reverb(out, 0.9, 8000, 0.35)
def marker(dur=0.3):
    n = int(dur * SR); t = np.arange(n) / SR
    return bp(rng.standard_normal(n), 1500, 6000) * (0.4 + 0.6 * np.abs(np.sin(t * 40))) * np.minimum(1, (dur - t) / 0.05)
whoosh = ["swoosh.mp3", "woosh_slide.mp3", "whoosh_low.mp3"]
ncut = 0
for e in ev:
    t, ty = e["t"], e["type"]
    if ty == "click":
        put("fx", norm(L("switch_click.mp3"), 0.9), t - 0.01, 0.55)
        put("fx", norm(L("neon_buzz.mp3")[: int(0.9 * SR)], 0.8) * np.linspace(1, 0, int(0.9 * SR))[: len(L("neon_buzz.mp3")[: int(0.9 * SR)])], t, 0.22, width=0.3)
        put("fx", ding(1320 if e.get("shot") not in ("coach7", "fish3") else 990), t + 0.02, 0.32, width=0.4)
        put("fx", sub_drop(0.5, 110, 40), t, 0.4)
    elif ty == "pop":
        put("fx", ui_pop(900 + 200 * (hash(e.get("name", "")) % 3)), t, 0.35)
        put("fx", norm(L("paper.mp3")[: int(0.6 * SR)], 0.6), t - 0.03, 0.22)
    elif ty == "strike":
        put("fx", marker(0.32), t, 0.25)
    elif ty in ("zero", "zeros", "burn", "liars", "big", "a", "b"):
        put("fx", sparkle(8 if ty in ("zeros", "burn") else 4, 2200 if ty != "burn" else 900), t, 0.3, width=0.7)
        if ty in ("burn", "big"): put("fx", sub_drop(0.8), t, 0.35)
    elif ty == "turn":
        put("fx", norm(L("crowd_murmur.mp3")[: int(1.6 * SR)], 0.7) * np.linspace(1, 0, int(1.6 * SR))[: len(L("crowd_murmur.mp3")[: int(1.6 * SR)])], t, 0.35, width=0.8)
        put("fx", norm(L("whoosh_low.mp3"), 0.7), t - 0.1, 0.25)
    elif ty == "open":
        put("fx", norm(L("paper.mp3"), 0.8), t - 0.05, 0.35)
        put("fx", sparkle(5, 1500), t + 0.2, 0.2)
    elif ty == "chapter" and e["t"] > 1:
        put("fx", norm(L("neon_buzz.mp3")[: int(0.5 * SR)], 0.7), t, 0.15)
    elif ty == "cut":
        ncut += 1
        if ncut % 2 == 0 and t > 1: put("fx", norm(L(whoosh[ncut // 2 % 3]), 0.6), t - 0.12, 0.07, width=0.6)
    elif ty == "q":
        put("fx", ding(880), t + 0.3, 0.3)

# ---------------- 3. ФОН ----------------
AMB = {"class": ("class_murmur.mp3", 0.10), "forgot": ("class_murmur.mp3", 0.08), "turn": ("class_murmur.mp3", 0.14), "noBook": ("class_murmur.mp3", 0.12),
       "small": ("class_murmur.mp3", 0.10), "corr": ("class_murmur.mp3", 0.16), "everyone": ("class_murmur.mp3", 0.12), "hall": ("crowd_murmur.mp3", 0.12),
       "fish": ("crowd_murmur.mp3", 0.10), "queue": ("crowd_murmur.mp3", 0.10), "stad": ("crowd_cheer.mp3", 0.30), "coach": ("crowd_murmur.mp3", 0.16),
       "stands": ("crowd_cheer.mp3", 0.34), "boss": ("crowd_murmur.mp3", 0.05), "honest": ("crowd_murmur.mp3", 0.05)}
cuts = [e for e in ev if e["type"] == "cut"]
for i, c in enumerate(cuts):
    t1 = cuts[i + 1]["t"] if i + 1 < len(cuts) else DUR
    for k, (f, g) in AMB.items():
        if c["id"].startswith(k):
            x = L(f); n = int((t1 - c["t"]) * SR)
            if n <= 0: break
            off = int(rng.uniform(0, max(1, len(x) - n - 1))) if len(x) > n else 0
            seg = np.resize(x[off:], n) if len(x) > 0 else np.zeros(n)
            fade = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (0.08 * SR))
            put("amb", norm(seg, 0.8) * fade, c["t"], g, width=0.8)
            break

# ---------------- сведение ----------------
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", VOICE, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
v = np.frombuffer(raw, np.float32).copy()
voice = np.zeros(N); a = int(VO * SR); voice[a:a + len(v)] = v[: N - a]
# огибающая голоса → приглушение музыки (атака 60 мс, отпуск 400 мс)
env = np.abs(voice); win = int(0.05 * SR)
env = np.convolve(env, np.ones(win) / win, "same")
act = (env > 0.01).astype(float)
sm = np.zeros(N); g = 0.0
for i in range(0, N, 480):
    tgt = act[i]; k = 0.35 if tgt > g else 0.06
    g += (tgt - g) * k; sm[i:i + 480] = g
duck = 1.0 - 0.80 * sm          # −14 дБ к базе
music = bus["music"] * duck[:, None]
vr = lambda x: np.sqrt(np.mean(x[act > 0] ** 2) + 1e-12)
V = np.stack([voice, voice], 1)
mv = vr(music[:, 0]); vv = vr(voice)
target = 10 ** (-20 / 20)  # музыка под голосом на 20 дБ тише речи
music *= target * vv / max(mv, 1e-9)
fxs = bus["fx"] * (vv / max(np.abs(bus["fx"]).max(), 1e-9)) * 1.1
amb = bus["amb"] * (vv / max(np.sqrt(np.mean(bus["amb"] ** 2)) * 8, 1e-9))
mix = V * 1.0 + music + fxs + amb
mix = np.tanh(mix / (np.abs(mix).max() + 1e-9) * 1.2) * 0.9
tmp = OUT + ".pre.wav"; sd.save_wav(tmp, mix)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", OUT], check=True)
os.remove(tmp)
mu_db = 20 * np.log10(vr(music[:, 0]) / vv)
quiet = act < 0.5
mq = np.sqrt(np.mean(music[quiet, 0] ** 2)) / max(np.sqrt(np.mean(fxs[quiet, 0] ** 2) + 1e-12), 1e-9)
print(f"готово: {OUT}  музыка под голосом {mu_db:.1f} дБ к речи; без голоса музыка/звуки {20*np.log10(mq+1e-9):.1f} дБ")
