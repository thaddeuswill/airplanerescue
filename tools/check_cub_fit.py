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

def _tris(path):
    """Triangles (x,y,z) of one node, for the elevator planform test."""
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    binb = b[20 + n + 8:]
    for nd in j["nodes"]:
        if nd.get("name") != "elevator":
            continue
        out = []
        for p in j["meshes"][nd["mesh"]]["primitives"]:
            def acc(i):
                a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]
                o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
                dt = {5126: "<f4", 5123: "<u2", 5125: "<u4"}[a["componentType"]]
                w = {"VEC3": 3, "SCALAR": 1}[a["type"]]
                return np.frombuffer(binb, dt, a["count"] * w, o).reshape(-1, w)
            pos = acc(p["attributes"]["POSITION"]); idx = acc(p["indices"]).reshape(-1, 3)
            out.append(pos[idx])
        return np.vstack(out)
    return np.zeros((0, 3, 3))

def fit_problems(path):
    """Swing the rudder to +-limit and test its outline against every elevator triangle seen from above, within the
    elevator's height band. Also reports the notch width."""
    P, j = load(path)
    lim = j["asset"].get("extras", {}).get("rudder_limit_rad", 0.6)
    bad = []
    r = P["rudder"]
    hx = float(r[:, 0].min())
    T = _tris(path)
    ylo, yhi = T[:, :, 1].min(), T[:, :, 1].max()
    # densify the rudder: its vertices plus points along its triangle edges
    pts = [r]
    for t in np.linspace(0.05, 0.95, 19):
        pts.append(r + t * (np.roll(r, 1, 0) - r))
    R = np.vstack(pts)
    R = R[(R[:, 1] > ylo - 0.02) & (R[:, 1] < yhi + 0.02)]
    hits = 0
    A, B, C = T[:, 0, [0, 2]], T[:, 1, [0, 2]], T[:, 2, [0, 2]]
    d = (B[:, 1] - C[:, 1]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (A[:, 1] - C[:, 1])
    ok = np.abs(d) > 1e-12
    for sg in (1, -1):
        a = sg * lim
        c, s = np.cos(a), np.sin(a)
        x = hx + (R[:, 0] - hx) * c - R[:, 2] * s
        z = (R[:, 0] - hx) * s + R[:, 2] * c
        for px, pz in zip(x, z):
            l1 = ((B[:, 1] - C[:, 1]) * (px - C[:, 0]) + (C[:, 0] - B[:, 0]) * (pz - C[:, 1])) / np.where(ok, d, 1)
            l2 = ((C[:, 1] - A[:, 1]) * (px - C[:, 0]) + (A[:, 0] - C[:, 0]) * (pz - C[:, 1])) / np.where(ok, d, 1)
            if np.any(ok & (l1 > 0.02) & (l2 > 0.02) & (1 - l1 - l2 > 0.02)):
                hits += 1
    if hits:
        bad.append("rudder swung to +-%.2f rad enters the elevator planform (%d points)" % (lim, hits))
    gap = float(np.abs(P["elevator"][:, 2]).min()) if "elevator" in P else 0.0
    if gap < 0.02:
        bad.append("elevator is one piece across the centreline")
    return bad, "rudder +-%.2f rad clear of the elevator, inboard end at %.3f m" % (lim, gap)

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "dist/cub_candidate/plane_cub.glb"
    bad, msg = fit_problems(path)
    for b in bad:
        print("FIT FAIL:", b)
    print(("CUB FIT FAIL (%d)" % len(bad)) if bad else "CUB FIT OK: " + msg)
    sys.exit(1 if bad else 0)
