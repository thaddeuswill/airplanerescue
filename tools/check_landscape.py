#!/usr/bin/env python3
"""Landscape grounding check: loads fields in the real game and tests every placed tree, rock, fence post and tuft.
Fails when anything floats more than 5 mm above the exact terrain surface, a tree stands on the strip, its ends or the Cub's
circle, or two trees overlap. Quiet: prints failures and one summary line; full output goes to logs/check_landscape.txt.
  python3 tools/check_landscape.py [--godot PATH] [--cities Billings,Seattle]"""
import argparse, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("--godot", default=os.environ.get("GODOT", "godot"))
ap.add_argument("--cities", default="Billings,Seattle")
a = ap.parse_args()
r = subprocess.run([a.godot, "--headless", "--path", ROOT, "--", "--self-test", "--landscape-check=" + a.cities], capture_output=True, text=True, timeout=600)
os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
open(os.path.join(ROOT, "logs", "check_landscape.txt"), "w").write(r.stdout + r.stderr)
lines = [l for l in r.stdout.splitlines() if l.startswith("LANDSCAPE")]
for l in lines:
    if "problem(s)" not in l or " 0 problem(s)" not in l:
        print(l)
print(lines[-1] if lines else "LANDSCAPE-CHECK no result")
sys.exit(0 if r.returncode == 0 else 1)
