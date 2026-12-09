#!/usr/bin/env python3
"""Озвучка сценария: python3 scripts/voiceover.py SCRIPT.txt OUT.mp3 [опции]
Ключ Fish: переменная FISH_API_KEY. LLM-режиссёр (опц.): ANTHROPIC_API_KEY."""
import argparse, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from voiceover import pipeline, engines

ap = argparse.ArgumentParser()
ap.add_argument("script"); ap.add_argument("out", nargs="?", default="out.mp3")
ap.add_argument("--engine", default="fish", choices=sorted(engines.ENGINES))
ap.add_argument("--voice", default="Sawyer", help="имя или ID голоса")
ap.add_argument("--mode", choices=["plain", "expressive"], default="expressive")
ap.add_argument("--director", choices=["auto", "llm", "heuristic"], default="auto")
ap.add_argument("--model", default="auto", help="auto | drama-3 | s3-pro | s3-pro-free | ...")
ap.add_argument("--directions", help="JSON с готовой режиссурой по предложениям")
ap.add_argument("--dry-run", action="store_true", help="показать тексты запросов, без озвучки")
a = ap.parse_args()
raw = open(a.script, encoding="utf-8").read()
if a.dry_run:
    _, chunks = pipeline.prepare(raw, a.mode, a.director, directions=a.directions)
    print("\n\n=====\n\n".join(chunks)); sys.exit()
pipeline.synthesize(raw, a.out, a.engine, a.voice, a.mode, a.director, a.model, directions=a.directions)
print("OK", a.out)
