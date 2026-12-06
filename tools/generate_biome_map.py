#!/usr/bin/env python3
"""Top-down biome and height map for the 400 m x 400 m airfield valley (deterministic; numpy + Pillow only).

Writes, all at 512 x 512 (1 px = 0.78125 m, pixel centre = world x, z with the field origin in the middle):
  data/biome_map.png          class colours, the file the game reads as the biome:
                                #000000 exclusion (strip, shoulders, Cub circle, hangar pad, approach funnels)
                                #C8A97E gravel/dirt access road   #E5C158 open rolling meadow
                                #2D6A4F mixed deciduous woodland  #1B3B2B back-ridge evergreen forest and crags
  data/biome_data.png         R,G = ground height in cm (R*256+G), B = metres to the nearest meadow/woodland boundary x10,
                              A = how far a tall thing may stand here, 0 (never) .. 255 (anywhere): the feathered approach flanks
  data/biome_road.json        the access road centre line, metres [[x, z], ...], for the fence posts and poles
  logs/landscape/biome_preview.png   the colour map, hill-shaded, with the airfield marked (for people)

Layout is the game's real one (scripts/main.gd): strip along X at z = 20, Cub parked at (0, PARK_Z = -4), hangar at (-16, -14), the
service area x -26..20, z -24..15. The strip's ends in this game are +/-X, so the approach funnels are the strip's extended centre line along X: a
central glidepath (|z - 20| <= 14) that is always clear, with feathered flanks (the tree allowance in biome_data's alpha channel).
Run:  python3 tools/generate_biome_map.py        (prints one summary line; --quiet is the default)"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = 512
HALF = 200.0
PX = 2 * HALF / N
SEED = 20261206
COL = {"excl": (0, 0, 0), "road": (0xC8, 0xA9, 0x7E), "meadow": (0xE5, 0xC1, 0x58), "wood": (0x2D, 0x6A, 0x4F), "ridge": (0x1B, 0x3B, 0x2B)}
FLAT = (130.0, 32.0)  # terrain.gd FLAT: half-extents of the dead-flat pad
PARK_Z = -4.0         # main.gd PARK_Z: the Cub's parking spot (x = 0), 14 m walk-around circle clear of the runway outline (z = 11)
GLIDE = 14.0          # half-width of the always-clear central glidepath past the strip's ends


def grid():
    c = (np.arange(N) + 0.5) * PX - HALF
    return np.meshgrid(c, c)  # X varies along columns, Z along rows


def smooth(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def noise(rng, scale_m):
    """Smooth random field in 0..1 whose features are about scale_m wide (FFT low-pass of white noise)."""
    f = np.fft.fft2(rng.standard_normal((N, N)))
    k = np.fft.fftfreq(N, d=PX)
    kk = np.hypot(*np.meshgrid(k, k))
    f *= np.exp(-(kk * scale_m) ** 2 * 2.2)
    a = np.real(np.fft.ifft2(f))
    a = (a - a.min()) / (a.max() - a.min())
    return a


def edt(mask):
    """Distance in metres from every pixel to the nearest True pixel (two-pass chamfer; good to a few percent)."""
    big = 1e6
    d = np.where(mask, 0.0, big)
    idx = np.arange(N, dtype=float)
    for rows, step in ((range(N), -1), (range(N - 1, -1, -1), 1)):
        for i in rows:
            if 0 <= i + step < N:
                p = d[i + step]
                cand = np.minimum(p + 1, np.minimum(np.r_[p[1:], big] + 1.414, np.r_[big, p[:-1]] + 1.414))
                d[i] = np.minimum(d[i], cand)
            d[i] = np.minimum(d[i], np.minimum.accumulate(d[i] - idx) + idx)
            d[i] = np.minimum(d[i], (np.minimum.accumulate((d[i] + idx)[::-1])[::-1]) - idx)
    return d * PX


def road_path():
    """The access road: a winding centre line from the valley's south-west edge to the hangar apron."""
    ctl = np.array([(-199, -170), (-152, -128), (-112, -100), (-80, -78), (-58, -60), (-44, -41), (-35, -26), (-29.5, -16.5)], float)  # ends at the hangar pad's west edge
    t = np.linspace(0, 1, 400)
    seg = t * (len(ctl) - 1)
    i = np.clip(seg.astype(int), 0, len(ctl) - 2)
    u = (seg - i)[:, None]
    p0, p1, p2, p3 = (ctl[np.clip(i + o, 0, len(ctl) - 1)] for o in (-1, 0, 1, 2))
    pts = 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)
    d = np.gradient(pts, axis=0)
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
    wig = 5.5 * np.sin(t * 15.0) * (1 - smooth(t, 0.72, 0.95))
    return pts + nrm * wig[:, None]


