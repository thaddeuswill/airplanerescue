#!/usr/bin/env python3
"""The hangar toolbox's 3D texture: a flat, front-on red steel face with four drawers, chrome pulls,
label plates and worn paint, plus its roughness map (toolbox_drawers_roughness.png, same layout, white = rough). Quiet. Usage: tools/draw_toolbox_texture.py [outdir]  (default dist/toolbox)."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

import draw_toolbox_drawers as D  # noqa: E402

N, S = 1024, D.S
LABELS = ["HAND TOOLS", "WRENCHES", "TEST INSTRUMENTS", "SHOP SUPPLIES"]
RED_TOP, RED_BOT = (206, 50, 38), (150, 30, 24)


def vgrad(w, h, a, b):
    g = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(g)
    for y in range(h):
        d.line([(0, y), (w, y)], fill=D.lerp(a, b, y / max(1, h - 1)) + (255,))
    return g


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else D.ROOT / "dist" / "toolbox"
    out.mkdir(parents=True, exist_ok=True)
    W = N * S
    rnd = random.Random(7)
    img = vgrad(W, W, RED_TOP, RED_BOT)
    d = ImageDraw.Draw(img)
    R = Image.new("L", (W, W), 118)  # roughness: painted steel is semi-gloss
    rd = ImageDraw.Draw(R)
    # paint grain
    grain = Image.effect_noise((W, W), 38).convert("L").filter(ImageFilter.GaussianBlur(1.2 * S))
    img.alpha_composite(Image.merge("RGBA", (grain, grain, grain, grain.point(lambda v: 26))))
    # steel top band and rubber base band
    d.rectangle([0, 0, W, 70 * S], fill=(188, 190, 196, 255))
    for y in range(70 * S):
        t = y / (70 * S)
        d.line([(0, y), (W, y)], fill=D.lerp((232, 234, 238), (130, 132, 138), t) + (255,))
    d.rectangle([0, 66 * S, W, 74 * S], fill=(40, 12, 10, 255))
    for y in range(70 * S):  # polished steel top band: smooth, a little rougher toward the bottom
        rd.line([(0, y), (W, y)], fill=int(48 + 28 * y / (70 * S)))
    rd.rectangle([0, 66 * S, W, 74 * S], fill=200)
    rd.rectangle([0, (N - 62) * S, W, W], fill=214)  # rubber base: rough
    d.rectangle([0, (N - 56) * S, W, W], fill=(30, 30, 32, 255))
    d.rectangle([0, (N - 62) * S, W, (N - 56) * S], fill=(70, 70, 74, 255))
    # four drawers
    top, bottom, gap = 100, N - 90, 14
    h = (bottom - top - gap * 3) / 4
    for i, label in enumerate(LABELS):
        y0 = top + i * (h + gap)
        d.rounded_rectangle([24 * S, int((y0 - 6) * S), (N - 24) * S, int((y0 + h + 6) * S)], radius=16 * S, fill=(40, 12, 10, 255))  # recess
        rd.rounded_rectangle([24 * S, int((y0 - 6) * S), (N - 24) * S, int((y0 + h + 6) * S)], radius=16 * S, fill=205)  # dark gaps hold grime
        face = vgrad(int((N - 56) * S), int(h * S), (226, 62, 48), (160, 34, 26))
        m = Image.new("L", face.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, face.width - 1, face.height - 1], radius=12 * S, fill=255)
        face.putalpha(m)
        img.alpha_composite(face, (28 * S, int(y0 * S)))
        rd.rounded_rectangle([28 * S, int(y0 * S), (N - 28) * S, int((y0 + h) * S)], radius=12 * S, fill=104)  # the painted drawer front, a touch glossier
        rd.rectangle([34 * S, int((y0 + 5) * S), (N - 34) * S, int((y0 + 11) * S)], fill=70)  # the lit edge shines
        d.rectangle([34 * S, int((y0 + 5) * S), (N - 34) * S, int((y0 + 11) * S)], fill=(255, 196, 176, 110))  # lit top edge
        # label plate
        d.rounded_rectangle([64 * S, int((y0 + h * 0.18) * S), 400 * S, int((y0 + h * 0.18 + 62) * S)], radius=6 * S, fill=(238, 230, 202, 255), outline=(120, 100, 60, 255), width=3 * S)
        rd.rounded_rectangle([64 * S, int((y0 + h * 0.18) * S), 400 * S, int((y0 + h * 0.18 + 62) * S)], radius=6 * S, fill=150)  # paper-ish label plate
        D.text(img, (232, y0 + h * 0.18 + 31), label, 36, (50, 36, 20, 255), "mm")
        for rx in (82, 382):
            D.orb(img, rx, y0 + h * 0.18 + 82, 8, (190, 192, 198))
            rd.ellipse([(rx - 8) * S, int((y0 + h * 0.18 + 74) * S), (rx + 8) * S, int((y0 + h * 0.18 + 90) * S)], fill=45)  # chrome rivets
        # chrome pull, centred on the right two thirds
        px0, px1, py = 450, 960, y0 + h * 0.62
        d.rounded_rectangle([px0 * S, int((py - 32) * S), px1 * S, int((py + 32) * S)], radius=30 * S, fill=(26, 26, 30, 255))
        rd.rounded_rectangle([px0 * S, int((py - 32) * S), px1 * S, int((py + 32) * S)], radius=30 * S, fill=190)  # the pull's dark pocket
        rd.rounded_rectangle([(px0 + 20) * S, int((py - 17) * S), (px1 - 20) * S, int((py + 17) * S)], radius=17 * S, fill=26)  # polished chrome bar
        bar = D.metal_bar(px1 - px0 - 40, 34, (214, 216, 222), 17)
        img.alpha_composite(bar, (int((px0 + 20) * S), int((py - 17) * S)))
        for px in (px0 + 12, px1 - 12):
            D.orb(img, px, py, 14, (200, 202, 208))
    # worn paint: chips, scratches and a few oil streaks over everything
    wear = Image.new("RGBA", img.size, (0, 0, 0, 0))
    wd = ImageDraw.Draw(wear)
    for _ in range(260):
        x, y = rnd.uniform(0, N), rnd.uniform(80, N - 60)
        a = rnd.uniform(0, math.tau)
        ln = rnd.uniform(14, 90)
        wd.line([(x * S, y * S), ((x + ln * math.cos(a)) * S, (y + ln * math.sin(a)) * S)], fill=(228, 160, 146, rnd.randint(40, 110)), width=max(1, int(rnd.uniform(1, 2.6) * S)))
        rd.line([(x * S, y * S), ((x + ln * math.cos(a)) * S, (y + ln * math.sin(a)) * S)], fill=82, width=max(1, int(rnd.uniform(1, 2.6) * S)))  # scratches catch the light
    for _ in range(140):  # chips down to bare steel near the drawer edges
        x, y = rnd.uniform(20, N - 20), rnd.uniform(90, N - 70)
        r = rnd.uniform(2, 7)
        wd.ellipse([(x - r) * S, (y - r * 0.7) * S, (x + r) * S, (y + r * 0.7) * S], fill=(170, 172, 176, rnd.randint(110, 200)))
        rd.ellipse([(x - r) * S, (y - r * 0.7) * S, (x + r) * S, (y + r * 0.7) * S], fill=66)  # bare steel chips are shiny
    for _ in range(12):  # grease streaks running down
        x, y = rnd.uniform(40, N - 40), rnd.uniform(110, N - 300)
        x2, y2, gw = x + rnd.uniform(-4, 4), y + rnd.uniform(60, 220), rnd.uniform(3, 9)
        wd.line([(x * S, y * S), (x2 * S, y2 * S)], fill=(40, 12, 10, 36), width=int(gw * S))
        rd.line([(x * S, y * S), (x2 * S, y2 * S)], fill=176, width=int(gw * S))  # grease dulls the paint
    img.alpha_composite(wear.filter(ImageFilter.GaussianBlur(0.6 * S)))
    img = img.resize((N, N), Image.LANCZOS)
    img.convert("RGB").save(out / "toolbox_drawers_texture.png")
    noise = Image.effect_noise((N, N), 26)  # fine unevenness in the gloss
    arr = np.asarray(R.resize((N, N), Image.LANCZOS), dtype=np.float32) + (np.asarray(noise, dtype=np.float32) - 128.0) * 0.10
    Image.fromarray(np.clip(arr, 0, 255).astype("uint8"), "L").save(out / "toolbox_drawers_roughness.png")
    print(f"draw_toolbox_texture: written to {out}")


if __name__ == "__main__":
    main()
