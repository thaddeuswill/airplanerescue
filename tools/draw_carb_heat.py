"""Draws the five carb-heat work-scene pieces (bg, cowl, cable old/new, swivel, travel) into textures/work.
The bg starts from the compression bay frame so the bench and bolts match; the cowl is the compression cowl.
python3 tools/draw_carb_heat.py"""
import os, random
from PIL import Image, ImageDraw, ImageFilter

W = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "textures", "work")
random.seed(7)


def grad_rect(im, box, c1, c2, vertical=True):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = box
    n = (y1 - y0) if vertical else (x1 - x0)
    for i in range(n):
        t = i / max(1, n - 1)
        c = tuple(int(c1[k] + (c2[k] - c1[k]) * t) for k in range(3))
        if vertical:
            d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)
        else:
            d.line([(x0 + i, y0), (x0 + i, y1)], fill=c)


def grit(im, box, amt=10):
    px = im.load()
    x0, y0, x1, y1 = box
    for _ in range((x1 - x0) * (y1 - y0) // 6):
        x, y = random.randint(x0, x1 - 1), random.randint(y0, y1 - 1)
        r, g, b = px[x, y][:3]
        k = random.randint(-amt, amt)
        px[x, y] = (max(0, min(255, r + k)), max(0, min(255, g + k)), max(0, min(255, b + k)))


# ---- bg
bg = Image.open(os.path.join(W, "compression_bg.png")).convert("RGB")
d = ImageDraw.Draw(bg)
bay = (40, 40, 800, 340)
d.rounded_rectangle(bay, 14, fill=(22, 22, 24))
grad_rect(bg, (60, 60, 780, 320), (44, 44, 48), (28, 28, 30))
d = ImageDraw.Draw(bg)
# firewall bolts
for p in [(52, 52), (788, 52), (52, 328), (788, 328)]:
    d.ellipse([p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7], fill=(120, 120, 124), outline=(30, 30, 30))
# heat muff (exhaust shroud) and box
grad_rect(bg, (590, 130, 750, 270), (150, 152, 158), (84, 86, 92))
d = ImageDraw.Draw(bg)
for y in range(140, 262, 12):
    d.line([(598, y), (742, y)], fill=(70, 72, 78), width=2)
    d.line([(598, y + 2), (742, y + 2)], fill=(176, 178, 184), width=1)
d.rounded_rectangle([590, 130, 750, 270], 8, outline=(40, 40, 44), width=3)
d.rectangle([568, 176, 592, 206], fill=(110, 112, 118), outline=(40, 40, 44))  # door arm stub
d.text((618, 276), "HEAT BOX", fill=(150, 150, 156))
# carburetor intake pipe
grad_rect(bg, (60, 150, 130, 250), (170, 172, 178), (96, 98, 104))
d = ImageDraw.Draw(bg)
d.rounded_rectangle([60, 150, 130, 250], 10, outline=(40, 40, 44), width=3)
d.text((66, 255), "CARB", fill=(150, 150, 156))
# air hose from box to carb (corrugated)
for x in range(130, 590, 7):
    y = 196 + int(3 * ((x // 7) % 2))
    d.line([(x, y - 22), (x, y + 22)], fill=(30, 30, 32), width=3)
d.rectangle([130, 176, 590, 178], fill=(60, 60, 64))
d.rectangle([130, 214, 590, 216], fill=(14, 14, 16))
# panel strip with the knob
grad_rect(bg, (100, 268, 740, 330), (72, 74, 76), (46, 48, 50))
d = ImageDraw.Draw(bg)
d.rectangle([100, 268, 740, 330], outline=(20, 20, 22), width=2)
d.ellipse([160, 276, 196, 312], fill=(190, 40, 30), outline=(40, 8, 6), width=3)
d.text((204, 288), "CARB HEAT   PUSH = COLD   PULL = HOT", fill=(200, 196, 180))
d.line([(260, 298), (700, 298)], fill=(14, 14, 16), width=6)  # slot
grit(bg, (60, 60, 780, 320), 6)
bg.save(os.path.join(W, "carb_heat_bg.png"))

# ---- cowl: same engine cowl as the compression scene
cow = Image.open(os.path.join(W, "compression_cowl.png")).convert("RGBA")
cow.save(os.path.join(W, "carb_heat_cowl.png"))


# ---- cable old / new, 460x40 transparent
def cable(path, old):
    im = Image.new("RGBA", (460, 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sheath = (70, 66, 60) if old else (24, 24, 26)
    d.line([(14, 20), (446, 20)], fill=sheath, width=9)
    d.line([(14, 17), (446, 17)], fill=tuple(min(255, c + 40) for c in sheath), width=2)
    if old:  # kinked and rusty, wire poking out
        for x in range(60, 400, 38):
            d.line([(x, 20), (x + 10, 12), (x + 20, 28), (x + 30, 20)], fill=(120, 70, 36), width=2)
        d.line([(400, 20), (428, 8)], fill=(150, 150, 150), width=2)
    d.rectangle([4, 10, 18, 30], fill=(160, 162, 168), outline=(40, 40, 44))   # knob-end ferrule
    d.rectangle([440, 10, 456, 30], fill=(160, 162, 168), outline=(40, 40, 44))  # box-end clamp
    d.ellipse([446, 16, 452, 24], fill=(60, 60, 64))
    im.save(path)


cable(os.path.join(W, "carb_heat_cable_old.png"), True)
cable(os.path.join(W, "carb_heat_cable_new.png"), False)

# ---- swivel 50x50
sw = Image.new("RGBA", (50, 50), (0, 0, 0, 0))
d = ImageDraw.Draw(sw)
d.ellipse([4, 4, 46, 46], fill=(176, 148, 70), outline=(60, 44, 14), width=3)
d.ellipse([16, 16, 34, 34], fill=(110, 90, 40), outline=(60, 44, 14), width=2)
d.polygon([(25, 12), (31, 25), (25, 38), (19, 25)], fill=(200, 176, 100))
sw.save(os.path.join(W, "carb_heat_swivel.png"))

# ---- travel strip 520x40: the knob's path with end ticks
tr = Image.new("RGBA", (520, 40), (0, 0, 0, 0))
d = ImageDraw.Draw(tr)
d.rounded_rectangle([0, 14, 519, 26], 6, fill=(20, 24, 20, 120), outline=(120, 200, 120, 160), width=2)
for x in (4, 260, 515):
    d.line([(x, 6), (x, 34)], fill=(160, 220, 160, 200), width=3)
tr.save(os.path.join(W, "carb_heat_travel.png"))
print("carb_heat art written")
