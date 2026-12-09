import os, subprocess, tempfile
from . import annotate
from .engines import get_engine


def prepare(raw, mode="expressive", director="auto", limit=1200, directions=None):
    """-> (sentences, chunks). Проверяет, что текст не изменился."""
    sents = annotate.parse_script(raw)
    if mode == "plain":
        chunks = annotate.plain_chunks(sents, limit)
    else:
        dirs, used = None, "heuristic"
        if directions:  # готовая режиссура (JSON [{i, emotion, pause_before}])
            import json
            from .director_llm import parse_directions
            dirs, used = parse_directions(open(directions, encoding="utf-8").read(), len(sents)), "file"
            director = "none"
        if director in ("auto", "llm"):
            try:
                from .director_llm import llm_directions
                dirs, used = llm_directions(sents), "llm"
            except Exception as e:
                if director == "llm":
                    raise
        dirs = dirs or annotate.heuristic_directions(sents)
        chunks = annotate.chunk_units(annotate.render(sents, dirs), limit)
        prepare.director_used = used
    annotate.verify(sents, chunks)
    return sents, chunks


def concat(parts, out):
    lst = out + ".list"
    with open(lst, "w") as f:
        f.writelines(f"file '{os.path.abspath(p)}'\n" for p in parts)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", lst, "-c", "copy", out], check=True)
    os.unlink(lst)


def synthesize(raw, out, engine="fish", voice="Sawyer", mode="expressive", director="auto", model="auto", progress=print, directions=None):
    eng = get_engine(engine, **({"model": model} if engine == "fish" else {}))
    vid = eng.resolve_voice(voice)
    _, chunks = prepare(raw, mode if eng.supports_directions else "plain", director, directions=directions)
    with tempfile.TemporaryDirectory() as d:
        parts = []
        for i, c in enumerate(chunks):
            p = os.path.join(d, f"{i:03d}.mp3")
            used = eng.synthesize(c, p, vid)
            parts.append(p); progress(f"{i+1}/{len(chunks)} [{used}]")
        concat(parts, out)
    return out
