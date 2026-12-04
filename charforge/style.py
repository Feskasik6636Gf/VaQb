"""Single source of truth for the visual direction (see docs/02_style_spec.md)."""
from __future__ import annotations

import colorsys

HEAD_D = 0.42  # metres, base head diameter (H)

# Proportions in head units (H) : (default, min, max)
PROPORTIONS = {
    "height_heads": (3.85, 3.3, 5.2),
    "head_w": (1.00, 0.9, 1.1),
    "head_h": (1.04, 0.95, 1.12),
    "head_egg": (0.10, 0.0, 0.2),
    "neck_r": (0.085, 0.07, 0.10),
    "neck_vis": (0.09, 0.05, 0.24),
    "torso_w": (0.68, 0.56, 1.00),
    "torso_d": (0.44, 0.36, 0.56),
    "torso_h": (1.22, 1.0, 1.90),
    "waist_taper": (0.06, -0.06, 0.16),
    "arm_r": (0.095, 0.075, 0.16),
    "arm_len": (1.20, 1.0, 1.8),
    "hand_s": (0.25, 0.21, 0.29),
    "leg_r": (0.105, 0.085, 0.17),
    "leg_gap": (0.03, 0.0, 0.12),
    "shoe_l": (0.40, 0.34, 0.48),
}

BUILDS = {
    # multipliers applied on top of proportions
    "slim": {"torso_w": 0.92, "torso_d": 0.94, "arm_r": 0.9, "leg_r": 0.9},
    "average": {},
    "broad": {"torso_w": 1.14, "torso_d": 1.1, "arm_r": 1.12, "leg_r": 1.1},
    "round": {"torso_w": 1.12, "torso_d": 1.28, "waist_taper": -1.0, "arm_r": 1.08, "leg_r": 1.12},
    "child": {"height_heads": 0.88, "torso_h": 0.84, "arm_len": 0.84, "torso_w": 0.9},
    # flat-cartoon figure: lightbulb head, visible neck, boxy top, separated straight legs
    "toon": {"height_heads": 1.0, "head_egg": 0.4, "head_h": 1.08, "neck_vis": 1.6, "torso_w": 1.3, "torso_d": 1.05, "leg_r": 0.8, "torso_h": 0.86,
             "leg_gap": 4.0, "arm_r": 1.25, "arm_len": 0.88, "hand_s": 0.92},
    # tall cartoon figure (~5 heads): long box torso, long straight tube arms, long wide-trouser legs
    "lanky": {"height_heads": 1.30, "head_egg": 0.4, "neck_r": 0.88, "neck_vis": 2.2, "torso_w": 1.35,
              "torso_d": 1.05, "torso_h": 1.475, "waist_taper": 0.0, "arm_r": 1.47, "arm_len": 1.35,
              "hand_s": 1.12, "leg_r": 1.43, "leg_gap": 1.67, "shoe_l": 0.9},
}
# non-multiplier shape settings per build (torso cross-section squareness: lower = boxier)
BUILD_SHAPES = {"lanky": {"torso_eh": 0.34}}
STYLE_ONLY_BUILDS = ("toon", "lanky")     # not used by the random generator (keeps old seeds identical)

OUTLINE = "#1C1838"
OUTLINE_WIDTH = 0.017  # in H units, world space
SKIN_TONES = {
    "porcelain": "#EEEAE3",
    "paper": "#ECE6DC",
    "warm": "#EEDFCF",
    "peach": "#F0D6C2",
    "tan": "#D9B596",
    "bronze": "#B88B6A",
    "deep": "#8C6247",
}

PALETTE = {
    "blue": "#2F6FD6", "sky": "#6FB3EA", "navy": "#26386E", "red": "#D8392E",
    "coral": "#EE6A58", "green": "#2E7D3A", "mint": "#58C2A0", "yellow": "#E8B53A",
    "mustard": "#C9962C", "orange": "#E57A2E", "brown": "#7B4A2A", "tan": "#C69C6D",
    "purple": "#5B4B8A", "lilac": "#A98BD8", "pink": "#E886A6", "black": "#2B2B33",
    "charcoal": "#3D3E48", "grey": "#9C9FA8", "white": "#EDEDED", "cream": "#EFE4CC",
    "denim": "#2E4E86", "teal": "#2A8C93", "maroon": "#8A2638", "olive": "#6E7A35",
}

HAIR_COLORS = {
    "chestnut": "#8A4A1C", "blonde": "#E2BC62", "ginger": "#D9461F", "black": "#2A2326",
    "brown": "#5E3B28", "grey": "#B5B5BD", "platinum": "#EDE3C8", "auburn": "#9C2E1E",
    "blue_dye": "#3E66C8", "pink_dye": "#E07AA8",
}

# Cel shading
SHADE_THRESHOLD = 0.05
SHADE_SOFT = 0.035
SHADOW_TINT = (0.70, 0.72, 0.88)   # multiplied with base -> cool shadow
RIM_GAIN = 1.16
LIGHT_GRADIENT = 0.07

# Visual quality profile. "v1" = original look (default, unchanged). "v2" = improved materials, light,
# contact shading and render settings (no geometry / palette changes). Switch with set_look().
LOOK = "v1"
LOOKS = {
    "v2": dict(
        lit_sat=1.08, shadow_sat=1.22, shadow_val=0.97,     # richer colour, no grey-ish shadows
        term_skin=0.8, term_face=0.4, term_cloth=0.35, term_width=0.075,  # warm band at the light/shadow edge
        ao_shade=0.5, ao_dark=0.12, ao_distance_h=0.30,     # baked contact shading (hair on face, collars...)
        ao_hair=0.5, key_tint=(1.0, 0.975, 0.94),           # hair: half AO (no blotches); warm key light
        spec_hair=0.55, grain_cloth=0.035,                  # soft hair highlight, fabric micro-variation
        samples_mul=2.0, filter_width=1.25, adaptive=0.012, # cleaner edges / less noise
        key_size=1.8, world=0.18, floor_k=0.86,             # crisper ground contact, less wash-out
    ),
}


