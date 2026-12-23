"""Разбор сценария и авто-режиссура озвучки.

Принцип: исходный текст НЕ редактируется ни при каких условиях. «Режиссёр»
(эвристика или LLM) возвращает только РЕЖИССЁРСКИЕ УКАЗАНИЯ к предложениям
по индексу; текст для TTS собираем мы сами из оригинальных предложений.
Заголовки сцен и название ролика не озвучиваются.
"""
import re
from dataclasses import dataclass

ABBR = ("Mr.", "Mrs.", "Ms.", "Dr.", "St.", "vs.")


@dataclass
class Sentence:
    text: str
    para: int          # номер абзаца
    scene_start: bool  # первое предложение сцены
    para_start: bool


@dataclass
class Direction:
    emotion: str = ""   # "tense, shaken" — пойдёт в [скобки]
    pause_before: bool = False


def split_sentences(text: str):
    out = []
    for p in re.split(r"(?<=[.!?])\s+", text.strip()):
        if out and out[-1].endswith(ABBR):
            out[-1] += " " + p
        else:
            out.append(p)
    return [s for s in out if s]


def is_heading(line: str) -> bool:
    s = line.strip()
    return bool(s) and not re.search(r"[.!?…\"”»“]$", s) and len(s.split()) <= 6


def is_title(line: str) -> bool:
    s = line.strip()
    return len(s) > 8 and s == s.upper() and any(c.isalpha() for c in s)


def parse_script(raw: str):
    """-> список Sentence; заголовки сцен и название отбрасываются."""
    sents, new_scene, para = [], True, -1
    first = True
    for line in raw.splitlines():
        s = line.strip()
        if not s or s.lower().startswith("сценарий:"):
            continue
        is_first, first = first, False
        # название (КАПСОМ) считаем только первой строкой файла: ЗАГЛАВНЫЕ строки внутри истории озвучиваются
        if (is_first and is_title(s)) or is_heading(s):
            new_scene = True
            continue
        para += 1
        for i, t in enumerate(split_sentences(s)):
            sents.append(Sentence(t, para, new_scene and i == 0, i == 0))
        new_scene = False
    return sents


# ---------------- эвристический режиссёр (без сети) ----------------
MOODS = [
    (r"^(ow|ouch)\b", "pained, shocked"),
    (r"\b(clown|slowpoke|dummy)\b", "laughing, mocking"),
    (r"^(i said|hard ground only)", "firm, a little annoyed"),
    (r"\b(shreds?|cracks?|smoke|groans?|snaps?|pops?|slams?|slaps?|shoves?|kicks?|sinks?|swallow|stalls?|dies|freezes?|burns?|aches?)\b", "tense, intense"),
    (r"\b(dead quiet|silent|dust hangs|vanished)\b", "hushed, awestruck"),
    (r"\b(explode|blast|launch(es)?|clears the 10-foot|feather|cheer(ing|s)?|towed)\b", "triumphant, energetic"),
    (r"\b(quit|locked|latches stay shut|promised?)\b", "quiet, serious"),
    (r"\b(sleep|slowly|gently|gentle|nod|smiles?|soft)\b", "calm, soft"),
    (r"\b(starving|trembling)\b", "weary"),
]


def _mood(s: str):
    t = s.strip()
    if t.endswith("?"):
        return "surprised" if re.match(r"^(wait|what is wrong)", t, re.I) else "curious"
    for rx, tag in MOODS:
        if re.search(rx, t, re.I):
            return tag
    if t.endswith("!"):
        return "excited, loud"
    return ""


def heuristic_directions(sents):
    dirs, last_mood = [], None
    for i, s in enumerate(sents):
        d = Direction()
        prev = sents[i - 1] if i else None
        if s.scene_start and i > 0:
            d.pause_before = True
        if (prev and prev.para == s.para and len(s.text.split()) <= 4 and len(prev.text.split()) >= 6
                and not s.text.endswith(("?", "!"))):
            d.pause_before = True  # короткая «панчлайн»-фраза после длинной
        m = _mood(s.text)
        d.emotion = m if m != last_mood else ""
        if m == "" and last_mood not in (None, ""):
            d.emotion = "calm, narrating"  # вернуть нейтральный тон после эмоции
        last_mood = m
        dirs.append(d)
    if sents and sents[-1].text.endswith("?"):
        dirs[-1] = Direction("soft, slow, thoughtful", True)  # финальный вопрос зрителю
    return dirs


# ---------------- сборка текста для TTS ----------------
def render(sents, dirs):
    """Список (абзац, строка_с_тегами, эмоция_предложения). Оригинал не трогаем."""
    units = []
    for s, d in zip(sents, dirs):
        tags = ("[pause] " if d.pause_before else "") + (f"[{d.emotion}] " if d.emotion else "")
        units.append((s.para, tags + s.text, d.emotion))
    return units


def chunk_units(units, limit=1200):
    """Режем на запросы по границам предложений. Новый запрос всегда начинается
    с тега эмоции (контекст между запросами теряется)."""
    chunks, cur, para, last = [], "", None, ""
    for p, text, emo in units:
        if emo:
            last = emo
        if cur and len(cur) + len(text) + 1 > limit:
            chunks.append(cur); cur = ""
            if not text.startswith("[") and last:
                text = f"[{last}] " + text
        sep = "" if not cur else ("\n\n" if p != para else " ")
        cur += sep + text
        para = p
    if cur:
        chunks.append(cur)
    return chunks


TAG_RX = re.compile(r"\[[^\]]*\]|</?(?:whisper|emphasis|soft|fast|slow|stress|forceful)>")


def strip_tags(text: str) -> str:
    return re.sub(r"\s+", " ", TAG_RX.sub(" ", text)).strip()


def verify(sents, chunks):
    """Гарантия: после удаления тегов текст запросов == исходные предложения."""
    want = re.sub(r"\s+", " ", " ".join(s.text for s in sents)).strip()
    got = strip_tags(" ".join(chunks))
    if want != got:
        raise AssertionError("Текст изменён при разметке — озвучка остановлена")


def plain_chunks(sents, limit=1200):
    return chunk_units([(s.para, s.text, "") for s in sents], limit)
