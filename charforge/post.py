"""Image post-processing (numpy + PIL): the "film" layer of the style.

bloom on highlights, slight radial chromatic aberration, warm/cool grade, vignette, fine grain.
Runs outside Blender too (plain python with numpy + Pillow).
"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageFilter

DEFAULT = dict(bloom=0.22, bloom_threshold=0.80, bloom_radius=0.018, ca_px=1.1, vignette=0.28,
               grain=0.012, warmth=0.035, lift=0.015, seed=7)


# look v2: no lifted blacks (they read as "washed out"), bloom only on real highlights,
# gentle vibrance + S-curve for depth. Used when style.LOOK != "v1" and no explicit overrides.
V2 = dict(bloom=0.12, bloom_threshold=0.88, bloom_radius=0.014, ca_px=0.5, vignette=0.24,
          grain=0.008, warmth=0.03, lift=0.0, vibrance=0.14, contrast=0.10, seed=7)


# flat look: clean vector image, no film effects
FLAT = dict(bloom=0.0, bloom_threshold=0.9, bloom_radius=0.01, ca_px=0.0, vignette=0.0,
            grain=0.0, warmth=0.0, lift=0.0, vibrance=0.04, contrast=0.0, seed=7)


def _blur(a, radius_px):
    im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(radius_px))).astype(np.float32) / 255


def _radial_scale(ch, s):
    """Scale one channel around the image centre by factor s (bilinear)."""
    h, w = ch.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = (w - 1) / 2, (h - 1) / 2
    sx = cx + (xx - cx) / s
    sy = cy + (yy - cy) / s
    x0 = np.clip(np.floor(sx).astype(int), 0, w - 2)
    y0 = np.clip(np.floor(sy).astype(int), 0, h - 2)
    fx = np.clip(sx - x0, 0, 1)
    fy = np.clip(sy - y0, 0, 1)
    a = ch[y0, x0] * (1 - fx) + ch[y0, x0 + 1] * fx
    b = ch[y0 + 1, x0] * (1 - fx) + ch[y0 + 1, x0 + 1] * fx
    return a * (1 - fy) + b * fy


def process(src, dst=None, **kw):
    from . import style
    o = dict(FLAT if style.LOOK == "flat" else V2 if style.LOOK != "v1" else DEFAULT, **kw)
    im = Image.open(src)
    alpha = None
    if im.mode == "RGBA":
        alpha = np.asarray(im)[..., 3]
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255
    h, w, _ = a.shape
    rng = np.random.default_rng(o["seed"])

    # bloom: soft glow from bright areas only
    if o["bloom"] > 0:
        lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
        mask = np.clip((lum - o["bloom_threshold"]) / (1 - o["bloom_threshold"]), 0, 1)[..., None]
        glow = _blur(a * mask, max(1.0, o["bloom_radius"] * max(h, w)))
        a = 1 - (1 - a) * (1 - glow * o["bloom"])          # screen blend

    # chromatic aberration: red slightly out, blue slightly in (grows toward the corners)
    if o["ca_px"] > 0:
        s = 1 + o["ca_px"] / (0.5 * max(h, w))
        a[..., 0] = _radial_scale(a[..., 0], s)
        a[..., 2] = _radial_scale(a[..., 2], 1 / s)

    # grade: warm highlights, cool shadows, slight lifted blacks
    lum = (a @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
    warm = np.array([1.0, 0.45, -0.6], np.float32) * o["warmth"]
    a = a + warm * (lum - 0.5)
    a = o["lift"] + a * (1 - o["lift"])

    # vibrance: boost low-saturation pixels more than already-vivid ones (keeps the palette, removes pallor)
    if o.get("vibrance", 0) > 0:
        mx, mn = a.max(-1, keepdims=True), a.min(-1, keepdims=True)
        sat = (mx - mn) / np.maximum(mx, 1e-4)
        lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
        k = 1 + o["vibrance"] * (1 - sat)
        a = lum[..., None] + (a - lum[..., None]) * k
    # gentle S-curve around mid grey: more depth without crushing the ink lines
    if o.get("contrast", 0) > 0:
        c = np.clip(a, 0, 1)
        s_ = c * c * (3 - 2 * c)
        a = a + (s_ - c) * o["contrast"]

    # vignette
    if o["vignette"] > 0:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / np.sqrt(2)
        a = a * (1 - o["vignette"] * np.clip(r, 0, 1) ** 2.2)[..., None]

    # grain (luma only, so colours stay clean)
    if o["grain"] > 0:
        n = rng.normal(0, o["grain"], (h, w, 1)).astype(np.float32)
        a = a + n

    out = Image.fromarray(np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8))
    if alpha is not None:
        out.putalpha(Image.fromarray(alpha))
    out.save(dst or src)
    return dst or src
