#!/usr/bin/env python3
"""Fit and clearance checks for the procedural Cub, read from the glb (no Godot).
Fails when the rudder, swung to its game limit, hits the elevator/stabilizer, or when the elevator
has no centre gap. Quiet: prints problems and one summary line.  Usage: check_cub_fit.py [glb]"""
import datetime, json, os, struct, sys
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


# (child, parent): the child must touch or sink into its parent (<= 0.5 mm gap). Documented in docs/CUB_TRACEABILITY.md.
ATTACH = [
    ("cylinders", "crankcase"), ("cylinder_heads", "cylinders"), ("exhaust", "cylinder_heads"), ("crankcase", "engine_mount"),
    ("engine_mount", "firewall"), ("cowl_fasteners", "cowl"), ("cowl_seam", "cowl"), ("fuel_cap", "fuselage_front"),
    ("fuel_gauge_rod", "fuel_cap"), ("pitot_tube", "wing_l"), ("strut_front", "wing_l"), ("strut_rear", "wing_l"),
    ("strut_jury", "strut_front"), ("cabane", "wing_center"), ("windshield_retainer", "windshield"),
    ("rudder_hinges", "rudder"), ("rudder_hinges", "fin"), ("aileron_hinges", "aileron_l"), ("landing_gear", "axles"),
    ("gear_fairing", "landing_gear"), ("wheel_hub_l", "tyre_l"), ("wheel_cap_l", "wheel_hub_l"), ("brake_drum_l", "wheel_hub_l"),
    ("axles", "wheel_hub_l"), ("tail_wheel_fork", "tail_wheel"), ("tail_spring", "tail_wheel_fork"),
    ("tail_brace_wires", "fin"), ("tail_brace_wires", "stabilizer"), ("tail_brace_wires", "fuselage_rear"),
    ("control_cables", "rudder_pedals"), ("control_cables", "rudder_hinges"), ("cabane", "fuselage_cabin"),
    ("strut_front", "fuselage_cabin"), ("strut_rear", "fuselage_cabin"), ("strut_front", "wing_r"), ("strut_rear", "wing_r"),
    ("spark_plugs", "cylinder_heads"), ("magnetos", "crankcase"),
]

# Sockets the generator must emit (docs/CUB_TRACEABILITY.md). Surface sockets seat ~2 mm into their parent's skin.
GAME_NODES = ("tyre_l", "rudder", "antenna_elt")
REQUIRED_SOCKETS = (
    ["socket_cyl_%d" % i for i in range(1, 5)] + ["socket_exhaust_port_%d" % i for i in range(1, 5)]
    + ["socket_exhaust_collector_" + x for x in "lr"] + ["socket_exhaust_tailpipe_" + x for x in "lr"]
    + ["socket_cowl_eyebrow", "socket_fuel_cap", "socket_pitot_mount"]
    + ["socket_strut_root_" + x for x in "lr"] + ["socket_strut_wing_%s_%s" % (f, x) for f in ("front", "rear") for x in "lr"]
    + ["socket_tail_brace_fin_top_" + x for x in "lr"] + ["socket_tail_brace_post_" + x for x in "lr"]
    + ["socket_tail_brace_stab_%s_%s" % (k, x) for k in "abc" for x in "lr"]
)
SEAT_MIN, SEAT_MAX = 0.0005, 0.003   # surface sockets: 0.5 mm .. 3 mm inside the skin (generator seats 2 mm)

def _all_tris(path):
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    binb = b[20 + n + 8:]
    out = {}
    for nd in j["nodes"]:
        if "mesh" not in nd:
            continue
        tl = []
        for p in j["meshes"][nd["mesh"]]["primitives"]:
            def acc(i):
                a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]
                o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
                dt = {5126: "<f4", 5123: "<u2", 5125: "<u4"}[a["componentType"]]
                w = {"VEC3": 3, "SCALAR": 1}[a["type"]]
                return np.frombuffer(binb, dt, a["count"] * w, o).reshape(-1, w)
            pos = acc(p["attributes"]["POSITION"]).astype(float)
            idx = acc(p["indices"]).reshape(-1, 3)
            tl.append(pos[idx])
        out[nd["name"]] = np.vstack(tl)
    return out