# "v2s" = v2 + render-time surface smoothing (Subdivision modifier, render only, level 1).
# Base mesh / rig / weights are untouched; QA and collision fixes keep working on the base mesh.
LOOKS["v2s"] = dict(LOOKS["v2"], subdiv=1)


# "flat" = clean vector-cartoon look (flat warm backdrop, two-tone same-hue cel, white gloss line along
# the lit edge, thick even ink, no film effects). Independent from v1/v2: existing characters unchanged.
LOOKS["flat"] = dict(
    flat=True, backdrop="#D9C4A5", light_dir=(-0.55, -0.72, 0.42),
    shade_thr=0.04, shade_thr_skin=0.04, gloss_white=1.0, gloss_dark=True, shade_soft=0.012, shadow_val=0.84, shadow_sat=1.06, shadow_tint_k=0.35,
    gloss=0.78, gloss_band=(0.17, 0.31), gloss_soft=0.03, gloss_dir=(-0.70, -0.25, 0.65),
    outline_k=1.8, ink_range=(0.93, 1.0), outline_col="#1E1B38",
    strands=0.25, blush="hatch", lens_k=1.8, subdiv=1,
    samples_mul=1.5, filter_width=1.2, adaptive=0.012,
)


def set_look(name):
    global LOOK
    if name not in ("v1",) + tuple(LOOKS):
        raise ValueError(f"unknown look {name}")
    LOOK = name


def look(key, default=None):
    return LOOKS.get(LOOK, {}).get(key, default)


EYE_COLOR = "#2A1530"
MOUTH_DARK = "#7A1F2B"
TONGUE = "#E8707C"
BLUSH = "#F08A9A"
SWEAT = "#8CC8F0"
TEAR = "#8CC8F0"
ANGER = "#E0302A"


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def srgb2lin(c):
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def color(c):
    """Accept hex or palette name -> linear RGB tuple."""
    if isinstance(c, (list, tuple)):
        return tuple(c[:3])
    if not c.startswith("#"):
        c = PALETTE.get(c) or HAIR_COLORS.get(c) or SKIN_TONES.get(c) or "#FF00FF"
    return srgb2lin(hex2rgb(c))


def shade_variant(c, dv=0.0, ds=0.0, dh=0.0):
    """Adjust a linear color in HSV (applied in sRGB space for perceptual sanity)."""
    srgb = tuple((x * 12.92 if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055) for x in c)
    h, s, v = colorsys.rgb_to_hsv(*srgb)
    h = (h + dh) % 1.0
    s = min(1, max(0, s * (1 + ds)))
    v = min(1, max(0, v * (1 + dv)))
    return srgb2lin(colorsys.hsv_to_rgb(h, s, v))


# ---------------------------------------------------------------------------
# Expressions: every face is described by these parameters (face.py draws them)
# ---------------------------------------------------------------------------
EXPRESSIONS = {
    "neutral":     dict(eyes="open", brow_angle=0, brow_y=0.0, mouth="line", mouth_w=0.10),
    "happy":       dict(eyes="open", brow_angle=-6, brow_y=0.02, mouth="smile", mouth_w=0.14),
    "joy":         dict(eyes="happy", brow_angle=-8, brow_y=0.04, mouth="open_smile", mouth_w=0.20),
    "laughing":    dict(eyes="happy", brow_angle=-12, brow_y=0.05, mouth="open_smile", mouth_w=0.24, fx=["tear_drop"]),
    "sad":         dict(eyes="open", brow_angle=22, brow_y=0.0, mouth="frown", mouth_w=0.10, lid=0.25),
    "crying":      dict(eyes="closed_sad", brow_angle=26, brow_y=0.02, mouth="open_wail", mouth_w=0.16, fx=["tears"]),
    "angry":       dict(eyes="open", brow_angle=-28, brow_y=-0.03, mouth="frown", mouth_w=0.12, fx=["anger"], lid=0.15),
    "furious":     dict(eyes="open", brow_angle=-34, brow_y=-0.04, mouth="shout", mouth_w=0.18, fx=["anger"], lid=0.2),
    "surprised":   dict(eyes="wide", brow_angle=8, brow_y=0.08, mouth="open_o", mouth_w=0.07),
    "shocked":     dict(eyes="tiny", brow_angle=14, brow_y=0.1, mouth="open_o", mouth_w=0.09, fx=["sweat"]),
    "nervous":     dict(eyes="open", brow_angle=18, brow_y=0.03, mouth="wavy", mouth_w=0.12, fx=["sweat"]),
    "smug":        dict(eyes="half", brow_angle=-10, brow_y=0.0, mouth="smirk", mouth_w=0.12, brow_asym=0.06),
    "determined":  dict(eyes="open", brow_angle=-20, brow_y=-0.01, mouth="line", mouth_w=0.09, lid=0.12),
    "embarrassed": dict(eyes="closed_calm", brow_angle=14, brow_y=0.02, mouth="small_smile", mouth_w=0.08, fx=["blush"]),
    "sleepy":      dict(eyes="half", brow_angle=6, brow_y=-0.01, mouth="line", mouth_w=0.07, lid=0.55),
    "singing":     dict(eyes="closed_calm", brow_angle=-4, brow_y=0.04, mouth="open_smile", mouth_w=0.17),
    "thinking":    dict(eyes="open", brow_angle=10, brow_y=0.02, mouth="line", mouth_w=0.07, gaze=(0.35, 0.35), brow_asym=0.05),
}
