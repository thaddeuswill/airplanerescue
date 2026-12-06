#!/usr/bin/env python3
"""Golden-hour verification stills for every location: logs/landscape/<scene>/ gets the biome preview, valley overview (a), road/hangar
corner (d), runway/ramp approach (f) and tyre/ground contact (g1), plus shots.txt with the primitives drawn per view (the P4 proxy: no GPU here).
Needs xvfb (software GL), about 1-3 min per city, one Godot process per city.
  python3 tools/shoot_scenes.py [--godot PATH] [--cities Seattle,Denver] [--views a,d,f,g1]"""
import argparse, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("--godot", default=os.environ.get("GODOT", "godot"))
ap.add_argument("--cities", default="")
ap.add_argument("--views", default="a,d,f,g1")
a = ap.parse_args()
sys.path.insert(0, os.path.join(ROOT, "tools"))
from generate_biome_map import SCENES, slug
cities = [c for c in a.cities.split(",") if c] or list(SCENES)
bad = 0
for city in cities:
    d = os.path.join(ROOT, "logs", "landscape", slug(city))
    os.makedirs(d, exist_ok=True)
    env = dict(os.environ, XDG_DATA_HOME="/tmp/shoot_" + slug(city))
    r = subprocess.run(["xvfb-run", "-a", "-s", "-screen 0 1920x1080x24", a.godot, "--path", ROOT, "--rendering-driver", "opengl3", "--resolution", "1920x1080",
                        "--", "--self-test", "--landscape-shots=%s/l:%s:%s" % (d, city, a.views)], capture_output=True, text=True, timeout=900, env=env)
    prims = [l for l in r.stdout.splitlines() if l.startswith("SHOT")]
    open(os.path.join(d, "shots.txt"), "w").write("\n".join(prims) + "\n")
    shutil.copy(os.path.join(ROOT, "logs", "landscape", slug(city) + "_biome_preview.png"), os.path.join(d, "biome_preview.png"))
    n = len([f for f in os.listdir(d) if f.startswith("l_") and f.endswith(".png")])
    worst = max([int(l.split()[-1]) for l in prims] or [0])
    print("%-14s %d stills, worst %.2f M primitives" % (city, n, worst / 1e6), flush=True)
    if n < len(a.views.split(",")) or r.returncode != 0:
        bad += 1
        print("  FAILED: " + " | ".join([l for l in (r.stdout + r.stderr).splitlines() if "SCRIPT ERROR" in l][:3]))
sys.exit(1 if bad else 0)
