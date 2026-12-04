# -*- coding: utf-8 -*-
"""Саунд-дизайн: синтез + записи CC0 (взято из движка «Механизм изнутри», расширено под «Что если — мир»).
Базовые кирпичи: загрузка и нарезка записей, синтез (музыка, механика, интерфейс), эффекты, сведение."""
import subprocess, numpy as np, json, os
from scipy import signal

SR = 48000
rng = np.random.default_rng(7)
HERE = os.path.dirname(os.path.abspath(__file__))
# библиотека записей CC0: переменная IM_SFX или <скилл>/assets/sfx
LIB = os.environ.get("WIW_SFX", os.path.normpath(os.path.join(HERE, "..", "..", "sfx_lib")))

# ---------- ввод/вывод ----------
def load(name, mono=True):
    p = name if os.path.isabs(name) else os.path.join(LIB, name)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1" if mono else "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    return x if mono else x.reshape(-1, 2)

def save_wav(path, st):
    st = np.clip(st, -1, 1)
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", path],
                       input=st.astype(np.float32).tobytes())
    return p.returncode == 0

def cut(x, start, dur, fade_in=0.003, fade_out=0.05):
    a = int(start * SR); b = min(len(x), a + int(dur * SR))
    y = x[a:b].copy()
    fi = max(1, int(fade_in * SR)); fo = max(1, int(fade_out * SR))
    y[:fi] *= np.linspace(0, 1, fi); y[-fo:] *= np.linspace(1, 0, fo)
    return y

def norm(x, peak=0.9):
    m = np.abs(x).max()
    return x * (peak / m) if m > 0 else x

def trim_silence(x, thr=0.02):
    idx = np.where(np.abs(x) > thr * np.abs(x).max())[0]
    return x[idx[0]:] if len(idx) else x

# ---------- эффекты ----------
def lp(x, fc, order=2):
    b, a = signal.butter(order, min(fc, SR * 0.45) / (SR / 2), "low"); return signal.lfilter(b, a, x)

def hp(x, fc, order=2):
    b, a = signal.butter(order, fc / (SR / 2), "high"); return signal.lfilter(b, a, x)

def bp(x, f1, f2, order=2):
    b, a = signal.butter(order, [f1 / (SR / 2), min(f2, SR * 0.45) / (SR / 2)], "band"); return signal.lfilter(b, a, x)

def lp_sweep(x, fc_curve, block=256):
    """Фильтр с меняющейся частотой среза (fc_curve — массив на каждый сэмпл)."""
    y = np.zeros_like(x); zi = None
    for i in range(0, len(x), block):
        fc = float(np.clip(fc_curve[min(i, len(fc_curve) - 1)], 40, SR * 0.45))
        b, a = signal.butter(2, fc / (SR / 2), "low")
        if zi is None: zi = signal.lfilter_zi(b, a) * 0
        y[i:i + block], zi = signal.lfilter(b, a, x[i:i + block], zi=zi)
    return y

def resample_rate(x, rate):
    """Проиграть звук быстрее/медленнее (меняет высоту, как плёнка)."""
    n = int(len(x) / rate)
    return np.interp(np.arange(n) * rate, np.arange(len(x)), x)

def reverb(x, size=1.6, damp=4000, mix=0.3, seed=3):
    r = np.random.default_rng(seed)
    n = int(size * SR)
    ir = r.standard_normal(n) * np.exp(-np.linspace(0, 7, n))
    ir = lp(ir, damp); ir[:int(0.012 * SR)] = 0; ir /= np.sqrt(np.sum(ir ** 2))
    wet = signal.fftconvolve(x, ir)[:len(x)]
    return x * (1 - mix) + wet * mix

def stereo(x, width=0.0, pan=0.0, delay_ms=0.0):
    l = x * np.sqrt(0.5 * (1 - pan)); r = x * np.sqrt(0.5 * (1 + pan))
    if delay_ms:
        d = int(delay_ms * SR / 1000); r = np.concatenate([np.zeros(d), r])[:len(x)]
    if width:
        side = hp(x, 300) * width; l = l + side; r = r - side
    return np.stack([l, r], 1)

def sat(x, drive=2.0):
    return np.tanh(x * drive) / np.tanh(drive)

def env_adsr(n, a=0.005, d=0.1, s=0.6, r=0.2):
    a_, d_, r_ = int(a * SR), int(d * SR), int(r * SR)
    s_ = max(0, n - a_ - d_ - r_)
    return np.concatenate([np.linspace(0, 1, a_), np.linspace(1, s, d_), np.full(s_, s), np.linspace(s, 0, r_)])[:n]

# ---------- синтез: интерфейс и механика ----------
def blip(freq=1800, dur=0.06, kind="sine"):
    t = np.arange(int(dur * SR)) / SR
    w = np.sin(2 * np.pi * freq * t) if kind == "sine" else signal.square(2 * np.pi * freq * t) * 0.5
    return w * np.exp(-t * 60) * (1 - np.exp(-t * 4000))

def ui_pop(base=1200):
    a = blip(base, 0.05); b = blip(base * 1.5, 0.07)
    out = np.zeros(int(0.12 * SR)); out[:len(a)] += a; out[int(0.03 * SR):int(0.03 * SR) + len(b)] += b * 0.8
    return reverb(out, 0.6, 6000, 0.2)