def main():
    rng = np.random.default_rng(SEED)
    X, Z = grid()
    big_n = noise(rng, 70.0)   # rolling hills
    mid_n = noise(rng, 30.0)
    fine_n = noise(rng, 9.0)
    edge_n = noise(rng, 55.0)
    crag_n = noise(rng, 26.0)
    ridge_n = noise(rng, 170.0)  # the outer hills: long smooth swells, not bumpy cells

    # --- exclusion: strip + shoulders (1.8 m gravel past the 12 m runway), Cub circle, hangar pad, service area, approach funnels
    ex = (np.abs(Z - 20) <= 9.0) & (np.abs(X) <= 90)
    ex |= np.hypot(X - 0.0, Z - PARK_Z) <= 16.0
    ex |= (np.abs(X + 16) <= 9.0) & (np.abs(Z + 14) <= 10.0)
    ex |= (X >= -26) & (X <= 20) & (Z >= -24) & (Z <= 15)
    glide_half = GLIDE + 5.0 * noise(rng, 14.0)   # always at least the glidepath wide; the border wanders instead of ruling a straight line
    ex |= (np.abs(Z - 20) <= glide_half) & (np.abs(X) >= 80)
    d_ex = edt(ex)

    # --- valley zoning: an irregular bowl; meadow in the middle, woodland around it, evergreen ridge outside
    warp_x = (noise(rng, 110.0) - 0.5) * 120.0   # push the zone borders about: coves of meadow reach into the trees, peninsulas of forest into the meadow
    warp_z = (noise(rng, 110.0) - 0.5) * 120.0
    lobes = noise(rng, 85.0)
    ang = np.arctan2(Z - 5.0, X)
    e = np.hypot((X + warp_x) / 235.0, (Z + warp_z - 5.0) / 205.0) + (lobes - 0.5) * 0.30 + 0.05 * np.sin(4 * ang + 6.0 * edge_n)
    cls = np.full((N, N), 2, np.uint8)       # 2 meadow, 3 woodland, 4 ridge, 1 road, 0 exclusion
    cls[e >= 0.55] = 3
    cls[e >= 0.84] = 4

    # --- height (m)
    h_meadow = 1.0 + 3.5 * big_n
    h_wood = 3.0 + 11.0 * np.clip(0.55 * smooth(e, 0.5, 0.9) + 0.45 * mid_n, 0, 1)
    ridge_t = smooth(e, 0.8, 1.2)
    h_ridge = 12.0 + 23.0 * np.clip(0.55 * ridge_t + 0.45 * ridge_n, 0, 1) + 6.0 * (1 - np.abs(2 * crag_n - 1)) ** 4 * smooth(e, 0.86, 1.0)
    h = np.where(e < 0.55, h_meadow, h_wood)
    h = h_meadow * (1 - smooth(e, 0.46, 0.62)) + h_wood * smooth(e, 0.46, 0.62)
    h = h * (1 - smooth(e, 0.76, 0.9)) + h_ridge * smooth(e, 0.76, 0.9)
    h += (fine_n - 0.5) * 0.5
    # flat pad (same shape terrain.gd uses), growing out over 45 m
    out = np.hypot(np.maximum(np.abs(X) - FLAT[0], 0), np.maximum(np.abs(Z) - FLAT[1], 0))
    h *= smooth(out, 0.0, 45.0)
    # approach funnels stay low: the ground may rise no faster than 1 in 12 past the strip's ends
    w_f = (1 - smooth(np.abs(Z - 20), GLIDE + 6.0, 70.0)) * smooth(np.abs(X), 76.0, 90.0)
    h = h * (1 - w_f) + np.minimum(h, 0.4 + (np.abs(X) - 80) / 12.0) * w_f
    h = np.where(ex, np.minimum(h, 0.0 + np.where(np.abs(X) >= 80, (np.abs(X) - 80) / 40.0, 0.0)), h)

    # --- road: a cleared corridor with 0..0.4 m grade, then painted as class road
    pts = road_path()
    rmask = np.zeros((N, N), bool)
    ci = np.clip(((pts[:, 0] + HALF) / PX).astype(int), 0, N - 1)
    ri = np.clip(((pts[:, 1] + HALF) / PX).astype(int), 0, N - 1)
    rmask[ri, ci] = True
    ri2 = int((-15.5 + HALF) / PX)
    ci2 = int((-33.0 + HALF) / PX)
    rmask |= (np.hypot(X + 33.0, Z + 15.5) <= 6.0)  # the turnaround at the pad's edge
    d_road = edt(rmask)
    corridor = smooth(d_road, 3.0, 17.0)
    h = h * corridor + (1 - corridor) * (0.4 * mid_n)
    h = np.where(ex, h, h)
    cls[((d_road <= 2.6) | (np.hypot(X + 33.0, Z + 15.5) <= 6.0)) & ~ex] = 1
    cls[ex] = 0

    # --- distance to the meadow/woodland boundary, for the edge feathering
    m_mask = cls == 2
    w_mask = (cls == 3) | (cls == 4)
    edge = np.where(m_mask, edt(w_mask), np.where(w_mask, edt(m_mask), 0.0))

    cm = np.clip(np.round(h * 100), 0, 65535).astype(np.uint16)
    data = np.zeros((N, N, 4), np.uint8)
    data[..., 0] = cm >> 8
    data[..., 1] = cm & 255
    data[..., 2] = np.clip(np.round(edge * 10), 0, 255)
    # tall things: never in the central glidepath, thinning out over the flanks (x past the strip's ends), anywhere else
    allow = 1.0 - (1 - smooth(np.abs(Z - 20), GLIDE, GLIDE + 24.0)) * smooth(np.abs(X), 70.0, 84.0)
    data[..., 3] = np.round(255 * allow)
    img = np.zeros((N, N, 3), np.uint8)
    for k, v in enumerate(("excl", "road", "meadow", "wood", "ridge")):
        img[cls == k] = COL[v]
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "logs", "landscape"), exist_ok=True)
    Image.fromarray(img).save(os.path.join(ROOT, "data", "biome_map.png"))
    Image.fromarray(data).save(os.path.join(ROOT, "data", "biome_data.png"))
    with open(os.path.join(ROOT, "data", "biome_road.json"), "w") as f:
        json.dump([[round(float(x), 2), round(float(z), 2)] for x, z in pts[::4]], f)

    # --- preview: hill-shaded colours, the airfield drawn on top
    gz, gx = np.gradient(h, PX)
    shade = np.clip(0.75 + 0.9 * (-gx * 0.6 - gz * 0.8) / np.sqrt(1 + gx ** 2 + gz ** 2), 0.35, 1.2)
    prev = Image.fromarray(np.clip(img * shade[..., None] * 0.85 + 30, 0, 255).astype(np.uint8)).resize((1024, 1024), Image.NEAREST)
    dr = ImageDraw.Draw(prev)
    s = 1024 / (2 * HALF)
    def P(x, z):
        return ((x + HALF) * s, (z + HALF) * s)
    dr.rectangle([*P(-90, 11), *P(90, 29)], outline=(255, 255, 255), width=2)
    dr.ellipse([*P(-14, PARK_Z - 14), *P(14, PARK_Z + 14)], outline=(255, 80, 80), width=2)
    dr.rectangle([*P(-25, -24), *P(-7, -4)], outline=(80, 200, 255), width=2)
    dr.line([P(*p) for p in pts], fill=(255, 255, 255), width=1)
    for i, t in enumerate(("0 exclusion (strip, Cub circle, hangar pad, central glidepath)", "1 gravel road", "2 meadow", "3 deciduous woodland", "4 evergreen ridge")):
        dr.rectangle([8, 8 + i * 18, 22, 22 + i * 18], fill=tuple(int(c) for c in img[0, 0]) if False else list(COL.values())[i], outline=(255, 255, 255))
        dr.text((28, 9 + i * 18), t, fill=(255, 255, 255))
    prev.save(os.path.join(ROOT, "logs", "landscape", "biome_preview.png"))
    share = {k: float((cls == i).mean()) for i, k in enumerate(("excl", "road", "meadow", "wood", "ridge"))}
    print("biome map: %dx%d, heights %.1f..%.1f m, %s, wrote data/biome_map.png data/biome_data.png and the preview" % (
        N, N, h.min(), h.max(), " ".join("%s %.0f%%" % (k, 100 * v) for k, v in share.items())))
    # slope stats (what the placement uses): share of ground over 15 and 28 degrees
    sl = np.degrees(np.arctan(np.hypot(gx, gz)))
    print("slope: >15 deg %.1f%%, >28 deg %.1f%% of the valley" % (100 * (sl > 15).mean(), 100 * (sl > 28).mean()))


if __name__ == "__main__":
    main()
