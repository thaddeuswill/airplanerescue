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
Every location (city) gets its own valley: data/biome/<slug>_map.png, _data.png and <slug>.json (region, density factors and the road centre
line), plus logs/landscape/<slug>_biome_preview.png. The 14 m Cub circle, the strip, the hangar pad and the central glidepath are the same on
every one (the game's layout is fixed); what changes is the silhouette: the bowl's shape and tilt, how tall the ridge gets (12-40 m), how wiggly
the zone borders are, where the access road comes in from, and how many rocks and trees the scatter may place.
Run:  python3 tools/generate_biome_map.py --all            (every city; one summary line each)
      python3 tools/generate_biome_map.py --scene Seattle   (one city; --scene Billings reproduces the signed-off valley)"""
import json
import os
import sys
import zlib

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


# Scene table. A scene lists only what differs from DEFAULTS (= Billings, signed off 2026-12-06). Heights and densities are art, not manual
# values. region: plains, forest, desert, snow (what the three vegetation classes mean: see CLASS_NAMES).
DEFAULTS = dict(region="plains", seed=SEED, rx=235.0, rz=205.0, cz=5.0, tilt=0.0, lobe=0.30, meadow_e=0.55, wood_e=0.84, warp=120.0,
                ridge_max=35.0, ridge_wave=170.0, crag=6.0, terrace=0, rocks=1.0, trees=1.0, road_from=None, road_bend=5.5, glades=0.0)
SCENES = {
    "Billings": {},
    "Wichita": dict(rx=275.0, rz=235.0, ridge_max=20.0, lobe=0.22, road_from=(-199, -60), rocks=0.5),
    "Omaha": dict(rx=255.0, rz=225.0, ridge_max=16.0, meadow_e=0.62, road_from=(-150, -199), trees=0.8, rocks=0.4),
    "Dallas": dict(rx=240.0, rz=215.0, ridge_max=24.0, tilt=0.25, road_from=(-199, -110), rocks=0.7, trees=0.7),
    "Chicago": dict(rx=250.0, rz=210.0, ridge_max=14.0, lobe=0.34, road_from=(-90, -199), trees=1.1, rocks=0.3),
    "Miami": dict(rx=290.0, rz=250.0, ridge_max=12.0, lobe=0.18, meadow_e=0.66, road_from=(-199, -30), trees=0.6, rocks=0.2),
    "New York": dict(rx=205.0, rz=185.0, ridge_max=30.0, tilt=-0.3, lobe=0.36, road_bend=8.0, trees=1.2, rocks=1.1),
    "Seattle": dict(region="forest", glades=1.5, rx=215.0, rz=190.0, ridge_max=40.0, meadow_e=0.49, wood_e=0.81, lobe=0.34, trees=1.1, road_from=(-199, -140)),
    "Portland": dict(region="forest", glades=1.5, rx=225.0, rz=200.0, ridge_max=36.0, tilt=0.35, meadow_e=0.52, wood_e=0.83, road_from=(-120, -199)),
    "Atlanta": dict(region="forest", glades=1.5, rx=230.0, rz=205.0, ridge_max=28.0, tilt=-0.25, lobe=0.38, meadow_e=0.55, wood_e=0.87, road_from=(-199, -80), rocks=0.6),
    "Nashville": dict(region="forest", glades=1.5, rx=220.0, rz=215.0, ridge_max=26.0, warp=150.0, meadow_e=0.57, wood_e=0.87, road_bend=7.5, road_from=(-170, -199)),
    "Bangor": dict(region="forest", glades=1.5, rx=210.0, rz=195.0, ridge_max=34.0, tilt=0.15, meadow_e=0.51, wood_e=0.85, rocks=1.4, road_from=(-199, -190)),
    "Los Angeles": dict(region="desert", rx=250.0, rz=225.0, ridge_max=30.0, terrace=3, crag=8.0, rocks=1.6, trees=0.8, road_from=(-199, -50), meadow_e=0.62),
    "Phoenix": dict(region="desert", rx=270.0, rz=230.0, ridge_max=24.0, terrace=4, rocks=1.3, trees=1.0, road_from=(-140, -199), meadow_e=0.66, tilt=0.2),
    "Las Vegas": dict(region="desert", rx=225.0, rz=200.0, ridge_max=38.0, terrace=3, crag=9.0, rocks=1.8, trees=0.6, road_from=(-199, -150), meadow_e=0.58),
    "Albuquerque": dict(region="desert", rx=240.0, rz=215.0, ridge_max=32.0, terrace=5, rocks=1.4, trees=0.9, road_from=(-80, -199), tilt=-0.2, meadow_e=0.6),
    "Denver": dict(region="snow", glades=0.6, rx=225.0, rz=200.0, ridge_max=40.0, crag=9.0, rocks=1.5, trees=0.9, road_from=(-199, -100)),
    "Salt Lake City": dict(region="snow", glades=0.6, rx=215.0, rz=195.0, ridge_max=36.0, tilt=0.3, crag=8.0, rocks=1.3, road_from=(-110, -199)),
    "Fargo": dict(region="snow", rx=280.0, rz=240.0, ridge_max=14.0, lobe=0.2, meadow_e=0.64, rocks=0.3, trees=0.7, road_from=(-199, -40)),
    "Minneapolis": dict(region="snow", glades=0.6, rx=245.0, rz=215.0, ridge_max=20.0, tilt=-0.2, lobe=0.3, rocks=0.6, trees=1.0, road_from=(-160, -199)),
}
CLASS_NAMES = {
    "plains": ("meadow", "deciduous woodland", "evergreen ridge"),
    "forest": ("clearing", "mixed forest", "dense pine ridge"),
    "desert": ("sand flats", "cactus and scrub", "mesa and rock"),
    "snow": ("snowfield", "snow pine groves", "rock and pine ridge"),
}


IMPORT = """[remap]

importer="texture"
type="CompressedTexture2D"

[deps]

source_file="%s"

[params]

compress/mode=0
compress/high_quality=false
compress/lossy_quality=0.7
compress/uastc_level=0
compress/rdo_quality_loss=0.0
compress/hdr_compression=1
compress/normal_map=0
compress/channel_pack=0
mipmaps/generate=false
mipmaps/limit=-1
roughness/mode=0
roughness/src_normal=""
process/channel_remap/red=0
process/channel_remap/green=1
process/channel_remap/blue=2
process/channel_remap/alpha=3
process/fix_alpha_border=true
process/premult_alpha=false
process/normal_map_invert_y=false
process/hdr_as_srgb=false
process/hdr_clamp_exposure=false
process/size_limit=0
detect_3d/compress_to=0
"""


def slug(name):
    return name.lower().replace(" ", "_")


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


def road_path(cfg, rng_road):
    """The access road: a winding centre line from the valley's edge to the hangar pad's west edge (-29.5, -16.5)."""
    if cfg["road_from"] is None:  # Billings, as signed off
        ctl = np.array([(-199, -170), (-152, -128), (-112, -100), (-80, -78), (-58, -60), (-44, -41), (-35, -26), (-29.5, -16.5)], float)
    else:
        a = np.array(cfg["road_from"], float)
        anchor = np.array((-58.0, -60.0))
        d = anchor - a
        nrm = np.array((-d[1], d[0])) / (np.linalg.norm(d) + 1e-9)
        mids = [a + d * t + nrm * rng_road.uniform(-28, 28) for t in (0.3, 0.6, 0.82)]
        ctl = np.array([a] + mids + [anchor, (-44, -41), (-35, -26), (-29.5, -16.5)], float)
    t = np.linspace(0, 1, 400)
    seg = t * (len(ctl) - 1)
    i = np.clip(seg.astype(int), 0, len(ctl) - 2)
    u = (seg - i)[:, None]
    p0, p1, p2, p3 = (ctl[np.clip(i + o, 0, len(ctl) - 1)] for o in (-1, 0, 1, 2))
    pts = 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)
    d = np.gradient(pts, axis=0)
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
    wig = cfg["road_bend"] * np.sin(t * 15.0) * (1 - smooth(t, 0.72, 0.95))
    return pts + nrm * wig[:, None]


def build(name, cfg):
    rng = np.random.default_rng(cfg["seed"])
    rng_road = np.random.default_rng(cfg["seed"] + 1)  # a separate stream: the road never shifts the rest of a valley
    X, Z = grid()
    big_n = noise(rng, 70.0)   # rolling hills
    mid_n = noise(rng, 30.0)
    fine_n = noise(rng, 9.0)
    edge_n = noise(rng, 55.0)
    crag_n = noise(rng, 26.0)
    ridge_n = noise(rng, cfg["ridge_wave"])  # the outer hills: long smooth swells, not bumpy cells

    # --- exclusion: strip + shoulders (1.8 m gravel past the 12 m runway), Cub circle, hangar pad, service area, approach funnels
    ex = (np.abs(Z - 20) <= 9.0) & (np.abs(X) <= 90)
    ex |= np.hypot(X - 0.0, Z - PARK_Z) <= 16.0
    ex |= (np.abs(X + 16) <= 9.0) & (np.abs(Z + 14) <= 10.0)
    ex |= (X >= -26) & (X <= 20) & (Z >= -24) & (Z <= 15)
    glide_half = GLIDE + 5.0 * noise(rng, 14.0)   # always at least the glidepath wide; the border wanders instead of ruling a straight line
    ex |= (np.abs(Z - 20) <= glide_half) & (np.abs(X) >= 80)
    d_ex = edt(ex)

    # --- valley zoning: an irregular bowl; meadow in the middle, woodland around it, evergreen ridge outside
    warp_x = (noise(rng, 110.0) - 0.5) * cfg["warp"]   # push the zone borders about: coves of meadow reach into the trees, peninsulas of forest into the meadow
    warp_z = (noise(rng, 110.0) - 0.5) * cfg["warp"]
    lobes = noise(rng, 85.0)
    ang = np.arctan2(Z - cfg["cz"], X)
    tc, ts = np.cos(cfg["tilt"]), np.sin(cfg["tilt"])
    Xr = (X + warp_x) * tc - (Z + warp_z - cfg["cz"]) * ts   # the bowl may be turned a little: another silhouette, same layout
    Zr = (X + warp_x) * ts + (Z + warp_z - cfg["cz"]) * tc
    e = np.hypot(Xr / cfg["rx"], Zr / cfg["rz"]) + (lobes - 0.5) * cfg["lobe"] + 0.05 * np.sin(4 * ang + 6.0 * edge_n)
    cls = np.full((N, N), 2, np.uint8)       # 2 meadow, 3 woodland, 4 ridge, 1 road, 0 exclusion
    cls[e >= cfg["meadow_e"]] = 3
    cls[e >= cfg["wood_e"]] = 4
    glade_w = np.zeros((N, N))
    if cfg["glades"] > 0:  # clearings inside the woods: irregular meadow breaks 20-50 m across, so the forest is not one solid canopy
        gn = noise(rng, 38.0)
        glade_w = smooth(gn, 0.66 - 0.05 * cfg["glades"], 0.74 - 0.05 * cfg["glades"]) * smooth(e, cfg["meadow_e"] - 0.05, cfg["meadow_e"] + 0.05) * (1 - smooth(e, cfg["wood_e"] + 0.08, cfg["wood_e"] + 0.16))
        cls[glade_w > 0.5] = 2

    # --- height (m)
    h_meadow = 1.0 + 3.5 * big_n
    h_wood = 3.0 + 11.0 * np.clip(0.55 * smooth(e, 0.5, 0.9) + 0.45 * mid_n, 0, 1)
    ridge_t = smooth(e, 0.8, 1.2)
    h_ridge = 12.0 + (cfg["ridge_max"] - 12.0) * np.clip(0.55 * ridge_t + 0.45 * ridge_n, 0, 1) + cfg["crag"] * (1 - np.abs(2 * crag_n - 1)) ** 4 * smooth(e, 0.86, 1.0)
    if cfg["terrace"]:  # mesas: flat-topped steps with steep risers
        k = float(cfg["terrace"])
        q = (h_ridge - 12.0) / max(cfg["ridge_max"] - 12.0, 1.0) * k
        h_ridge = 12.0 + (np.floor(q) + smooth(q - np.floor(q), 0.7, 1.0)) / k * (cfg["ridge_max"] - 12.0)
    h = np.where(e < 0.55, h_meadow, h_wood)
    h = h_meadow * (1 - smooth(e, 0.46, 0.62)) + h_wood * smooth(e, 0.46, 0.62)
    h = h * (1 - smooth(e, 0.76, 0.9)) + h_ridge * smooth(e, 0.76, 0.9)
    h = h * (1 - glade_w) + (1.0 + 3.5 * big_n) * glade_w   # a glade's floor is meadow-low
    h += (fine_n - 0.5) * 0.5
    if name != "Billings":  # no summit past 40 m (Billings was signed off at 40.1)
        h = np.where(h > 34.0, 34.0 + 6.0 * np.tanh((h - 34.0) / 6.0), h)
    # flat pad (same shape terrain.gd uses), growing out over 45 m
    out = np.hypot(np.maximum(np.abs(X) - FLAT[0], 0), np.maximum(np.abs(Z) - FLAT[1], 0))
    h *= smooth(out, 0.0, 45.0)
    # approach funnels stay low: the ground may rise no faster than 1 in 12 past the strip's ends
    w_f = (1 - smooth(np.abs(Z - 20), GLIDE + 6.0, 70.0)) * smooth(np.abs(X), 76.0, 90.0)
    h = h * (1 - w_f) + np.minimum(h, 0.4 + (np.abs(X) - 80) / 12.0) * w_f
    h = np.where(ex, np.minimum(h, 0.0 + np.where(np.abs(X) >= 80, (np.abs(X) - 80) / 40.0, 0.0)), h)

    # --- road: a cleared corridor with 0..0.4 m grade, then painted as class road
    pts = road_path(cfg, rng_road)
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
    h *= smooth(out, 0.0, 45.0)  # the road's low grade must not lift the flat pad the buildings stand on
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
    sl_ = slug(name)
    os.makedirs(os.path.join(ROOT, "data", "biome"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "logs", "landscape"), exist_ok=True)
    Image.fromarray(img).save(os.path.join(ROOT, "data", "biome", sl_ + "_map.png"))
    Image.fromarray(data).save(os.path.join(ROOT, "data", "biome", sl_ + "_data.png"))
    with open(os.path.join(ROOT, "data", "biome", sl_ + ".json"), "w") as f:
        json.dump({"scene": name, "region": cfg["region"], "rocks": cfg["rocks"], "trees": cfg["trees"],
                   "road": [[round(float(x), 2), round(float(z), 2)] for x, z in pts[::4]]}, f)
    for stem in ("_map", "_data"):  # lossless in the game: no VRAM compression (it would smear the class colours), no mipmaps
        with open(os.path.join(ROOT, "data", "biome", sl_ + stem + ".png.import"), "w") as f:
            f.write(IMPORT % ("res://data/biome/%s%s.png" % (sl_, stem)))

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
    cn = CLASS_NAMES[cfg["region"]]
    for i, t in enumerate(("0 exclusion (strip, Cub circle, hangar pad, central glidepath)", "1 gravel road", "2 " + cn[0], "3 " + cn[1], "4 " + cn[2])):
        dr.rectangle([8, 8 + i * 18, 22, 22 + i * 18], fill=tuple(int(c) for c in img[0, 0]) if False else list(COL.values())[i], outline=(255, 255, 255))
        dr.text((28, 9 + i * 18), t, fill=(255, 255, 255))
    prev.save(os.path.join(ROOT, "logs", "landscape", sl_ + "_biome_preview.png"))
    share = {k: float((cls == i).mean()) for i, k in enumerate(("excl", "road", "meadow", "wood", "ridge"))}
    sl = np.degrees(np.arctan(np.hypot(gx, gz)))
    print("%-14s %-6s heights %.1f..%.1f m, %s, slope >28 deg %.1f%%" % (name, cfg["region"], h.min(), h.max(),
          " ".join("%s %.0f%%" % (k, 100 * v) for k, v in share.items()), 100 * (sl > 28).mean()))
    return float(h.max())


def main():
    args = sys.argv[1:]
    names = list(SCENES) if "--all" in args else [a.split("=", 1)[1] if "=" in a else args[i + 1] for i, a in enumerate(args) if a.startswith("--scene")]
    if not names:
        names = ["Billings"]
    for name in names:
        cfg = dict(DEFAULTS)
        cfg.update(SCENES[name])
        if name != "Billings" and "seed" not in SCENES[name]:
            cfg["seed"] = SEED + zlib.crc32(name.encode()) % 1000003
        build(name, cfg)


if __name__ == "__main__":
    main()