def _pt_tri_dist(P, T):
    """Distance from each point in P (n,3) to the nearest triangle in T (m,3,3) (Ericson closest-point, vectorised over m)."""
    best = np.full(len(P), 1e9)
    A, B, C = T[:, 0], T[:, 1], T[:, 2]
    AB, AC = B - A, C - A
    d00, d01, d11 = (AB * AB).sum(1), (AB * AC).sum(1), (AC * AC).sum(1)
    den = np.where(np.abs(d00 * d11 - d01 * d01) < 1e-18, 1e-18, d00 * d11 - d01 * d01)
    for i, p in enumerate(P):
        AP = p - A
        d20, d21 = (AP * AB).sum(1), (AP * AC).sum(1)
        v = (d11 * d20 - d01 * d21) / den
        w = (d00 * d21 - d01 * d20) / den
        u = 1 - v - w
        v, w = np.clip(v, 0, 1), np.clip(w, 0, 1)
        sc = np.maximum(v + w, 1)
        v, w = v / sc, w / sc
        q = A + v[:, None] * AB + w[:, None] * AC
        best[i] = np.sqrt(((q - p) ** 2).sum(1).min())
    return best

def _inside(P, T):
    """Odd number of +Y ray crossings through the parent's triangles = the point is inside it (penetration)."""
    A, B, C = T[:, 0], T[:, 1], T[:, 2]
    res = np.zeros(len(P), bool)
    P = P + np.array([1.3e-5, 0.0, 2.1e-5])   # nudge so a ray never runs exactly along a shared triangle edge
    for i, p in enumerate(P):
        # project to XZ, barycentric test, then compare Y of the hit
        d = (B[:, 2] - C[:, 2]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (A[:, 2] - C[:, 2])
        ok = np.abs(d) > 1e-14
        dd = np.where(ok, d, 1)
        l1 = ((B[:, 2] - C[:, 2]) * (p[0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (p[2] - C[:, 2])) / dd
        l2 = ((C[:, 2] - A[:, 2]) * (p[0] - C[:, 0]) + (A[:, 0] - C[:, 0]) * (p[2] - C[:, 2])) / dd
        l3 = 1 - l1 - l2
        hit = ok & (l1 >= 0) & (l2 >= 0) & (l3 >= 0)
        y = l1 * A[:, 1] + l2 * B[:, 1] + l3 * C[:, 1]
        res[i] = int((hit & (y > p[1])).sum()) % 2 == 1
    return res

def _samples(T):
    """Triangle corners, edge midpoints and centroids: a box slicing through a panel has no corner inside it, but its faces do."""
    A, B, C = T[:, 0], T[:, 1], T[:, 2]
    pts = np.vstack([A, B, C, (A + B) / 2, (B + C) / 2, (C + A) / 2, (A + B + C) / 3])
    return np.unique(pts.round(6), axis=0)

def gap_problems(path, tol=0.0005):
    """Every attached child must touch its parent: the child's nearest vertex within `tol` of the parent surface, or sunk
    inside it. Returns (problems, worst gap in mm)."""
    T = _all_tris(path)
    bad, worst = [], 0.0
    for ch, pa in ATTACH:
        if ch not in T or pa not in T:
            bad.append("attach pair %s -> %s: node missing" % (ch, pa)); continue
        # child vertices (unique) against the parent surface; both directions, since either can be the small piece
        cv = _samples(T[ch])
        pv = _samples(T[pa])
        if len(cv) > 400:
            cv = cv[np.random.default_rng(1).choice(len(cv), 400, replace=False)]
        if len(pv) > 400:
            pv = pv[np.random.default_rng(1).choice(len(pv), 400, replace=False)]
        d1 = _pt_tri_dist(cv, T[pa]).min()
        d2 = _pt_tri_dist(pv, T[ch]).min()
        d = min(d1, d2)
        if d > tol and not _inside(cv, T[pa]).any() and not _inside(pv, T[ch]).any():
            bad.append("%s floats %.1f mm off %s" % (ch, d * 1000, pa))
        worst = max(worst, d * 1000)
    return bad, worst

def socket_report(path, tol=SEAT_MAX):
    """Returns (problems, lines). One line per socket: PASS/FAIL, parent, distance to the parent's skin in mm."""
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    T = _all_tris(path)
    names = {nd["name"]: nd for nd in j["nodes"]}
    bad, lines = [], []
    for nm in GAME_NODES:
        nd = names.get(nm)
        if nd is None or "mesh" not in nd:
            bad.append("game node %s missing" % nm)
        elif any(k in nd for k in ("translation", "rotation", "scale", "matrix")):
            bad.append("game node %s carries a transform (_hinge needs baked vertices)" % nm)
    for nm in REQUIRED_SOCKETS:
        if nm not in names:
            bad.append("socket %s missing" % nm)
    for nm, nd in names.items():
        if not nm.startswith("socket_"):
            continue
        ex = nd.get("extras", {})
        pos = np.array(nd.get("translation", [np.nan] * 3), float)
        par = ex.get("parent")
        if not np.all(np.isfinite(pos)) or par not in T:
            bad.append("%s: bad transform or parent %r" % (nm, par)); continue
        d = float(_pt_tri_dist(pos[None], T[par])[0])
        if ex.get("kind") == "surface":
            ok = SEAT_MIN <= d <= tol
            why = "" if ok else (" floats / is buried" if d > tol else " has no seat (needs ~2 mm overlap)")
        else:
            ok = d <= tol or bool(_inside(pos[None], T[par])[0])
            why = "" if ok else " anchor is outside its part"
        lines.append("%s %-34s %-16s %6.2f mm%s" % ("PASS" if ok else "FAIL", nm, par, d * 1000, why))
        if not ok:
            bad.append("%s -> %s %.1f mm:%s" % (nm, par, d * 1000, why))
    return bad, lines


def rudder_problems(path):
    """Swing the rudder to +-limit and test its outline against every elevator triangle seen from above, within the
    elevator's height band. Also reports the notch width."""
    P, j = load(path)
    lim = j["asset"].get("extras", {}).get("rudder_limit_rad", 0.6)
    bad = []
    r = P["rudder"]
    hx = float(j["asset"].get("extras", {}).get("rudder_hinge_x", r[:, 0].min()))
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

def fit_problems(path, verbose=False):
    """Everything: rudder swing vs elevator, every attach pair, every socket. Returns (problems, summary, socket lines)."""
    bad, msg = rudder_problems(path)
    gb, _ = gap_problems(path)
    sb, lines = socket_report(path)
    bad = bad + gb + sb
    msg += "; %d attach pairs, %d sockets" % (len(ATTACH), len(lines))
    os.makedirs("logs", exist_ok=True)
    open("logs/cub_fit_%s.txt" % datetime.date.today().isoformat(), "w").write("\n".join(lines + ["", msg] + bad) + "\n")
    return bad, msg, lines


if __name__ == "__main__":
    path = ([a for a in sys.argv[1:] if not a.startswith("--")] or [None])[0] or "dist/cub_candidate/plane_cub.glb"
    bad, msg, lines = fit_problems(path)
    if "--verbose" in sys.argv:
        print("\n".join(lines))
    for b in bad:
        print("FIT FAIL:", b)
    print(("CUB FIT FAIL (%d)" % len(bad)) if bad else "CUB FIT OK: " + msg)
    sys.exit(1 if bad else 0)
