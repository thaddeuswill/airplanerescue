#!/usr/bin/env python3
"""Draws the four hangar-toolbox drawers as 2D scene art: one PNG per drawer, every tool laid
in a foam tray. Quiet: prints one summary line. Usage: tools/draw_toolbox_drawers.py [outdir]
Default outdir: textures/toolbox; data/toolbox_drawers.json holds each tool's clickable rectangle. Size 1000x600 to match the work scenes (they are 1000 px wide)."""
import json
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H, S = 1000, 600, 3  # drawn at 3x, saved at 1x
FONT = str(ROOT / "fonts" / "BigShouldersDisplay.ttf")


ORG = [0.0, 0.0]  # where a rotating tool's own (0, 0) sits in its layer while it is drawn


def begin():
    ORG[0], ORG[1] = 500.0, 300.0


def P(x, y):
    return ((x + ORG[0]) * S, (y + ORG[1]) * S)


def layer():
    return Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))


def sc(v):
    return [int((x + ORG[i % 2]) * S) for i, x in enumerate(v)]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def metal_bar(length, width, base=(176, 178, 184), radius=None):
    """A horizontal rounded bar shaded like a cylinder (dark edge, bright stripe)."""
    L, Wd = int(length * S), int(width * S)
    img = Image.new("RGBA", (L, Wd), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for y in range(Wd):
        t = y / max(1, Wd - 1)
        k = 0.45 + 0.55 * math.sin(math.pi * t) ** 0.7
        hi = max(0.0, 1.0 - abs(t - 0.32) * 6) * 0.35
        c = tuple(min(255, int(b * k + 255 * hi)) for b in base)
        d.line([(0, y), (L, y)], fill=c + (255,))
    mask = Image.new("L", (L, Wd), 0)
    r = int((radius if radius is not None else width / 2) * S)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, L - 1, Wd - 1], radius=r, fill=255)
    img.putalpha(mask)
    return img


def put(lay, img, cx, cy, angle=0.0):
    """Paste img centred on (cx, cy), turned by angle degrees (anticlockwise)."""
    r = img.rotate(angle, expand=True, resample=Image.BICUBIC)
    lay.alpha_composite(r, (int((cx + ORG[0]) * S - r.width / 2), int((cy + ORG[1]) * S - r.height / 2)))


def ellipse(lay, cx, cy, r, fill, outline=None, ow=0):
    d = ImageDraw.Draw(lay)
    d.ellipse(sc([cx - r, cy - r, cx + r, cy + r]), fill=fill, outline=outline, width=int(ow * S))


def orb(lay, cx, cy, r, base, light=(-0.35, -0.4)):
    """A shaded disc: bright where the light hits, dark at the far edge."""
    n = int(r * 2 * S)
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    px = img.load()
    lx, ly = light
    for y in range(n):
        for x in range(n):
            dx, dy = (x - n / 2) / (n / 2), (y - n / 2) / (n / 2)
            rr = dx * dx + dy * dy
            if rr <= 1.0:
                sh = 0.55 + 0.45 * max(0.0, 1 - ((dx - lx) ** 2 + (dy - ly) ** 2) ** 0.5 / 1.3)
                px[x, y] = tuple(min(255, int(c * sh)) for c in base) + (255,)
    m = Image.new("L", (n, n), 0)
    ImageDraw.Draw(m).ellipse([0, 0, n - 1, n - 1], fill=255)
    img.putalpha(m)
    lay.alpha_composite(img, (int((cx + ORG[0]) * S - n / 2), int((cy + ORG[1]) * S - n / 2)))


def hexhole(lay, cx, cy, r, col=(70, 72, 78)):
    pts = [(cx + r * math.cos(math.radians(60 * i + 30)), cy + r * math.sin(math.radians(60 * i + 30))) for i in range(6)]
    ImageDraw.Draw(lay).polygon([P(x, y) for x, y in pts], fill=col + (255,), outline=(30, 30, 34, 255))


def text(img, xy, s, size, fill, anchor="la"):
    d = ImageDraw.Draw(img)
    d.text(P(xy[0], xy[1]), s, font=ImageFont.truetype(FONT, int(size * S)), fill=fill, anchor=anchor)


# ---------- the tools ----------

