#!/usr/bin/env python3
"""Landscape grounding check: loads fields in the real game and tests every placed tree, rock, fence post and tuft.
Fails when anything floats more than 5 mm above the exact terrain surface, a tree stands on the strip, its ends or the Cub's
circle, or two trees overlap. Quiet: prints failures and one summary line; full output goes to logs/check_landscape.txt.
  python3 tools/check_landscape.py [--godot PATH] [--cities Billings,Seattle]"""
import argparse, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("--godot", default=os.environ.get("GODOT", "godot"))
ap.add_argument("--cities", default="all")  # all = every data/biome/<city>.json
a = ap.parse_args()
if a.cities == "all":
    import json, glob
    a.cities = ",".join(json.load(open(f))["scene"] for f in sorted(glob.glob(os.path.join(ROOT, "data", "biome", "*.json"))))
out = ""
code = 0
summary = []
for city in a.cities.split(","):  # one process per city: a field's worth of instanced meshes is a lot of memory to keep across loads
    r = subprocess.run([a.godot, "--headless", "--path", ROOT, "--", "--self-test", "--landscape-check=" + city], capture_output=True, text=True, timeout=600)
    out += r.stdout + r.stderr
    if r.returncode != 0:
        code = 1
    lines = [l for l in r.stdout.splitlines() if l.startswith("LANDSCAPE")]
    for l in r.stdout.splitlines():
        if l.startswith("VIGNETTES") and city in l:  # a vignette with no clear spot in this city
            print(l)
    for l in lines:
        if ("problem(s)" in l and " 0 problem(s)" not in l) or "rests" in l or "on the gravel" in l and " 0 on the gravel" not in l or "floating" in l or "must be clear" in l or "no ground" in l:
            print(l)
    summary.append(([l for l in lines if "problem(s)" in l] or lines)[-1] if lines else "LANDSCAPE %s no result" % city)
    if not lines:
        code = 1
os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
open(os.path.join(ROOT, "logs", "check_landscape.txt"), "w").write(out)
for l in summary:
    print(l[:230])
print("LANDSCAPE-CHECK " + ("PASS" if code == 0 else "FAIL"), len(summary), "cities")
sys.exit(code)