def metal_tick(freq=3200, dur=0.09, bright=1.0):
    """Короткий металлический щелчок: модальный синтез (несколько неравных мод)."""
    t = np.arange(int(dur * SR)) / SR
    modes = [1.0, 2.76, 5.40, 8.93]
    x = sum(np.sin(2 * np.pi * freq * m * t + rng.uniform(0, 6)) * np.exp(-t * (40 + 35 * m)) / (1 + i)
            for i, m in enumerate(modes))
    click = rng.standard_normal(len(t)) * np.exp(-t * 900) * 0.6 * bright
    return hp(x + click, 400)

def metal_clank(freq=180, dur=0.6):
    """Тяжёлый металлический удар (вход синхронизатора, сцепление зубьев)."""
    t = np.arange(int(dur * SR)) / SR
    modes = [1.0, 1.59, 2.14, 2.65, 3.91, 5.4]
    x = sum(np.sin(2 * np.pi * freq * m * t) * np.exp(-t * (6 + 5 * m)) / (1 + 0.5 * i) for i, m in enumerate(modes))
    thump = np.sin(2 * np.pi * 55 * t * np.exp(-t * 8)) * np.exp(-t * 18)
    noise = bp(rng.standard_normal(len(t)), 800, 6000) * np.exp(-t * 60)
    return sat(x * 0.6 + thump * 0.9 + noise * 0.4, 1.5)

def gear_whine(dur, f_curve, teeth_harm=(1, 2, 3, 5), noise=0.25):
    """Тональный вой шестерён: частота зацепления f_curve (Гц, на сэмпл), гармоники и шум."""
    n = int(dur * SR); f = np.resize(f_curve, n)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(ph * h) / (h ** 1.2) for h in teeth_harm)
    nz = bp(rng.standard_normal(n), 300, 5000)
    am = 1 + 0.15 * np.sin(ph / 7.3)
    return (x + nz * noise) * am

def click_train(dur, rate_curve, tick, jitter=0.08, accent_every=0):
    """Цепочка отдельных щелчков зубьев с частотой rate_curve (щелчков в секунду).
    tick — один звук или список; из списка каждый щелчок берётся случайно, чтобы не было «жужжания» одной ноты."""
    ticks = tick if isinstance(tick, (list, tuple)) else [tick]
    L = max(len(t_) for t_ in ticks)
    n = int(dur * SR); out = np.zeros(n + L)
    rate = np.resize(rate_curve, n); acc = 0.0; k = 0
    for i in range(0, n, 32):
        acc += rate[i] * 32 / SR
        while acc >= 1:
            acc -= 1; k += 1
            pos = i + int(rng.uniform(-jitter, jitter) * SR / max(rate[i], 1))
            pos = max(0, pos); g = 1.0 if (accent_every and k % accent_every == 0) else 0.7
            g *= rng.uniform(0.8, 1.0)
            tk = ticks[rng.integers(len(ticks))]
            out[pos:pos + len(tk)] += tk * g
    return out[:n]

def tape_stop(x, dur, start_rate=1.0, end_rate=0.15):
    """Эффект «плёнка тормозит»: rate падает по кривой."""
    n = int(dur * SR)
    r = np.linspace(start_rate, end_rate, n) ** 1.6 if start_rate > end_rate else np.linspace(start_rate, end_rate, n) ** 0.6
    pos = np.cumsum(r); pos = pos[pos < len(x) - 1]
    return np.interp(pos, np.arange(len(x)), x)

def sub_drop(dur=1.2, f0=120, f1=32):
    t = np.arange(int(dur * SR)) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 5)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.5)

def noise_riser(dur=2.0, f0=300, f1=9000):
    n = int(dur * SR); t = np.linspace(0, 1, n)
    x = rng.standard_normal(n)
    y = lp_sweep(x, f0 * (f1 / f0) ** (t ** 2))
    return hp(y, 200) * t ** 2.2

def shimmer(dur=1.5, base=880):
    """Блестящий металлический хвост (детали разлетаются)."""
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros(len(t))
    for k in range(9):
        f = base * (1 + k * 0.618) * rng.uniform(0.98, 1.02)
        out += np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * (3 + k)) * (1 + 0.5 * np.sin(2 * np.pi * (5 + k) * t))
    return reverb(out / 9, 2.2, 7000, 0.5)

# ---------- музыка ----------
A4 = 440.0
def hz(semi_from_a4): return A4 * 2 ** (semi_from_a4 / 12)

def saw(f, n, detune=0.0):
    t = np.arange(n) / SR
    return sum(signal.sawtooth(2 * np.pi * f * (1 + d) * t + rng.uniform(0, 6)) for d in (-detune, 0, detune)) / 3

def kick(dur=0.35):
    t = np.arange(int(dur * SR)) / SR
    f = 45 + 110 * np.exp(-t * 32)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    clickk = hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 400) * 0.3
    return sat(x + clickk, 1.8)

def hat(dur=0.06, open_=False):
    t = np.arange(int((0.25 if open_ else dur) * SR)) / SR
    return hp(rng.standard_normal(len(t)), 7000) * np.exp(-t * (18 if open_ else 90))

def clap():
    t = np.arange(int(0.3 * SR)) / SR
    x = bp(rng.standard_normal(len(t)), 900, 5000)
    env = sum(np.exp(-np.maximum(t - d, 0) * 60) * (t >= d) for d in (0, 0.011, 0.022)) + 0.6 * np.exp(-t * 14)
    return reverb(x * env, 0.9, 5000, 0.25)

def pluck(f, dur=0.25, cutoff=2400):
    n = int(dur * SR); t = np.arange(n) / SR
    x = signal.sawtooth(2 * np.pi * f * t) * 0.6 + signal.square(2 * np.pi * f * 2 * t) * 0.15
    return lp(x, cutoff) * np.exp(-t * 14) * (1 - np.exp(-t * 3000))
