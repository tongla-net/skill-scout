#!/usr/bin/env python3
"""Generate skill-scout brand assets with Pillow.

Outputs (into assets/):
  icon-512.png      square app icon (badge)
  banner-1280x640.png  GitHub social preview / README banner

The vector master lives in assets/icon.svg; this script renders matching
raster versions. Pure Pillow, no other dependencies. Pillow >= 10 recommended.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

NAVY_TOP = (31, 64, 120)
NAVY_BOT = (9, 26, 53)
GOLD = (245, 184, 76)
GOLD_DEEP = (214, 158, 56)
CREAM = (247, 241, 227)
STEEL = (127, 168, 217)
CORAL = (255, 107, 87)
WHITE = (240, 245, 252)

FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_CN = r"C:\Windows\Fonts\msyh.ttc"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def rounded_gradient(size, radius, top, bottom, horizontal=False):
    w, h = size
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    grad = Image.new("RGBA", (w, h))
    gd = ImageDraw.Draw(grad)
    n = h if not horizontal else w
    for i in range(n):
        t = i / max(1, n - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3)) + (255,)
        if horizontal:
            gd.line([(i, 0), (i, h)], fill=c)
        else:
            gd.line([(0, i), (w, i)], fill=c)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    img.paste(grad, (0, 0), mask)
    return img


def add_gloss(img, radius):
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rounded_rectangle([0, 0, w - 1, int(h * 0.52)], radius=radius, fill=(255, 255, 255, 26))
    overlay = overlay.filter(ImageFilter.GaussianBlur(w * 0.03))
    out = Image.alpha_composite(img, overlay)
    return out


def polar(cx, cy, ang, r):
    return (cx + r * math.cos(ang), cy + r * math.sin(ang))


def draw_badge(size):
    s = size
    img = rounded_gradient((s, s), radius=int(s * 0.22), top=NAVY_TOP, bottom=NAVY_BOT)
    d = ImageDraw.Draw(img)
    cx = cy = s / 2
    ring_r = s * 0.355
    d.ellipse([cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r],
              outline=GOLD, width=max(3, int(s * 0.028)))
    # tick marks at N/E/S/W on the ring
    tick = s * 0.018
    for ang in (-math.pi / 2, 0, math.pi / 2, math.pi):
        x1, y1 = polar(cx, cy, ang, ring_r - tick)
        x2, y2 = polar(cx, cy, ang, ring_r + tick)
        d.line([x1, y1, x2, y2], fill=GOLD, width=max(2, int(s * 0.014)))

    # minor diagonal star (steel, dim)
    minor_r, minor_in = s * 0.285, s * 0.10
    pts = []
    for i in range(8):
        ang = math.pi / 4 + i * math.pi / 4
        r = minor_r if i % 2 == 0 else minor_in
        pts.append(polar(cx, cy, ang, r))
    d.polygon(pts, fill=STEEL + (95,))

    # main 4-point compass rose, faceted light/dark per half-point
    R, rin = s * 0.30, s * 0.115
    cardinals = [-math.pi / 2, 0.0, math.pi / 2, math.pi]
    for ang in cardinals:
        left = ang - math.pi / 4
        right = ang + math.pi / 4
        tip = polar(cx, cy, ang, R)
        d.polygon([tip, (cx, cy), polar(cx, cy, left, rin)], fill=GOLD_DEEP)
        d.polygon([tip, (cx, cy), polar(cx, cy, right, rin)], fill=CREAM)

    # scout needle pointing NE (coral), slim kite
    ang = -math.pi / 4
    tip = polar(cx, cy, ang, R * 1.18)
    tail = polar(cx, cy, ang + math.pi, R * 0.42)
    perp = ang + math.pi / 2
    hw = s * 0.035
    d.polygon([tip,
               polar(cx, cy, perp, hw),
               tail,
               polar(cx, cy, perp + math.pi, hw)], fill=CORAL)

    # center cap
    cap_r = s * 0.052
    d.ellipse([cx - cap_r, cy - cap_r, cx + cap_r, cy + cap_r],
              fill=tuple(NAVY_BOT) + (255,), outline=GOLD, width=max(2, int(s * 0.010)))

    img = add_gloss(img, radius=int(s * 0.22))
    return img


def fit_font(draw, text, path, start_size, min_size, max_width):
    """Largest font size <= start_size whose rendered width fits max_width."""
    size = start_size
    while size >= min_size:
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_width:
            return f
        size -= 2
    return font(path, min_size)


def draw_banner():
    w, h = 1280, 640
    img = rounded_gradient((w, h), radius=0, top=NAVY_TOP, bottom=NAVY_BOT, horizontal=True)
    badge = draw_badge(300)
    img.alpha_composite(badge, (96, (h - 300) // 2))

    d = ImageDraw.Draw(img)
    x = 460
    max_w = w - x - 48  # keep a right margin
    f_word = fit_font(d, "skill-scout", FONT_BOLD, 116, 72, max_w)
    word = "skill-scout"
    f_tag = fit_font(d, "开工技能自检 · Pre-flight skill check", FONT_CN, 42, 30, max_w)
    tag = "开工技能自检 · Pre-flight skill check"
    feat = "announce installed skills · scout the ecosystem · install with consent"
    f_small = fit_font(d, feat, FONT_CN, 26, 18, max_w)

    d.text((x, 170), word, font=f_word, fill=WHITE)
    tw = d.textlength(word, font=f_word)
    d.rounded_rectangle([x, 318, x + tw, 326], radius=4, fill=GOLD)
    d.text((x, 350), tag, font=f_tag, fill=(159, 182, 217))
    d.text((x, 430), feat, font=f_small, fill=(120, 146, 186))
    out = add_gloss(img, radius=18)
    return out


def main():
    draw_badge(512).save(OUT / "icon-512.png")
    draw_banner().save(OUT / "banner-1280x640.png")
    print(f"written: {OUT/'icon-512.png'}")
    print(f"written: {OUT/'banner-1280x640.png'}")


if __name__ == "__main__":
    main()
