#!/usr/bin/env python3
"""2D top-down maps of where every vignette stands, so a prop's spot can be named by its x, z.
Loads each city in Godot (4 at a time, headless), reads the VIGMAP lines biome_scatter.gd prints under --vignette-map, writes
logs/vignette_map/placements.json, placements.md (every city, every prop) and one map PNG per template (a representative city).
Fails (exit 1) on a hard break: the Cub's 14 m circle, the strip, a prop buried in a building, the 12 m road corridor (not for 'flat' or
'road_edge' props), or a prop the engine found no clear spot for. Touching a building is only a note.
Needs Pillow.  Usage: python3 tools/vignette_map.py [--godot PATH] [--cities Chicago,Seattle] [--reuse]
Axes as in the game: x to the right, z down the page (the strip is at the bottom, the hangar at the upper left)."""
import argparse, glob, json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "logs", "vignette_map")
REP = {"valley": "Billings", "ridge": "Denver", "farm": "Chicago", "scrub": "Las Vegas", "pine": "Seattle", "alpine": "Fargo"}
PARK_Z = -4.0
S = 10.0                      # pixels per metre
X0, X1, Z0, Z1 = -66, 66, -44, 46  # the window shown, metres
LEG = 330                     # legend width


def prop_of(cfg, name):
    for lst in cfg["sets"].values():
        for p in lst:
            if p["name"] == name:
                return p
    return None


def tall_of(p):
    t = 0.0
    for part in p["parts"]:
        t = max(t, part.get("dy", 0.0) + (part["sz"][0] if part["s"] == "glb" else part["sz"][1] if part["s"] in ("box", "cyl", "cone") else 0.0))
    return t


def seg_dist(px_, pz_, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    L = dx * dx + dz * dz
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px_ - ax) * dx + (pz_ - az) * dz) / L))
    return ((px_ - (ax + t * dx)) ** 2 + (pz_ - (az + t * dz)) ** 2) ** 0.5


def rect_gap(x, z, x0, z0, x1, z1):
    """Distance from a point to a rectangle (0 inside)."""
    return (max(x0 - x, 0, x - x1) ** 2 + max(z0 - z, 0, z - z1) ** 2) ** 0.5


BUILDINGS = [("hangar", (-22, -22, -10, -6)), ("shed", (12, -10, 16, -6)), ("truck", (-11.2, -2, -4.8, 0))]


def depth_inside(x, z, x0, z0, x1, z1):
    """How far inside a rectangle a point is (0 on or outside its edge)."""
    return max(0.0, min(x - x0, x1 - x, z - z0, z1 - z))


def violations(cfg, city, row):
    """-> (hard, notes) for one placed prop.
    hard: rules a placed prop must not break (the Cub's 14 m circle, the strip, a prop buried in a building: its centre more than its own
    radius inside, and the road corridor unless the prop is 'flat' or 'road_edge'). The tool fails on these.
    notes: informational only. A prop that touches a building (a sign on the hangar facade, a post at the shed's edge) is by design."""
    p = prop_of(cfg, row["name"])
    if p is None:
        return [], []
    r, x, z, flat, inside = p.get("r", 1.0), row["x"], row["z"], p.get("flat", False), p.get("in", False)
    hard, notes = [], []
    if ((x ** 2) + (z - PARK_Z) ** 2) ** 0.5 < 14.0 + r:
        hard.append("Cub circle")
    if abs(z - 20.0) < 10.0 + r:
        hard.append("strip")
    for name, rc in BUILDINGS:
        if inside and name == "hangar":  # a prop that belongs inside the hangar
            continue
        if depth_inside(x, z, *rc) > r:
            hard.append("buried in the " + name)
        elif rect_gap(x, z, *rc) < r:
            notes.append("touches the " + name)
    if not (flat or p.get("road_edge", False)):
        try:
            road = json.load(open(os.path.join(ROOT, "data", "biome", city.lower().replace(" ", "_") + ".json")))["road"]
            d = min(seg_dist(x, z, a[0], a[1], b[0], b[1]) for a, b in zip(road, road[1:]))
            if d < (12.0 if tall_of(p) >= 1.2 else 5.0) + r:
                hard.append("road corridor (%.0f m off)" % d)
        except (OSError, KeyError):
            pass
    return hard, notes


def unplaced(cfg, city, rows):
    """Props the city's template asks for that the engine found no clear spot for (it prints 'no clear spot' and skips them)."""
    want = [q["name"] for q in cfg["sets"]["shared"] + cfg["sets"].get(cfg["cities"].get(city, ""), [])]
    have = {r["name"] for r in rows}
    return [n for n in want if n not in have]


