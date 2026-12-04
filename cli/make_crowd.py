"""Deterministic crowd pack in the flat look: presets/flat/crowd/crowd_XX.json.

  python3 cli/make_crowd.py [N=12] [SEED=7]

Same lanky build, porcelain skin and palette as the hero presets; varied hair, clothes and accessories.
"""
import json
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "presets", "flat", "crowd")

HAIR = [("feather", 0.8), ("zigzag", 0.8), ("side_part", 0.6), ("messy", 0.6), ("bob", 0.6),
        ("long", 0.6), ("ponytail", 0.6), ("bun", 0.6), ("curly", 0.6), ("buzz", 0.5), ("balding", 0.5)]
HAIR_COL = ["#E2B85A", "#E8C25A", "#3A2A22", "#5A3A26", "#8A4A2A", "#C4652E", "#1F1C24", "#9E9AA0", "#D8D4CE"]
TOPS = ["tshirt", "hoodie", "sweater", "polo", "shirt"]
TOP_COL = ["#E03A3A", "#2F6FD6", "#3FA34D", "#F2B632", "#F3F0EA", "#8E5BD0", "#F07A2E", "#2BB3B0", "#E65A9A"]
STRIPE_COL = ["#F3F0EA", "#1F2A44", "#E03A3A"]
OUTER_COL = ["#E03A3A", "#2E4C8F", "#9A5A2A", "#3E3A46", "#3FA34D"]
BOTTOM = [("jeans", "#2E4C8F"), ("pants", "#3E3A46"), ("pants", "#7A4522"), ("pants", "#5A6070"),
          ("jeans", "#24396E"), ("shorts", "#C9A46A")]
SHOES = [("sneaker", "#F4F1EC"), ("sneaker", "#E03A3A"), ("boot", "#4A2E1C"), ("sneaker", "#2F2C38")]


def make(i, rng):
    style_, strokes = rng.choice(HAIR)
    hcol = "#D8D4CE" if style_ == "balding" else rng.choice(HAIR_COL)
    top_t = rng.choice(TOPS)
    top = {"type": top_t, "color": rng.choice(TOP_COL)}
    if top_t == "tshirt" and rng.random() < 0.4:
        c2 = rng.choice([c for c in STRIPE_COL if c != top["color"]])
        top["pattern"] = {"type": "stripes", "color2": c2, "freq": rng.choice([6, 7, 8])}
    if top_t == "shirt" and rng.random() < 0.5:
        top.update(tie=True, tie_color=rng.choice(["#2F6FD6", "#E03A3A", "#1F2A44"]))
    outfit = {"top": top}
    if top_t in ("shirt", "tshirt", "polo") and rng.random() < 0.45:
        outfit["outer"] = {"type": rng.choice(["vest", "jacket"]), "color": rng.choice(OUTER_COL)}
    bt, bc = rng.choice(BOTTOM)
    outfit["bottom"] = {"type": bt, "color": bc}
    st, sc = rng.choice(SHOES)
    outfit["shoes"] = {"type": st, "color": sc}
    acc = []
    if rng.random() < 0.3:
        acc.append({"type": "glasses", "shape": rng.choice(["round", "square"]), "color": rng.choice(["#1F1C24", "#7A3E1E"]),
                    "width": 0.24, "height": 0.18})
    hair = {"style": style_, "color": hcol, "strokes": strokes}
    if style_ == "zigzag":
        hair.update(teeth=6, depth=14)
    return {"name": f"Crowd {i + 1}", "seed": 100 + i, "body": {"build": "lanky"}, "skin": "porcelain",
            "face": {"blush": rng.random() < 0.5}, "hair": hair, "outfit": outfit, "accessories": acc,
            "pose": "stand", "expression": "neutral"}


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 7
    rng = random.Random(seed)
    os.makedirs(OUT, exist_ok=True)
    for i in range(n):
        p = os.path.join(OUT, f"crowd_{i + 1:02d}.json")
        json.dump(make(i, rng), open(p, "w"), indent=1)
        print(p)


if __name__ == "__main__":
    main()
