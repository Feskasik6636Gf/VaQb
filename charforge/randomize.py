"""Seeded random character specs — always inside the style's ranges and combination rules."""
from __future__ import annotations

import random

from . import style

TOPS = ["hoodie", "tshirt", "longsleeve", "sweater", "shirt", "polo", "tank"]
OUTERS = ["jacket", "vest"]
BOTTOMS = ["pants", "jeans", "wide_pants", "joggers", "shorts", "skirt"]
SHOES = ["sneaker", "boot"]
HAIR = ["messy", "side_part", "swept", "quiff", "spiky", "curtains", "long", "long_wavy", "bob", "ponytail",
        "bun", "pigtails", "buzz", "balding", "curly", "bald"]
BUILDS = [b for b in style.BUILDS if b not in style.STYLE_ONLY_BUILDS]
POSES = ["idle", "wave", "point", "cheer", "think", "shrug", "hands_hips", "walk", "sad", "phone", "sing"]
CLOTH = ["blue", "sky", "navy", "red", "coral", "green", "mint", "yellow", "mustard", "orange", "purple", "lilac",
         "pink", "black", "charcoal", "grey", "white", "cream", "teal", "maroon", "olive"]
TROUSER = ["navy", "charcoal", "black", "denim", "brown", "tan", "olive", "grey", "teal"]

# palette harmony: tops that read well together with a given bottom (avoid same-colour blocks)
def _pick_other(rng, pool, avoid):
    c = [x for x in pool if x not in avoid]
    return rng.choice(c)


def random_spec(seed: int, name: str | None = None, pose: str | None = None) -> dict:
    rng = random.Random(seed)
    build = rng.choice(BUILDS)
    heads = {"child": rng.uniform(3.3, 3.5)}.get(build, rng.uniform(3.7, 4.3))
    skin = rng.choice(list(style.SKIN_TONES))
    hair_style = rng.choice(HAIR if build != "child" else [h for h in HAIR if h not in ("balding",)])
    hair_col = rng.choice(list(style.HAIR_COLORS))
    if hair_style == "balding":
        hair_col = rng.choice(["grey", "brown", "black", "platinum"])
    top_t = rng.choice(TOPS)
    top_c = rng.choice(CLOTH)
    outer = None
    if top_t in ("tshirt", "shirt", "longsleeve", "polo") and rng.random() < 0.35:
        ot = rng.choice(OUTERS)
        outer = {"type": ot, "color": _pick_other(rng, CLOTH, {top_c})}
        if ot == "jacket" and rng.random() < 0.5:
            outer["color2"] = rng.choice(["cream", "white", "grey"])
    bottom_t = rng.choice(BOTTOMS)
    bottom_c = _pick_other(rng, TROUSER + (["navy", "maroon", "green"] if bottom_t == "skirt" else []), {top_c})
    top = {"type": top_t, "color": top_c}
    if top_t in ("tshirt", "sweater", "longsleeve") and rng.random() < 0.3:
        top["pattern"] = {"type": "stripes", "color2": _pick_other(rng, CLOTH, {top_c}), "freq": rng.choice([6, 8, 10])}
    if top_t == "shirt" and rng.random() < 0.4:
        top["tie"] = True
        top["tie_color"] = _pick_other(rng, CLOTH, {top_c})
    if top_t == "hoodie":
        top["accent"] = rng.choice(["white", "cream", "red", "black"])
    face = {"eye_color": rng.choice(["#3A2A22", "#2B3A5A", "#2F4A2A", "#4A2A5A", "#222222"])}
    if rng.random() < 0.25:
        face["freckles"] = True
    if rng.random() < 0.3:
        face["lashes"] = True
    if build != "child" and rng.random() < 0.15:
        face["facial_hair"] = rng.choice(["mustache", "stubble", "full"])
    if heads > 4.15 and rng.random() < 0.4:
        face["age_lines"] = True
    face["nose"] = rng.choice(["none", "dot", "button", "hook", "dot"])
    face["eye_size"] = round(rng.uniform(0.92, 1.12), 2)

    acc = []
    if rng.random() < 0.25 and hair_style not in ("bun", "ponytail", "pigtails"):
        acc.append({"type": rng.choice(["beanie", "cap"]), "color": rng.choice(CLOTH)})
    if rng.random() < 0.25:
        acc.append({"type": "glasses", "color": rng.choice(["black", "brown", "navy", "maroon"])})
    if rng.random() < 0.15:
        acc.append({"type": "headphones", "color": rng.choice(CLOTH), "around_neck": rng.random() < 0.5})
    if rng.random() < 0.2:
        acc.append({"type": "watch", "color": rng.choice(["black", "brown", "white"])})
    if rng.random() < 0.15 and not any(a["type"] == "headphones" and a.get("around_neck") for a in acc):
        acc.append({"type": "backpack", "color": rng.choice(CLOTH), "color2": rng.choice(CLOTH)})
    if hair_style in ("long", "long_wavy", "bob") and rng.random() < 0.3:
        acc.append({"type": "hair_clip", "color": rng.choice(["mint", "pink", "yellow", "red"])})
    # headphones on the head clash with hats
    if any(a["type"] in ("beanie", "cap") for a in acc):
        acc = [a for a in acc if not (a["type"] == "headphones" and not a.get("around_neck"))]

    return {
        "name": name or f"Random_{seed}",
        "seed": seed,
        "body": {"build": build, "height_heads": round(heads, 2)},
        "skin": skin,
        "face": face,
        "hair": {"style": hair_style, "color": hair_col, "seed": seed},
        "outfit": {"top": top, "outer": outer, "bottom": {"type": bottom_t, "color": bottom_c},
                   "shoes": {"type": rng.choice(SHOES), "color": rng.choice(["white", "black", "brown", "red", "navy"])}},
        "accessories": acc,
        "pose": pose or rng.choice(POSES),
    }
