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


def sparkle_polygon(cx, cy, r_out, steps=16):
    """Classic concave 4-point sparkle (like ✦): quadratic bezier edges with
    control at the center give the concave sides."""
    tips = [(cx, cy - r_out), (cx + r_out, cy), (cx, cy + r_out), (cx - r_out, cy)]
    c = (cx, cy)
    pts = []
    for i in range(4):
        p0, p1 = tips[i], tips[(i + 1) % 4]
        for j in range(steps):
            t = j / steps
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t ** 2 * p1[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t ** 2 * p1[1]
            pts.append((x, y))
    return pts


def draw_badge(size):
    """Simplified mark: navy rounded square + one concave sparkle."""
    s = size
    img = rounded_gradient((s, s), radius=int(s * 0.225), top=NAVY_TOP, bottom=NAVY_BOT)
    pts = sparkle_polygon(s / 2, s / 2, s * 0.30)
    grad = Image.new("RGBA", (s, s))
    gd = ImageDraw.Draw(grad)
    for y in range(s):
        t = y / max(1, s - 1)
        c = tuple(int(CREAM[k] + (GOLD[k] - CREAM[k]) * t) for k in range(3)) + (255,)
        gd.line([(0, y), (s, y)], fill=c)
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    img.paste(grad, (0, 0), mask)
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
    """Single-background hero: navy gradient, gold sparkle sitting directly on
    it (no nested badge), soft glow + one thin orbit ring for depth."""
    w, h = 1280, 640
    img = rounded_gradient((w, h), radius=0, top=NAVY_TOP, bottom=NAVY_BOT, horizontal=True)

    cx, cy = 235, 322          # sparkle center
    r_spark = 118              # sparkle radius

    # soft glow behind the sparkle (steel tint, heavily blurred)
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([cx - 210, cy - 210, cx + 210, cy + 210],
                                 fill=(127, 168, 217, 46))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(70)))

    d = ImageDraw.Draw(img)
    # thin orbit ring + two satellite dots
    ring = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rr = int(r_spark * 1.55)
    rd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=GOLD + (80,), width=3)
    for ang in (-0.6, 2.5):
        sx, sy = polar(cx, cy, ang, rr)
        rd.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=GOLD + (150,))
    img.alpha_composite(ring.filter(ImageFilter.GaussianBlur(0.6)))

    # sparkle pasted directly on the banner (gradient through star mask)
    pts = sparkle_polygon(cx, cy, r_spark)
    grad = Image.new("RGBA", (w, h))
    gd = ImageDraw.Draw(grad)
    for y in range(max(0, int(cy - r_spark)), min(h, int(cy + r_spark))):
        t = (y - (cy - r_spark)) / (2 * r_spark)
        c = tuple(int(CREAM[k] + (GOLD[k] - CREAM[k]) * t) for k in range(3)) + (255,)
        gd.line([(0, y), (w, y)], fill=c)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    img.paste(grad, (0, 0), mask)

    # wordmark block
    d = ImageDraw.Draw(img)
    x = 430
    max_w = w - x - 48
    word = "skill-scout"
    tag = "每一次动手，都用对的技能 · The right skill, every time work begins"
    feat = "announce installed skills · scout the ecosystem · install with consent"
    f_word = fit_font(d, word, FONT_BOLD, 116, 72, max_w)
    f_tag = fit_font(d, tag, FONT_CN, 42, 22, max_w)
    f_small = fit_font(d, feat, FONT_CN, 26, 18, max_w)

    d.text((x, 170), word, font=f_word, fill=WHITE)
    tw = d.textlength(word, font=f_word)
    d.rounded_rectangle([x, 318, x + tw, 326], radius=4, fill=GOLD)
    d.text((x, 350), tag, font=f_tag, fill=(159, 182, 217))
    d.text((x, 430), feat, font=f_small, fill=(120, 146, 186))
    return img


def main():
    draw_badge(512).save(OUT / "icon-512.png")
    draw_banner().save(OUT / "banner-1280x640.png")
    print(f"written: {OUT/'icon-512.png'}")
    print(f"written: {OUT/'banner-1280x640.png'}")


if __name__ == "__main__":
    main()