def run_city(godot, city):
    home = "/tmp/vigmap_" + city.replace(" ", "_")
    shutil.rmtree(home, ignore_errors=True)
    env = dict(os.environ, XDG_DATA_HOME=home, HOME=home)
    out = subprocess.run([godot, "--headless", "--path", ROOT, "--", "--self-test", "--landscape-check=" + city, "--vignette-map"],
                         env=env, capture_output=True, text=True, timeout=600).stdout
    rows = []
    for l in out.splitlines():
        if l.startswith("VIGMAP|"):
            _, c, name, x, z, _yaw = l.split("|")
            if c == city:
                rows = [r for r in rows if r["name"] != name]  # the boot field (Wichita) loads twice: keep the last
                rows.append({"name": name, "x": float(x), "z": float(z)})
    return city, rows


def collect(godot, cities):
    with ThreadPoolExecutor(4) as pool:
        return dict(pool.map(lambda c: run_city(godot, c), cities))


def draw(template, city, rows, cfg):
    from PIL import Image, ImageDraw, ImageFont
    W, H = int((X1 - X0) * S) + LEG, int((Z1 - Z0) * S)
    im = Image.new("RGB", (W, H), (232, 226, 206))
    d = ImageDraw.Draw(im, "RGBA")
    f = ImageFont.load_default(size=13)
    fb = ImageFont.load_default(size=16)

    def px(x, z):
        return ((x - X0) * S, (z - Z0) * S)

    def rect(x0, z0, x1, z1, fill, outline=None):
        a, b = px(x0, z0), px(x1, z1)
        d.rectangle([a, b], fill=fill, outline=outline)

    for gx in range(-60, X1 + 1, 10):  # grid on round metres, labelled
        d.line([px(gx, Z0), px(gx, Z1)], fill=(0, 0, 0, 28))
        d.text((px(gx, Z0)[0] + 2, 2), str(gx), fill=(60, 60, 60), font=f)
    for gz in range(-40, Z1 + 1, 10):
        d.line([px(X0, gz), px(X1, gz)], fill=(0, 0, 0, 28))
        d.text((2, px(X0, gz)[1] + 1), str(gz), fill=(60, 60, 60), font=f)
    rect(X0, 10, X1, 30, (150, 150, 156))                     # the strip (|z - 20| < 10) with its centre line
    d.line([px(X0, 20), px(X1, 20)], fill=(235, 235, 235), width=2)
    try:  # the access road and its 12 m corridor, from data/biome/<city>.json
        road = json.load(open(os.path.join(ROOT, "data", "biome", city.lower().replace(" ", "_") + ".json")))["road"]
        pts = [px(x, z) for x, z in road]
        layer = Image.new("RGBA", im.size, (0, 0, 0, 0))  # the corridor as one flat layer: circles along the road, so overlaps don't stack
        ld = ImageDraw.Draw(layer)
        dense = []
        for (ax, az), (bx, bz) in zip(road, road[1:]):
            n = max(1, int(((bx - ax) ** 2 + (bz - az) ** 2) ** 0.5 / 0.5))
            dense += [(ax + (bx - ax) * k / n, az + (bz - az) * k / n) for k in range(n)]
        for x, z in dense:
            cxp, czp = px(x, z)
            ld.ellipse([cxp - 12 * S, czp - 12 * S, cxp + 12 * S, czp + 12 * S], fill=(215, 90, 80, 255))
        layer.putalpha(layer.getchannel("A").point(lambda v: 70 if v else 0))
        im.alpha_composite(layer.convert("RGBA")) if im.mode == "RGBA" else im.paste(layer, (0, 0), layer)
        d = ImageDraw.Draw(im, "RGBA")
        d.line(pts, fill=(120, 100, 80, 255), width=int(7 * S), joint="curve")
    except (OSError, KeyError):
        pass
    cx, cy = px(0, PARK_Z)
    d.ellipse([cx - 14 * S, cy - 14 * S, cx + 14 * S, cy + 14 * S], outline=(40, 120, 200), width=3)  # the Cub's 14 m circle
    rect(-4, PARK_Z - 1, 4, PARK_Z + 1, (240, 200, 40), (90, 70, 0))
    d.text((cx - 12, cy - 8), "Cub", fill=(0, 0, 0), font=f)
    rect(-22, -22, -10, -6, (120, 150, 165), (40, 60, 70))
    d.text(px(-21.5, -21.5), "hangar", fill=(0, 0, 0), font=f)
    rect(12, -10, 16, -6, (170, 110, 80), (70, 40, 20))
    d.text(px(10, -11.5), "shed", fill=(0, 0, 0), font=f)
    rect(-11.2, -2, -4.8, 0, (200, 60, 50), (80, 20, 20))
    d.text(px(-11, 0.2), "truck", fill=(0, 0, 0), font=f)
    d.ellipse([px(8.6, 3.6), px(9.4, 4.4)], fill=(60, 60, 60))
    d.text(px(9.8, 3.2), "sign", fill=(0, 0, 0), font=f)
    d.ellipse([px(31.6, 29.6), px(32.4, 30.4)], fill=(220, 80, 40))
    d.text(px(32.8, 29.2), "windsock", fill=(0, 0, 0), font=f)
    shared = {p["name"] for p in cfg["sets"]["shared"]}
    ly = 14
    d.text((int((X1 - X0) * S) + 12, ly), "%s template  -  %s" % (template, city), fill=(0, 0, 0), font=fb)
    ly += 26
    for i, r in enumerate(rows, 1):
        x, y = px(r["x"], r["z"])
        col = (40, 140, 70) if r["name"] in shared else (220, 110, 30)
        bad, _notes = violations(cfg, city, r)
        if bad:
            d.ellipse([x - 17, y - 17, x + 17, y + 17], outline=(220, 0, 0), width=4)
        d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=col + (235,), outline=(0, 0, 0))
        d.text((x - (4 if i < 10 else 8), y - 8), str(i), fill=(255, 255, 255), font=f)
        d.text((int((X1 - X0) * S) + 12, ly), "%2d  %s  (%.1f, %.1f)%s" % (i, r["name"], r["x"], r["z"], "  !" if bad else ""), fill=(200, 0, 0) if bad else col, font=f)
        ly += 20
        if bad:
            d.text((int((X1 - X0) * S) + 40, ly - 3), "breaks: " + ", ".join(bad), fill=(200, 0, 0), font=f)
            ly += 17
    ly += 12
    for t in ["blue circle: the Cub's 14 m walk-around", "grey band: the strip (z 10 to 30)",
              "pink band: 12 m road corridor", "green = shared kit, orange = this template", "red ring + ! = breaks a hard rule (listed)", "grid: metres; x right, z down"]:
        d.text((int((X1 - X0) * S) + 12, ly), t, fill=(70, 70, 70), font=f)
        ly += 18
    path = os.path.join(OUT, "map_%s_%s.png" % (template, city.replace(" ", "")))
    im.save(path)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--godot", default=os.environ.get("GODOT") or shutil.which("godot"))
    ap.add_argument("--cities", default="all")
    ap.add_argument("--reuse", action="store_true", help="redraw from the saved placements.json")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    cfg = json.load(open(os.path.join(ROOT, "data", "vignettes.json")))
    jp = os.path.join(OUT, "placements.json")
    if a.reuse and os.path.exists(jp):
        data = json.load(open(jp))
    else:
        cities = list(cfg["cities"]) if a.cities == "all" else a.cities.split(",")
        data = collect(a.godot, cities)
        json.dump(data, open(jp, "w"), indent=1)
    allbad, allnotes, allmissing = [], [], []
    with open(os.path.join(OUT, "placements.md"), "w") as f:
        for city in sorted(data):
            f.write("## %s (%s)\n\n| # | prop | x | z | breaks | notes |\n|---|---|---|---|---|---|\n" % (city, cfg["cities"].get(city, "?")))
            for i, r in enumerate(data[city], 1):
                bad, notes = violations(cfg, city, r)
                allbad.extend((city, r["name"], b) for b in bad)
                allnotes.extend((city, r["name"], n) for n in notes)
                f.write("| %d | %s | %.1f | %.1f | %s | %s |\n" % (i, r["name"], r["x"], r["z"], ", ".join(bad), ", ".join(notes)))
            gone = unplaced(cfg, city, data[city])
            allmissing.extend((city, n) for n in gone)
            if gone:
                f.write("\nNOT PLACED: %s\n" % ", ".join(gone))
            f.write("\n")
    for tpl, city in REP.items():
        if city in data:
            print(draw(tpl, city, data[city], cfg))
    missing = [c for c in cfg["cities"] if c in data and not data[c]]
    for c, n, b in allbad:
        print("BREAKS %s %s: %s" % (c, n, b))
    for c, n in allmissing:
        print("NOT PLACED %s %s" % (c, n))
    print("vignette_map: %d cities, %d hard break(s), %d not placed, %d note(s) (touching a building, informational; see logs/vignette_map/placements.md), %d without placements %s"
          % (len(data), len(allbad), len(allmissing), len(allnotes), len(missing), missing))
    return 1 if (allbad or allmissing or missing) else 0


if __name__ == "__main__":
    sys.exit(main())
