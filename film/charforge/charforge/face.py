"""Draws the face decal (eyes, brows, mouth, FX) as an RGBA texture with PIL.

Texture space: x, z in head-radius units, [-1, 1] each, u = (x+1)/2, v = (z+1)/2.
Front orthographic projection onto the head => natural foreshortening on turn.
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import style

SS = 2           # supersampling factor
SIZE = 1024      # final texture size (covers the full head width)


def _rgb(c, a=255):
    if isinstance(c, str):
        r, g, b = style.hex2rgb(c if c.startswith("#") else (style.PALETTE.get(c) or style.HAIR_COLORS.get(c, "#ff00ff")))
    else:
        r, g, b = c
    return (int(r * 255), int(g * 255), int(b * 255), a)


class Canvas:
    def __init__(self, size=SIZE * SS):
        self.S = size
        self.img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def P(self, x, z):
        return ((x + 1) / 2 * self.S, (1 - (z + 1) / 2) * self.S)

    def w(self, r):
        return max(1, int(round(r / 2 * self.S)))

    def stroke(self, pts, width, col, taper=True):
        """Polyline with round joins; taper -> thinner ends (brush feel)."""
        n = len(pts)
        for i in range(n - 1):
            t = i / max(n - 2, 1)
            k = 1.0 if not taper else 0.55 + 0.45 * math.sin(math.pi * min(1, max(0, t)))
            ww = self.w(width * k)
            a, b = self.P(*pts[i]), self.P(*pts[i + 1])
            self.d.line([a, b], fill=col, width=ww)
            r = ww / 2
            self.d.ellipse([b[0] - r, b[1] - r, b[0] + r, b[1] + r], fill=col)
        a = self.P(*pts[0]); r = self.w(width * (0.55 if taper else 1)) / 2
        self.d.ellipse([a[0] - r, a[1] - r, a[0] + r, a[1] + r], fill=col)

    def ellipse(self, cx, cz, rx, rz, fill=None, outline=None, width=0.0):
        a = self.P(cx - rx, cz + rz)
        b = self.P(cx + rx, cz - rz)
        self.d.ellipse([a, b], fill=fill, outline=outline, width=self.w(width) if width else 0)

    def polygon(self, pts, fill=None):
        self.d.polygon([self.P(*p) for p in pts], fill=fill)

    def result(self):
        return self.img.resize((self.S // SS, self.S // SS), Image.LANCZOS)


def arc_pts(cx, cz, rx, rz, a0, a1, n=24):
    return [(cx + rx * math.cos(math.radians(a)), cz + rz * math.sin(math.radians(a)))
            for a in np.linspace(a0, a1, n)]


def draw_face(identity: dict, expr: dict) -> Image.Image:
    """identity: eye_size, eye_spacing, eye_height, eye_color, lashes, freckles, nose,
    brow_thick, mouth_height, age_lines, facial_hair(+hair_color), line_k (ink width), mouth_scale
    expr: one of style.EXPRESSIONS entries (+ overrides)."""
    cv = Canvas()
    ink = _rgb(style.OUTLINE)
    lw = 0.030 * identity.get("line_k", 1.0)       # base ink width (radius units)
    es = identity.get("eye_size", 1.0)
    ex = 0.27 * identity.get("eye_spacing", 1.0)
    ez = -0.27 + identity.get("eye_height", 0.0)
    erx, erz = 0.060 * es, 0.094 * es
    eye_col = _rgb(identity.get("eye_color", style.EYE_COLOR))
    gx, gz = expr.get("gaze", (0.0, 0.0))
    eyes = expr.get("eyes", "open")
    lid = expr.get("lid", 0.0)
    bangle = expr.get("brow_angle", 0.0)
    lashes = identity.get("lashes", False)

    for side in (-1, 1):                           # -1: viewer-left (character right)
        cx = side * ex
        ox, oz = gx * erx * 0.45, gz * erz * 0.35
        if eyes in ("open", "half"):
            lay = Canvas()
            lay.ellipse(cx + ox, ez + oz, erx, erz, fill=eye_col)
            # lower iris glow (depth) + highlight
            light = tuple(min(255, int(c * 1.0 + 70)) for c in eye_col[:3]) + (255,)
            lay.ellipse(cx + ox, ez + oz - erz * 0.42, erx * 0.62, erz * 0.34, fill=light)
            lay.ellipse(cx + ox, ez + oz - erz * 0.30, erx * 0.80, erz * 0.40, fill=None)
            lay.ellipse(cx + ox - erx * 0.32, ez + oz + erz * 0.40, erx * 0.30, erx * 0.30, fill=(255, 255, 255, 255))
            lay.ellipse(cx + ox + erx * 0.30, ez + oz - erz * 0.10, erx * 0.12, erx * 0.12, fill=(255, 255, 255, 230))
            lid_amt = 0.5 if eyes == "half" else lid
            if lid_amt > 0:
                # tilt: angry/determined -> inner corner low, sad -> outer corner low
                tilt = -math.copysign(1, bangle) * min(abs(bangle), 30) / 30 * 0.6 if bangle else 0.0
                top = ez + oz + erz * (1 - 2 * lid_amt)
                m = Image.new("L", lay.img.size, 255)
                md = ImageDraw.Draw(m)
                x0, x1 = cx - erx * 1.6, cx + erx * 1.6
                dz = erz * tilt * side
                z_in, z_out = top - dz, top + dz         # inner = toward center
                zl = z_in if side > 0 else z_out
                zr = z_out if side > 0 else z_in
                md.polygon([lay.P(x0, zl), lay.P(x1, zr), lay.P(x1, 1.0), lay.P(x0, 1.0)], fill=0)
                alpha = lay.img.getchannel("A")
                alpha = Image.fromarray(np.minimum(np.array(alpha), np.array(m)))
                lay.img.putalpha(alpha)
                lay.stroke([(cx - erx * 1.25, zl + (zr - zl) * -0.06), (cx + erx * 1.25, zr + (zr - zl) * 0.06)],
                           lw * 0.9, ink, taper=True)
            cv.img.alpha_composite(lay.img)
            if lashes:
                top = ez + erz * 0.95
                cv.stroke(arc_pts(cx, ez, erx * 1.12, erz * 1.05, 40 if side > 0 else 140, 140 if side > 0 else 40, 10),
                          lw * 0.8, ink, taper=True)
                ox2 = side * erx * 1.05
                for k, (dx, dz) in enumerate([(0.55, 0.30), (0.75, 0.10)]):
                    cv.stroke([(cx + ox2 * 0.85, top - erz * (0.15 + 0.25 * k)),
                               (cx + ox2 * 0.85 + side * erx * dx, top - erz * (0.15 + 0.25 * k) + erz * dz)],
                              lw * 0.6, ink)
        elif eyes == "happy":
            cv.stroke(arc_pts(cx, ez - erz * 0.35, erx * 1.15, erz * 0.75, 10, 170), lw, ink)
        elif eyes == "closed_calm":
            cv.stroke(arc_pts(cx, ez + erz * 0.25, erx * 1.15, erz * 0.6, 190, 350), lw, ink)
        elif eyes == "closed_sad":
            a0, a1 = (200, 340)
            pts = arc_pts(cx, ez + erz * 0.1, erx * 1.2, erz * 0.45, a0, a1)
            pts = [(x, z + (x - cx) * side * 0.35) for x, z in pts]
            cv.stroke(pts, lw * 1.05, ink)
        elif eyes in ("wide", "tiny"):
            rr = erx * (1.35 if eyes == "wide" else 1.2)
            cv.ellipse(cx, ez, rr, erz * 1.05, fill=(255, 255, 255, 255), outline=ink, width=lw * 0.8)
            pr = erx * (0.55 if eyes == "wide" else 0.28)
            cv.ellipse(cx + gx * rr * 0.4, ez + gz * erz * 0.4, pr, pr * 1.25, fill=eye_col)
            cv.ellipse(cx + gx * rr * 0.4 - pr * 0.3, ez + gz * erz * 0.4 + pr * 0.4, pr * 0.3, pr * 0.3,
                       fill=(255, 255, 255, 255))

        # brows
        by = ez + erz + 0.085 + expr.get("brow_y", 0.0) + expr.get("brow_asym", 0.0) * (side > 0)
        bl = 0.115 * identity.get("brow_len", 1.0)
        ang = math.radians(bangle)
        inner = (cx - side * bl * 0.95, by + math.sin(ang) * bl * 0.9)
        outer = (cx + side * bl * 0.8, by - math.sin(ang) * bl * 0.25)
        mid = ((inner[0] + outer[0]) / 2, (inner[1] + outer[1]) / 2 + 0.012)
        cv.stroke(np.array([inner, mid, outer]).tolist() if False else _bez(inner, mid, outer),
                  lw * identity.get("brow_thick", 1.0) * 1.3, _rgb(identity.get("brow_color", style.OUTLINE)))

    # nose
    nose = identity.get("nose", "none")
    if nose == "dot":
        cv.ellipse(0.0, -0.46, 0.012, 0.01, fill=ink)
    elif nose == "hook":
        cv.stroke([(0.02, -0.37), (0.045, -0.46), (0.0, -0.48)], lw * 0.7, ink)
    elif nose == "button":
        cv.stroke(arc_pts(0.0, -0.44, 0.035, 0.025, 200, 340, 10), lw * 0.7, ink)

    # mouth
    mz = -0.62 + identity.get("mouth_height", 0.0)
    mw = expr.get("mouth_w", 0.1) * 1.25 * identity.get("mouth_scale", 1.0)
    mouth = expr.get("mouth", "line")
    dark, tongue = _rgb(style.MOUTH_DARK), _rgb(style.TONGUE)
    if mouth == "line":
        cv.stroke([(-mw / 2, mz + 0.004), (0, mz - 0.004), (mw / 2, mz + 0.004)], lw * 0.9, ink)
    elif mouth in ("smile", "small_smile"):
        cv.stroke(arc_pts(0, mz + mw * 0.35, mw / 2, mw * 0.38, 200, 340), lw * 0.9, ink)
    elif mouth == "frown":
        cv.stroke(arc_pts(0, mz - mw * 0.3, mw / 2, mw * 0.3, 20, 160), lw * 0.9, ink)
    elif mouth == "smirk":
        cv.stroke([(-mw / 2, mz + 0.0), (0, mz - 0.01), (mw / 2, mz + 0.03), (mw / 2 + 0.02, mz + 0.045)], lw * 0.9, ink)
    elif mouth == "wavy":
        pts = [(x, mz + 0.012 * math.sin(x / mw * 4 * math.pi)) for x in np.linspace(-mw / 2, mw / 2, 20)]
        cv.stroke(pts, lw * 0.85, ink)
    elif mouth in ("open_smile", "shout", "open_wail", "open_o"):
        if mouth == "open_smile":
            outline = [(-mw / 2, mz + 0.03)] + arc_pts(0, mz + 0.03, mw / 2, mw * 0.62, 180, 360, 28)[1:-1] + [(mw / 2, mz + 0.03)]
            teeth = mw > 0.18
        elif mouth == "shout":
            outline = [(-mw / 2, mz + 0.04), (mw / 2, mz + 0.01)] + arc_pts(0, mz + 0.02, mw / 2, mw * 0.55, 0, -180, 24)[1:]
            teeth = True
        elif mouth == "open_wail":
            outline = [(-mw / 2, mz - 0.03), (-mw * 0.3, mz + 0.03), (mw * 0.3, mz + 0.03), (mw / 2, mz - 0.03)] + \
                      arc_pts(0, mz - 0.03, mw / 2, mw * 0.35, 0, -180, 16)[1:-1]
            teeth = False
        else:
            outline = arc_pts(0, mz - 0.01, mw / 2, mw * 0.65, 0, 360, 28)
            teeth = False
        lay = Canvas()
        lay.polygon(outline, fill=dark)
        ys = [p[1] for p in outline]
        lay.ellipse(0, min(ys) + (max(ys) - min(ys)) * 0.18, mw * 0.36, (max(ys) - min(ys)) * 0.32, fill=tongue)
        if teeth:
            lay.polygon([(-mw / 2, max(ys) + 0.01), (mw / 2, max(ys) + 0.01), (mw / 2, max(ys) - 0.028),
                         (-mw / 2, max(ys) - 0.028)], fill=(255, 255, 255, 255))
        m = Image.new("L", lay.img.size, 0)
        ImageDraw.Draw(m).polygon([lay.P(*p) for p in outline], fill=255)
        alpha = np.minimum(np.array(lay.img.getchannel("A")), np.array(m))
        lay.img.putalpha(Image.fromarray(alpha))
        cv.img.alpha_composite(lay.img)
        cv.stroke(outline + [outline[0]], lw * 0.85, ink, taper=False)

    # identity extras
    if identity.get("freckles"):
        rng = np.random.default_rng(7)
        for side in (-1, 1):
            for _ in range(6):
                fx = side * (0.30 + rng.uniform(-0.07, 0.07))
                fz = -0.45 + rng.uniform(-0.04, 0.04)
                cv.ellipse(fx, fz, 0.008, 0.008, fill=_rgb("#C8865A", 200))
    if identity.get("age_lines"):
        for side in (-1, 1):
            cx = side * ex
            for k in range(2):
                cv.stroke([(cx + side * erx * 1.6, ez + 0.02 - k * 0.03), (cx + side * erx * 2.3, ez + 0.035 - k * 0.05)],
                          lw * 0.5, ink)
        cv.stroke(arc_pts(0, mz + 0.16, 0.16, 0.05, 210, 250, 6), lw * 0.45, ink)
        cv.stroke(arc_pts(0, mz + 0.16, 0.16, 0.05, 290, 330, 6), lw * 0.45, ink)
    fh = identity.get("facial_hair")
    if fh:
        hc = _rgb(identity.get("hair_color", "#5E3B28"))
        if fh in ("mustache", "full"):
            pts = [(-0.11, mz + 0.035), (-0.05, mz + 0.08), (0, mz + 0.065), (0.05, mz + 0.08), (0.11, mz + 0.035),
                   (0.05, mz + 0.045), (0, mz + 0.04), (-0.05, mz + 0.045)]
            cv.polygon(pts, fill=hc)
            cv.stroke(pts + [pts[0]], lw * 0.6, ink, taper=False)
        if fh in ("stubble", "full"):
            rng = np.random.default_rng(3)
            for _ in range(70):
                a = rng.uniform(200, 340)
                r = rng.uniform(0.55, 0.8)
                x, z = r * math.cos(math.radians(a)) * 0.62, mz - 0.02 + r * math.sin(math.radians(a)) * 0.32
                cv.ellipse(x, z, 0.006, 0.006, fill=_rgb(identity.get("hair_color", "#5E3B28"), 150))

    # expression FX
    fx = expr.get("fx", [])
    if "blush" in fx or identity.get("blush"):
        hatch_only = style.look("blush") == "hatch"
        bl = Canvas()
        for side in (-1, 1) if not hatch_only else ():
            bl.ellipse(side * 0.38, -0.44, 0.09, 0.05, fill=_rgb(style.BLUSH, 120))
        bl.img = bl.img.filter(ImageFilter.GaussianBlur(6 * SS))
        cv.img.alpha_composite(bl.img)
        for side in (-1, 1):
            for k in range(3):
                x = side * 0.38 + (k - 1) * 0.035
                if hatch_only:
                    cv.stroke([(x - 0.014, -0.47), (x + 0.014, -0.41)], lw * 0.55, _rgb("#E9877F"))
                else:
                    cv.stroke([(x - 0.012, -0.465), (x + 0.012, -0.415)], lw * 0.45, _rgb("#D85A70"))
    if "sweat" in fx:
        _drop(cv, 0.50, 0.08, 0.06, _rgb(style.SWEAT), ink, lw)
    if "tear_drop" in fx:
        _drop(cv, ex + erx * 1.4, ez - 0.02, 0.035, _rgb(style.TEAR), ink, lw)
    if "tears" in fx:
        for side in (-1, 1):
            x = side * ex
            band = [(x - 0.022, ez - 0.02), (x + 0.022, ez - 0.02), (x + 0.03, ez - 0.40), (x - 0.03, ez - 0.40)]
            cv.polygon(band, fill=_rgb(style.TEAR, 220))
            cv.stroke([band[0], band[3]], lw * 0.5, ink, taper=False)
            cv.stroke([band[1], band[2]], lw * 0.5, ink, taper=False)
    if "anger" in fx:
        ac, az, s = 0.42, 0.22, 0.05
        col = _rgb(style.ANGER)
        for dx, dz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            ca = math.degrees(math.atan2(-dz, -dx))
            cv.stroke(arc_pts(ac + dx * s, az + dz * s, s * 0.8, s * 0.8, ca - 55, ca + 55, 10), lw * 0.85, col)
    return cv.result()


def _bez(a, m, b, n=16):
    a, m, b = map(np.array, (a, m, b))
    return [tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * m + t ** 2 * b) for t in np.linspace(0, 1, n)]


def _drop(cv, x, z, s, col, ink, lw):
    pts = [(x, z + s)] + arc_pts(x, z - s * 0.25, s * 0.55, s * 0.55, 20, -200, 18)
    cv.polygon(pts, fill=col)
    cv.stroke(pts + [pts[0]], lw * 0.6, ink, taper=False)
    cv.ellipse(x - s * 0.18, z - s * 0.25, s * 0.12, s * 0.16, fill=(255, 255, 255, 220))


def resolve_expression(expr):
    if isinstance(expr, str):
        return dict(style.EXPRESSIONS.get(expr, style.EXPRESSIONS["neutral"]))
    base = dict(style.EXPRESSIONS.get(expr.get("preset", "neutral"), style.EXPRESSIONS["neutral"]))
    base.update({k: v for k, v in expr.items() if k != "preset"})
    return base
