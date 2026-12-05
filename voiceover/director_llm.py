"""LLM-режиссёр (опционально, нужен ANTHROPIC_API_KEY).

LLM видит пронумерованные предложения и возвращает ТОЛЬКО JSON с указаниями:
[{"i":0,"emotion":"tense, shaken","pause_before":false}, ...]. Текст он вернуть
не может — искажение сценария исключено. Любая ошибка -> эвристика."""
import json, os, re, urllib.request
from .annotate import Direction

MODEL = os.environ.get("DIRECTOR_MODEL", "claude-sonnet-5-5")
PROMPT = """You are a voice director for an animated 'What if...' YouTube story narrated by one voice.
For EVERY numbered sentence decide how the narrator should perform it. Consider meaning, questions,
surprise, tension, humor, quiet moments, a character's speech (unquoted dialogue is common) and rhythm.
Return ONLY a JSON array, one object per sentence, in order:
{"i": <index>, "emotion": "<1-4 English words, e.g. tense, shaken | mocking, laughing | hushed, awestruck | '' for plain narration>", "pause_before": <true/false>}
Rules: do NOT quote or rewrite the text. Change emotion only when the delivery should change
(empty string = keep the previous delivery). Use pause_before for scene changes and punchlines. Vary pace and energy; avoid monotony.

Sentences:
"""


def llm_directions(sents, key=None, timeout=120):
    key = key or os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("no ANTHROPIC_API_KEY")
    numbered = "\n".join(f"{i}. {s.text}" for i, s in enumerate(sents))
    body = json.dumps({"model": MODEL, "max_tokens": 16000,
                       "messages": [{"role": "user", "content": PROMPT + numbered}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", body, {
        "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    out = json.load(urllib.request.urlopen(req, timeout=timeout))
    return parse_directions("".join(b.get("text", "") for b in out["content"]), len(sents))


def parse_directions(text, n):
    m = re.search(r"\[.*\]", text, re.S)
    arr = json.loads(m.group(0))
    by = {int(o["i"]): o for o in arr}
    if set(by) != set(range(n)):
        raise ValueError("director returned wrong number of items")
    clean = lambda e: re.sub(r"[\[\]<>]", "", str(e or "")).strip()[:60]
    return [Direction(clean(by[i].get("emotion")), bool(by[i].get("pause_before"))) for i in range(n)]
