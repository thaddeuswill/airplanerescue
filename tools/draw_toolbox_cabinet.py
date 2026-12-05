#!/usr/bin/env python3
"""Draws the hangar toolbox itself: a rolling red steel cabinet with four labelled drawers.
Quiet. Usage: tools/draw_toolbox_cabinet.py [outdir]   (default dist/toolbox). 1000x720, transparent."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

import draw_toolbox_drawers as D  # noqa: E402

S = D.S
CW, CH = 1000, 720
LABELS = ["HAND TOOLS", "WRENCHES", "TEST INSTRUMENTS", "SHOP SUPPLIES"]


def canvas():
    return Image.new("RGBA", (CW * S, CH * S), (0, 0, 0, 0))


def sc(*v):
    return [int(x * S) for x in v]


def grad_rect(img, box, top, bottom, radius, horizontal=None):
    x0, y0, x1, y1 = [int(v * S) for v in box]
    w, h = x1 - x0, y1 - y0
    g = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(g)
    for y in range(h):
        d.line([(0, y), (w, y)], fill=D.lerp(top, bottom, y / max(1, h - 1)) + (255,))
    if horizontal:  # side light: bright left edge, dark right edge
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        for x in range(w):
            t = x / max(1, w - 1)
            a = int(70 * max(0, 1 - t * 9)) if t < 0.11 else int(80 * max(0, (t - 0.86) * 7))
            col = (255, 255, 255, a) if t < 0.5 else (0, 0, 0, a)
            sd.line([(x, 0), (x, h)], fill=col)
        g.alpha_composite(sh)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=int(radius * S), fill=255)
    g.putalpha(m)
    img.alpha_composite(g, (x0, y0))


def caster(img, cx, cy):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(sc(cx - 22, cy - 34, cx + 22, cy - 6), radius=6 * S, fill=(80, 82, 88, 255), outline=(30, 30, 34, 255), width=3 * S)  # fork plate
    d.rectangle(sc(cx - 20, cy - 8, cx + 20, cy + 40), fill=(70, 72, 78, 255), outline=(30, 30, 34, 255), width=3 * S)
    D.orb(img, cx, cy + 40, 36, (30, 30, 34))
    D.ellipse(img, cx, cy + 40, 24, (46, 46, 50, 255), (18, 18, 20, 255), 3)
    D.orb(img, cx, cy + 40, 12, (200, 202, 208))
    D.ellipse(img, cx, cy + 40, 4, (60, 60, 66, 255))


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else D.ROOT / "dist" / "toolbox"
    out.mkdir(parents=True, exist_ok=True)
    img = canvas()
    # shadow on the floor
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse(sc(150, 640, 850, 706), fill=(0, 0, 0, 150))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14 * S)))
    caster(img, 270, 630)
    caster(img, 730, 630)
    # body
    d = ImageDraw.Draw(img)
    grad_rect(img, (205, 142, 795, 668 - 30), (216, 56, 42), (150, 30, 24), 14, True)
    d.rounded_rectangle(sc(205, 600, 795, 640), radius=10 * S, fill=(28, 28, 30, 255))  # rubber bumper
    d.rectangle(sc(205, 600, 795, 606), fill=(60, 60, 64, 255))
    # top: a steel work surface and lid seam
    grad_rect(img, (190, 108, 810, 148), (220, 222, 228), (128, 130, 136), 10)
    d.rectangle(sc(198, 114, 802, 118), fill=(250, 250, 252, 160))
    D.text(img, (500, 128), "AIRPLANE RESCUE  ·  FIELD SERVICE", 15, (70, 72, 78, 255), "mm")
    # drawers
    top, h, gap = 164, 104, 8
    for i, label in enumerate(LABELS):
        y0 = top + i * (h + gap)
        d.rounded_rectangle(sc(222, y0 - 4, 778, y0 + h + 4), radius=8 * S, fill=(40, 12, 10, 255))  # recess
        grad_rect(img, (226, y0, 774, y0 + h), (232, 66, 50), (160, 34, 26), 7, True)
        d.rectangle(sc(230, y0 + 3, 770, y0 + 6), fill=(255, 190, 170, 120))  # lit upper edge
        # label plate, left
        d.rounded_rectangle(sc(250, y0 + 14, 440, y0 + 52), radius=4 * S, fill=(238, 230, 202, 255), outline=(120, 100, 60, 255), width=2 * S)
        D.text(img, (345, y0 + 33), label, 22, (50, 36, 20, 255), "mm")
        for rx in (258, 432):
            D.orb(img, rx, y0 + 62, 5, (190, 192, 198))
        # chrome pull
        d.rounded_rectangle(sc(470, y0 + 38, 750, y0 + 80), radius=14 * S, fill=(26, 26, 30, 255))
        img.alpha_composite(D.metal_bar(250, 20, (214, 216, 222), 10), (int(485 * S), int((y0 + 49) * S)))
        for px in (482, 748):
            D.orb(img, px, y0 + 59, 8, (200, 202, 208))
    # side handle (right) and lock
    for hy in (210, 480):
        D.orb(img, 806, hy, 8, (200, 202, 208))
    img.alpha_composite(D.metal_bar(300, 18, (214, 216, 222), 9).rotate(90, expand=True), (int(812 * S), int(205 * S)))
    D.orb(img, 740, 128, 9, (200, 180, 90))
    D.ellipse(img, 740, 128, 3, (40, 36, 20, 255))
    img = img.resize((CW, CH), Image.LANCZOS)
    img.save(out / "toolbox_cabinet.png")
    base = Image.new("RGBA", (CW, CH), (77, 89, 77, 255))
    base.alpha_composite(img)
    base.convert("RGB").save(out / "toolbox_cabinet_on_baize.png")
    print(f"draw_toolbox_cabinet: written to {out}")


if __name__ == "__main__":
    main()
