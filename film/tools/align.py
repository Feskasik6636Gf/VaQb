# -*- coding: utf-8 -*-
"""Пословные тайминги озвучки.
  python tools/align.py voice/vo.txt public/audio/voice.wav src/film/words.json [ru]
Распознаёт голос faster-whisper (слова со временем), сопоставляет со словами сценария
(в субтитры идёт текст сценария, а не то, что услышал распознаватель) и сохраняет
{"duration", "words": [{"w": слово, "s": начало, "e": конец, "line": номер строки}], "lines"}.
Если совпало меньше 85 % слов, распознавание само повторяется по-другому (без подсказки текстом,
затем с отсечением тишины) и берётся лучший проход: одна и та же запись может дать 47 % и 91 %.
Только если все проходы < 85 % — диктор действительно читает не то: переозвучить.
"""
import sys as _sys
try:  # русский вывод в любом терминале Windows
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    _sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import sys, json, re, wave, difflib, subprocess, os, tempfile
import numpy as np

def norm(w):
    return re.sub(r"[^a-zа-яіїєґ0-9]", "", w.lower().replace("ё", "е"))

def load16k(path):
    # читаем через ffmpeg + numpy: встроенное чтение faster-whisper падает на части версий PyAV
    tmp = os.path.join(tempfile.gettempdir(), "yih_align_16k.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "1", "-ar", "16000", tmp], check=True)
    w = wave.open(tmp)
    return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768

def main():
    txt, audio, out = sys.argv[1], sys.argv[2], sys.argv[3]
    lang = sys.argv[4] if len(sys.argv) > 4 else "ru"
    lines = [l.strip() for l in open(txt, encoding="utf-8").read().splitlines() if l.strip()]
    base = []
    for li, l in enumerate(lines):
        for tok in l.split():
            if norm(tok):
                base.append({"w": tok, "line": li})
            elif base:  # тире и прочие знаки приклеиваем к предыдущему слову
                base[-1]["w"] += " " + tok
    from faster_whisper import WhisperModel
    a = load16k(audio)
    total = len(a) / 16000
    model = WhisperModel(os.environ.get("YIH_WHISPER", "small"), device="cpu", compute_type="int8")
    keys = [norm(x["w"]) for x in base]

    def recognize(prompt, vad):
        kw = dict(word_timestamps=True, language=lang, vad_filter=vad)
        if prompt:
            kw["initial_prompt"] = " ".join(lines)[:800]
        segs, _ = model.transcribe(a, **kw)
        heard = []
        for s in segs:
            for w in s.words:
                if norm(w.word):
                    heard.append((norm(w.word), float(w.start), float(w.end)))
        sm = difflib.SequenceMatcher(None, keys, [h[0] for h in heard], autojunk=False)
        ops = sm.get_opcodes()
        matched = sum(i2 - i1 for tag, i1, i2, j1, j2 in ops if tag == "equal")
        return 100 * matched / max(1, len(base)), heard, ops

    passes = [("с подсказкой текстом", True, False), ("без подсказки", False, False), ("без подсказки, с отсечением тишины", False, True)]
    best = None
    for name, prompt, vad in passes:
        pct, heard, ops = recognize(prompt, vad)
        print(f"проход «{name}»: совпало {pct:.0f}%")
        if best is None or pct > best[0]:
            best = (pct, heard, ops, name)
        if pct >= 85:
            break
    pct, heard, ops, name = best
    script = [dict(x) for x in base]
    for tag, i1, i2, j1, j2 in ops:
        if tag == "equal":
            for k in range(i2 - i1):
                script[i1 + k]["s"], script[i1 + k]["e"] = heard[j1 + k][1], heard[j1 + k][2]
        elif tag == "replace" and j2 > j1:
            t0, t1 = heard[j1][1], heard[j2 - 1][2]
            n = i2 - i1
            for k in range(n):
                script[i1 + k]["s"] = t0 + (t1 - t0) * k / n
                script[i1 + k]["e"] = t0 + (t1 - t0) * (k + 1) / n
    # дыры: растягиваем между соседями
    i = 0
    while i < len(script):
        if "s" not in script[i]:
            prev = script[i - 1]["e"] if i > 0 else 0.0
            j = i
            while j < len(script) and "s" not in script[j]:
                j += 1
            nxt = script[j]["s"] if j < len(script) else total
            n = j - i
            for k in range(n):
                script[i + k]["s"] = prev + (nxt - prev) * k / n
                script[i + k]["e"] = prev + (nxt - prev) * (k + 1) / n
            i = j
        else:
            i += 1
    for x in script:
        x["s"], x["e"] = round(x["s"], 3), round(max(x["e"], x["s"] + 0.05), 3)
    json.dump({"duration": round(total, 3), "words": script, "lines": lines}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"ИТОГ (проход «{name}»): слов в сценарии {len(script)}, услышано {len(heard)}, совпало {pct:.0f}%, длина {total:.2f} c, темп {len(script) / total:.2f} сл/с")
    if pct < 85:
        print("ВНИМАНИЕ: меньше 85 % во всех проходах — сверь строку «услышано» с текстом: диктор пропустил или исказил фразы. Тогда переозвучить.")
    print("услышано:", " ".join(h[0] for h in heard))
    for li, l in enumerate(lines):
        ws = [x for x in script if x["line"] == li]
        if ws:
            print(f"  [{li}] {ws[0]['s']:.2f}–{ws[-1]['e']:.2f}  {l[:60]}")
    for n_, x in enumerate(script):
        pass
    print("номера слов для at(): " + " ".join(f"{n_}:{norm(x['w'])}" for n_, x in enumerate(script)))

if __name__ == "__main__":
    main()
