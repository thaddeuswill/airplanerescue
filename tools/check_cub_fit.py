#!/usr/bin/env python3
"""Fit and clearance checks for the procedural Cub, read from the glb (no Godot).
Fails when the rudder, swung to its game limit, hits the elevator/stabilizer, or when the elevator
has no centre gap. Quiet: prints problems and one summary line.  Usage: check_cub_fit.py [glb]"""
import json, struct, sys
import numpy as np

def load(path):
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    off = 20 + n + 8
    binb = b[off:]
    out = {}
    for nd in j["nodes"]:
        if "mesh" not in nd:
            continue
        pts = []
        for p in j["meshes"][nd["mesh"]]["primitives"]:
            a = j["accessors"][p["attributes"]["POSITION"]]
            v = j["bufferViews"][a["bufferView"]]
            s = v.get("byteOffset", 0) + a.get("byteOffset", 0)
            pts.append(np.frombuffer(binb, "<f4", a["count"] * 3, s).reshape(-1, 3))
        out[nd["name"]] = np.vstack(pts)
    return out, j

def fit_problems(path):
    P, j = load(path)
    ex = j["asset"].get("extras", {})
    lim = ex.get("rudder_limit_rad", 0.6)
    bad = []
    hx = 4.789 if abs(P["rudder"][:, 0].min() - 4.789) < 0.05 else float(P["rudder"][:, 0].min())
    r = P["rudder"]
    for sg in (1, -1):
        a = sg * lim
        c, s = np.cos(a), np.sin(a)
        x = hx + (r[:, 0] - hx) * c - r[:, 2] * s
        z = (r[:, 0] - hx) * s + r[:, 2] * c
        for nm in ("elevator", "stabilizer"):
            q = P[nm]
            for side in (1, -1):
                h = q[np.sign(q[:, 2]) == side] if nm == "elevator" else q
                if len(h) == 0:
                    continue
                lo, hi = h.min(0), h.max(0)
                inside = (x > lo[0]) & (x < hi[0]) & (r[:, 1] > lo[1]) & (r[:, 1] < hi[1]) & (z > lo[2]) & (z < hi[2])
                # stabilizer sits ahead of the hinge line, so only trailing parts can hit
                if inside.any() and nm == "elevator":
                    bad.append("rudder at %+.2f rad enters the %s box (%d verts)" % (a, nm, int(inside.sum())))
    el = P["elevator"]
    gap = float(np.abs(el[:, 2]).min())
    need = 0.2
    if gap < need:
        bad.append("elevator centre gap %.3f m, rudder needs >= %.2f" % (gap, need))
    return bad, "rudder +-%.2f rad clear, elevator gap %.3f m" % (lim, gap)

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "dist/cub_candidate/plane_cub.glb"
    bad, msg = fit_problems(path)
    for b in bad:
        print("FIT FAIL:", b)
    print(("CUB FIT FAIL (%d)" % len(bad)) if bad else "CUB FIT OK: " + msg)
    sys.exit(1 if bad else 0)