def screwdriver(cx, cy, ang):
    begin()
    t = layer()
    shaft = metal_bar(150, 10, (205, 207, 212), 4)
    handle = metal_bar(120, 46, (206, 58, 30), 22)
    fer = metal_bar(24, 30, (190, 192, 198), 5)
    put(t, shaft, 75, 0)
    put(t, handle, -60, 0)
    put(t, fer, 6, 0)
    put(t, metal_bar(18, 12, (150, 152, 158), 2), 148, 0)
    return rotate_about(t, cx, cy, ang, 1.7)


def rotate_about(t, cx, cy, ang, k=1.0):
    """The tool was drawn around (0, 0) in tool space: scale it by k, turn it by ang, and put that point at (cx, cy)."""
    out = layer()
    ox, oy = P(0, 0)
    if k != 1.0:
        t = t.resize((int(t.width * k), int(t.height * k)), Image.LANCZOS)
        ox, oy = ox * k, oy * k
    r = t.rotate(ang, center=(ox, oy), resample=Image.BICUBIC)
    out.paste(r, (int(cx * S - ox), int(cy * S - oy)), r)
    ORG[0] = ORG[1] = 0.0
    return out


def tool_shadow(base, off=(6, 8), blur=7, strength=150):
    a = base.split()[3].point(lambda v: min(255, v * strength // 255))
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sh.putalpha(a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur * S))
    out = Image.new("RGBA", base.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (off[0] * S, off[1] * S))
    return out


def pliers(cx, cy, ang):
    begin()
    t = layer()
    grip = metal_bar(150, 26, (34, 34, 38), 12)
    shank = metal_bar(54, 14, (196, 198, 204), 6)
    jaw = metal_bar(84, 15, (214, 216, 222), 5)
    for s_ in (-1, 1):
        put(t, grip, -88, s_ * 19, -s_ * 6)  # handles, spread apart
        put(t, shank, -8, s_ * 6, -s_ * 8)
        put(t, jaw, 56, s_ * 9, -s_ * 5)  # jaws, closing to the tips
    orb(t, 10, 0, 15, (204, 206, 212))
    ellipse(t, 10, 0, 5, (70, 72, 78, 255))
    put(t, metal_bar(34, 14, (170, 172, 178), 6), 20, 0)  # the wire-twisting knob
    orb(t, 100, 0, 7, (226, 228, 234))
    return rotate_about(t, cx, cy, ang, 1.5)


def rag(cx, cy, ang):
    begin()
    t = layer()
    rnd = random.Random(4)
    pts = []
    for i in range(18):
        a = i / 18 * math.tau
        r = 70 + rnd.uniform(-10, 14)
        pts.append((r * 1.25 * math.cos(a), r * 0.9 * math.sin(a)))
    d = ImageDraw.Draw(t)
    d.polygon([P(x, y) for x, y in pts], fill=(180, 36, 30, 255))
    for i in range(7):
        x0, y0 = rnd.uniform(-60, 40), rnd.uniform(-40, 40)
        d.line([P(x0, y0), P(x0 + rnd.uniform(25, 50), y0 + rnd.uniform(-10, 10))], fill=(120, 20, 18, 255), width=int(3 * S))
        d.line([P(x0 + 3, y0 + 4), P(x0 + 40, y0 + 3)], fill=(214, 70, 58, 255), width=int(2 * S))
    return rotate_about(t, cx, cy, ang, 1.4)


def ratchet(cx, cy, ang):
    begin()
    t = layer()
    put(t, metal_bar(230, 34, (178, 180, 186), 14), 140, 0)
    orb(t, 8, 0, 46, (174, 176, 182))
    ellipse(t, 8, 0, 34, (140, 142, 148, 255), (90, 92, 98, 255), 2)
    orb(t, 8, 0, 24, (96, 98, 104))
    hexhole(t, 8, 0, 11)
    put(t, metal_bar(34, 11, (60, 60, 64), 4), 46, -42, 40)
    return rotate_about(t, cx, cy, ang, 1.35)


def socket(cx, cy, r):
    t = layer()
    orb(t, cx, cy, r, (150, 152, 158))
    ellipse(t, cx, cy, r * 0.78, (60, 62, 68, 255))
    hexhole(t, cx, cy, r * 0.58, (24, 24, 28))
    return t


def torque(cx, cy, ang):
    begin()
    t = layer()
    put(t, metal_bar(240, 20, (200, 202, 208), 8), 190, 0)
    put(t, metal_bar(170, 38, (30, 30, 34), 16), 70, 0)
    for i in range(10):  # grip ribs
        ImageDraw.Draw(t).line([P(-8 + i * 16, -16), P(-8 + i * 16, 16)], fill=(60, 60, 66, 255), width=int(2 * S))
    for i in range(9):  # scale ticks
        ImageDraw.Draw(t).line([P(175 + i * 14, -9), P(175 + i * 14, -2 if i % 2 else -5)], fill=(40, 40, 44, 255), width=int(2 * S))
    orb(t, 322, 0, 30, (176, 178, 184))
    ellipse(t, 322, 0, 21, (128, 130, 136, 255))
    hexhole(t, 322, 0, 9)
    return rotate_about(t, cx, cy, ang, 1.25)


def compression_tester(cx, cy):
    t = layer()
    d = ImageDraw.Draw(t)
    pts = [(cx - 40 + 70 * math.cos(i / 40 * 5.5) * (1 + i / 60), cy + 50 + 38 * math.sin(i / 40 * 5.5) * (1 + i / 60)) for i in range(45)]
    d.line([(x * S, y * S) for x, y in pts], fill=(24, 24, 26, 255), width=int(13 * S), joint="curve")
    d.line([(x * S, y * S) for x, y in pts], fill=(70, 70, 76, 255), width=int(4 * S), joint="curve")
    orb(t, cx, cy, 86, (24, 24, 28))
    ellipse(t, cx, cy, 76, (225, 224, 214, 255), (140, 140, 140, 255), 3)
    for i in range(0, 61):  # 0-200 psi sweep
        a = math.radians(135 + i * 4.5)
        r0, r1 = 62, 70 if i % 5 == 0 else 66
        d.line([((cx + r0 * math.cos(a)) * S, (cy + r0 * math.sin(a)) * S), ((cx + r1 * math.cos(a)) * S, (cy + r1 * math.sin(a)) * S)], fill=(30, 30, 34, 255), width=int(2 * S))
    text(t, (cx, cy + 26), "COMPRESSION", 12, (50, 50, 54, 255), "mm")
    a = math.radians(135 + 41 * 4.5)
    d.line([(cx * S, cy * S), ((cx + 56 * math.cos(a)) * S, (cy + 56 * math.sin(a)) * S)], fill=(200, 30, 24, 255), width=int(4 * S))
    ellipse(t, cx, cy, 6, (40, 40, 44, 255))
    put(t, metal_bar(70, 22, (200, 160, 70), 8), cx + 118, cy - 14, -8)  # brass body and fitting
    put(t, metal_bar(34, 34, (200, 160, 70), 8), cx + 160, cy - 18, -8)
    put(t, metal_bar(70, 14, (90, 92, 98), 6), cx + 188, cy - 24, -8)
    put(t, metal_bar(40, 14, (210, 60, 30), 6), cx + 130, cy + 20, 70)  # release knob
    return t


def timing_light(cx, cy):
    t = layer()
    d = ImageDraw.Draw(t)
    cable = [(cx + 90 + 60 * i / 30 + 18 * math.sin(i * 0.9), cy + 40 + i * 3.4 + 8 * math.cos(i * 0.9)) for i in range(34)]
    d.line([(x * S, y * S) for x, y in cable], fill=(24, 24, 26, 255), width=int(7 * S), joint="curve")
    put(t, metal_bar(150, 56, (214, 168, 38), 22), cx, cy, 0)  # yellow body
    put(t, metal_bar(34, 78, (42, 42, 46), 10), cx - 80, cy, 0)  # lens housing
    ellipse(t, cx - 92, cy, 28, (250, 250, 235, 255), (90, 90, 94, 255), 3)
    ellipse(t, cx - 92, cy, 18, (190, 235, 250, 255))
    put(t, metal_bar(46, 100, (36, 36, 40), 14), cx + 48, cy + 62, -18)  # pistol grip
    put(t, metal_bar(30, 14, (200, 40, 30), 6), cx + 28, cy + 28, -18)  # trigger
    put(t, metal_bar(46, 12, (24, 24, 26), 5), cx + 84, cy - 12, 0)
    for k, col in enumerate(((200, 36, 30), (30, 30, 34), (200, 36, 30))):  # battery clips
        put(t, metal_bar(58, 22, col, 8), cx + 130 + k * 22, cy + 158 + k * 14, 40 - k * 28)
    return t


def fabric_tester(cx, cy, ang):
    begin()
    t = layer()
    put(t, metal_bar(190, 44, (190, 192, 198), 18), 80, 0)
    put(t, metal_bar(60, 20, (150, 152, 158), 8), -20, 0)
    put(t, metal_bar(78, 6, (210, 212, 218), 3), 215, 0)
    ellipse(t, 220, 0, 4, (230, 230, 235, 255))
    orb(t, 48, 0, 36, (36, 36, 40))
    ellipse(t, 48, 0, 30, (230, 228, 214, 255), (120, 120, 120, 255), 2)
    d = ImageDraw.Draw(t)
    for i in range(0, 11):
        a = math.radians(150 + i * 24)
        d.line([P(48 + 20 * math.cos(a), 20 * math.sin(a)), P(48 + 27 * math.cos(a), 27 * math.sin(a))], fill=(30, 30, 34, 255), width=int(2 * S))
    a = math.radians(150 + 5 * 24)
    d.line([P(48, 0), P(48 + 20 * math.cos(a), 20 * math.sin(a))], fill=(200, 30, 24, 255), width=int(3 * S))
    return rotate_about(t, cx, cy, ang, 1.3)


def safety_wire_spool(cx, cy):
    t = layer()
    orb(t, cx, cy, 64, (170, 172, 178))
    d = ImageDraw.Draw(t)
    for r in range(58, 20, -4):
        d.ellipse(sc([cx - r, cy - r, cx + r, cy + r]), outline=(222, 224, 230, 255) if r % 8 else (150, 152, 158, 255), width=int(2 * S))
    ellipse(t, cx, cy, 20, (60, 62, 68, 255), (30, 30, 34, 255), 2)
    ellipse(t, cx, cy, 8, (20, 20, 22, 255))
    d.line(sc([cx + 40, cy + 40, cx + 100, cy + 70, cx + 150, cy + 56]), fill=(220, 222, 228, 255), width=int(3 * S), joint="curve")
    return t


def cotter_pins(cx, cy):
    t = layer()
    d = ImageDraw.Draw(t)
    ImageDraw.Draw(t).rounded_rectangle(sc([cx - 70, cy - 40, cx + 70, cy + 40]), radius=10 * S, fill=(214, 180, 90, 255), outline=(120, 90, 30, 255), width=int(3 * S))
    d.rectangle(sc([cx - 70, cy - 14, cx + 70, cy + 14]), fill=(190, 40, 30, 255))
    text(t, (cx, cy), "COTTER PINS", 17, (250, 240, 220, 255), "mm")
    for i in range(5):
        x, y, a = cx + 90 + i * 10, cy - 30 + i * 18, -20 + i * 14
        pin = layer()
        pd = ImageDraw.Draw(pin)
        pd.line(sc([0, 0, 52, 0]), fill=(200, 202, 208, 255), width=int(5 * S))
        pd.line(sc([0, 6, 52, 6]), fill=(170, 172, 178, 255), width=int(4 * S))
        pd.ellipse(sc([-9, -4, 4, 10]), outline=(200, 202, 208, 255), width=int(3 * S))
        t.alpha_composite(rotate_about(pin, x, y, a))
    return t


def can(cx, cy, w, h, body, label, band, ang=0, nozzle=False):
    begin()
    t = layer()
    cyl = metal_bar(h, w, body, 10)
    lab = Image.new("RGBA", cyl.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lab)
    ld.rectangle([int(h * 0.22) * S, 0, int(h * 0.78) * S, w * S], fill=band + (255,))
    cyl2 = Image.alpha_composite(cyl, Image.composite(lab, Image.new("RGBA", cyl.size, (0, 0, 0, 0)), cyl.split()[3]))
    # keep the cylinder shading over the label
    shade = metal_bar(h, w, (255, 255, 255), 10)
    sh = Image.new("RGBA", cyl.size, (0, 0, 0, 0))
    sh.putalpha(shade.split()[0].point(lambda v: 255 - v))
    cyl2.alpha_composite(Image.merge("RGBA", (Image.new("L", cyl.size, 0),) * 3 + (sh.split()[3].point(lambda v: v // 2),)))
    ImageDraw.Draw(cyl2).text((h * S * 0.5, w * S * 0.5), label, font=ImageFont.truetype(FONT, int(w * 0.34 * S)), fill=(250, 245, 235, 255), anchor="mm")
    put(t, cyl2, 0, 0)
    put(t, metal_bar(h * 0.18, w * 0.7, (200, 202, 208), 8), h * 0.5 + h * 0.09, 0)
    if nozzle:
        put(t, metal_bar(h * 0.12, w * 0.3, (210, 50, 36), 6), h * 0.5 + h * 0.2, 0)
    return rotate_about(t, cx, cy, ang)


def dope_tin(cx, cy):
    t = layer()
    orb(t, cx, cy, 62, (190, 192, 198))
    ellipse(t, cx, cy, 52, (206, 168, 56, 255), (130, 100, 30, 255), 3)
    text(t, (cx, cy - 4), "DOPE", 26, (60, 40, 14, 255), "mm")
    text(t, (cx, cy + 20), "CLEAR", 12, (60, 40, 14, 255), "mm")
    d = ImageDraw.Draw(t)
    d.arc(sc([cx - 44, cy - 44, cx + 44, cy + 44]), 200, 340, fill=(250, 232, 160, 255), width=int(3 * S))
    return t


def gasket_pack(cx, cy):
    t = layer()
    d = ImageDraw.Draw(t)
    d.rounded_rectangle(sc([cx - 80, cy - 52, cx + 80, cy + 52]), radius=8 * S, fill=(232, 224, 196, 255), outline=(150, 140, 100, 255), width=int(3 * S))
    for i, (gx, gy, r) in enumerate(((-40, -8, 26), (14, -14, 20), (52, 6, 24), (-8, 24, 14), (30, 28, 12))):
        d.ellipse(sc([cx + gx - r, cy + gy - r, cx + gx + r, cy + gy + r]), fill=(110, 84, 54, 255), outline=(70, 50, 30, 255), width=int(2 * S))
        d.ellipse(sc([cx + gx - r * 0.55, cy + gy - r * 0.55, cx + gx + r * 0.55, cy + gy + r * 0.55]), fill=(232, 224, 196, 255), outline=(70, 50, 30, 255), width=int(2 * S))
    text(t, (cx, cy + 44), "GASKET ASSORTMENT", 12, (90, 70, 40, 255), "mm")
    return t


# ---------- the drawer ----------

FRONT = (176, 38, 30)


def drawer_base(title, cutouts):
    """Painted drawer front with a label plate, a steel tray and a foam insert with each cut-out."""
    img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    for y in range(H * S):  # tray floor: dim steel
        t = y / (H * S)
        d.line([(0, y), (W * S, y)], fill=lerp((78, 80, 86), (46, 48, 52), t) + (255,))
    d.rectangle([0, 0, W * S, 92 * S], fill=FRONT + (255,))  # drawer front
    for y in range(92 * S):
        t = y / (92 * S)
        d.line([(0, y), (W * S, y)], fill=lerp((206, 52, 40), (146, 30, 24), t) + (255,))
    d.rectangle([0, 88 * S, W * S, 96 * S], fill=(40, 12, 10, 255))
    d.rounded_rectangle(sc([300, 20, 700, 60]), radius=18 * S, fill=(28, 28, 32, 255), outline=(190, 192, 198, 255), width=int(4 * S))  # handle slot
    d.rounded_rectangle(sc([52, 24, 252, 66]), radius=4 * S, fill=(236, 228, 200, 255), outline=(120, 100, 60, 255), width=int(2 * S))
    text(img, (152, 46), title, 28, (50, 36, 20, 255), "mm")
    for rx in (24, 976):
        orb(img, rx, 46, 9, (170, 172, 178))
    d.rounded_rectangle(sc([26, 116, 974, 576]), radius=16 * S, fill=(86, 90, 98, 255), outline=(30, 32, 36, 255), width=int(4 * S))  # foam
    foam = Image.new("RGBA", img.size, (0, 0, 0, 0))
    fd = ImageDraw.Draw(foam)
    rnd = random.Random(11)
    for _ in range(16000):  # foam grain
        x, y = rnd.randint(30 * S, 970 * S), rnd.randint(120 * S, 572 * S)
        fd.point((x, y), fill=(120, 124, 132, rnd.randint(30, 100)))
    img.alpha_composite(foam)
    for c in cutouts:  # recess: dark pocket with a lit lower lip
        cut = Image.new("L", img.size, 0)
        cd = ImageDraw.Draw(cut)
        c(cd)
        dark = Image.new("RGBA", img.size, (30, 31, 35, 255))
        img.paste(dark, (0, 0), cut)
        lip = Image.new("RGBA", img.size, (96, 96, 102, 110))
        img.paste(lip, (0, 3 * S), cut.point(lambda v: v // 3))
        img.paste(dark, (0, 0), cut)
    return img


def silhouette_of(lay, grow=7):
    """The tool's outline grown a little: the pocket cut in the foam around it."""
    a = lay.split()[3].filter(ImageFilter.GaussianBlur(grow * S * 0.75))
    return a.point(lambda v: 255 if v > 16 else 0)


def build(title, items):
    """items: [(id, layer)]. Returns the picture and the clickable rectangles [id, x, y, w, h] in 1000x600 pixels."""
    tools_list = [t for _, t in items]
    pockets = [silhouette_of(t) for t in tools_list]
    base = drawer_base(title, [lambda cd, p=p: cd.bitmap((0, 0), p.convert("1"), fill=255) for p in pockets])
    for t in tools_list:
        base.alpha_composite(tool_shadow(t, (4, 6), 5, 190))
        base.alpha_composite(t)
    vg = Image.new("L", base.size, 0)
    ImageDraw.Draw(vg).ellipse([-200 * S, 60 * S, (W + 200) * S, (H + 260) * S], fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(120 * S))
    dark = Image.new("RGBA", base.size, (0, 0, 0, 90))
    base.paste(dark, (0, 0), vg.point(lambda v: 255 - v))
    rects = []
    for ident, t in items:
        x0, y0, x1, y1 = t.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox()
        x0, y0, x1, y1 = max(x0 // S, 0), max(y0 // S, 96), min(x1 // S + 1, W), min(y1 // S + 1, H)
        rects.append([ident, x0, y0, x1 - x0, y1 - y0])
    return base.resize((W, H), Image.LANCZOS).convert("RGB"), rects


def drawers():
    d1 = ("HAND TOOLS", [("screwdriver", screwdriver(270, 470, -5)), ("pliers", pliers(540, 250, -7)), ("rag", rag(840, 450, 14))])
    d2 = ("WRENCHES", [("ratchet", ratchet(115, 245, 16)), ("torque", torque(110, 480, -6)),
                       ("ratchet", socket(620, 200, 52)), ("ratchet", socket(745, 200, 46)), ("ratchet", socket(855, 200, 40)),
                       ("ratchet", socket(640, 360, 34)), ("ratchet", socket(740, 360, 30)), ("ratchet", socket(825, 360, 26)), ("ratchet", socket(900, 360, 22))])
    d3 = ("TEST INSTRUMENTS", [("tester", compression_tester(190, 270)), ("timing", timing_light(580, 250)), ("punch", fabric_tester(430, 490, -4))])
    d4 = ("SHOP SUPPLIES", [("Safety wire", safety_wire_spool(130, 230)), ("Cotter pin", cotter_pins(300, 190)), ("Dope", dope_tin(560, 230)),
                            ("Penetrant", can(260, 420, 62, 150, (210, 60, 40), "PENETRANT", (40, 70, 140), -12, True)),
                            ("Aviation oil", can(480, 440, 58, 130, (230, 190, 60), "AV OIL", (30, 30, 34), 6)),
                            ("Brake fluid", can(700, 430, 48, 110, (200, 202, 208), "BRAKE FLUID", (190, 40, 30), -8)),
                            ("Gasket", gasket_pack(830, 250))])
    return {"drawer_hand_tools": d1, "drawer_wrenches": d2, "drawer_test_instruments": d3, "drawer_shop_supplies": d4}


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "textures" / "toolbox"
    out.mkdir(parents=True, exist_ok=True)
    data = {}
    for name, (title, items) in drawers().items():
        img, rects = build(title, items)
        img.save(out / f"{name}.png")
        data[name] = {"title": title, "rects": rects}
    (ROOT / "data" / "toolbox_drawers.json").write_text(json.dumps(data, indent=1))
    print(f"draw_toolbox_drawers: {len(data)} drawers written to {out} and data/toolbox_drawers.json")


if __name__ == "__main__":
    main()
