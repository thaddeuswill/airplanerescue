"""Check every world model against its spec. Prints only deviations over tolerance and one summary line;
the full table goes to logs/verify_world_<date>.txt.

python3 tools/verify_world.py [id ...]     (no ids: every spec in docs/world/specs/)

A spec is docs/world/specs/<id>.json (see docs/world/README.md). Model sizes are read straight from the
.glb (no Blender): the POSITION accessor bounds through the node transforms. The game rescales every model (`main.model`),
so this checks proportions (each side against the longest sourced side), not absolute size.
"""
import json, math, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quiet import ROOT, Report

AXES = ("w", "h", "d")  # width (x), height (y), depth (z); glTF is y-up


def _mul(a, b):  # 4x4 column-major
    return [sum(a[k * 4 + r] * b[c * 4 + k] for k in range(4)) for c in range(4) for r in range(4)]


def _local(n):
    if "matrix" in n:
        return n["matrix"]
    t, q, s = n.get("translation", [0, 0, 0]), n.get("rotation", [0, 0, 0, 1]), n.get("scale", [1, 1, 1])
    x, y, z, w = q
    r = [1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w), 0,
         2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w), 0,
         2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y), 0, 0, 0, 0, 1]
    for c in range(3):
        for k in range(3):
            r[c * 4 + k] *= s[c]
    r[12], r[13], r[14] = t
    return r


def glb_size(path: str) -> list:
    """The model's bounding box size [x, y, z] in the model's own units."""
    with open(path, "rb") as f:
        data = f.read()
    n = struct.unpack_from("<I", data, 12)[0]
    g = json.loads(data[20:20 + n])
    lo, hi = [1e18] * 3, [-1e18] * 3
    ident = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]

    def walk(i, parent):
        node = g["nodes"][i]
        m = _mul(parent, _local(node))
        if "mesh" in node:
            for p in g["meshes"][node["mesh"]]["primitives"]:
                acc = g["accessors"][p["attributes"]["POSITION"]]
                for cx in (acc["min"][0], acc["max"][0]):
                    for cy in (acc["min"][1], acc["max"][1]):
                        for cz in (acc["min"][2], acc["max"][2]):
                            for a in range(3):
                                v = m[a] * cx + m[4 + a] * cy + m[8 + a] * cz + m[12 + a]
                                lo[a], hi[a] = min(lo[a], v), max(hi[a], v)
        for c in node.get("children", []):
            walk(c, m)

    for s in g["scenes"][g.get("scene", 0)]["nodes"]:
        walk(s, ident)
    return [hi[a] - lo[a] for a in range(3)]


def main() -> int:
    rep = Report("verify_world")
    want = set(sys.argv[1:])
    specs = os.path.join(ROOT, "docs", "world", "specs")
    for fn in sorted(os.listdir(specs)):
        if not fn.endswith(".json") or (want and fn[:-5] not in want):
            continue
        spec = json.load(open(os.path.join(specs, fn)))
        sid, tol = spec["id"], spec.get("tol_pct", 15)
        glb = os.path.join(ROOT, "models", sid + ".glb")
        if spec.get("greybox"):  # built from primitives in code, no model to check yet
            rep.item("%s: skipped, greybox (no model yet)" % sid)
            continue
        if not os.path.exists(glb):
            rep.fail("%s: no models/%s.glb" % (sid, sid))
            continue
        size = glb_size(glb)
        known = {k: spec["size_m"][k]["value"] for k in AXES if k in spec.get("size_m", {})}
        if len(known) < 2:  # game scales every model so its longest side is a chosen size, so only proportions can be checked
            rep.item("%s: skipped, needs two sourced dimensions to compare proportions" % sid)
            continue
        ref = max(known, key=lambda k: known[k])  # compare each side to the longest sourced one
        bad = []
        for key, want_m in known.items():
            if key == ref:
                continue
            want_r = want_m / known[ref]
            got_r = size[AXES.index(key)] / size[AXES.index(ref)]
            dev = 100.0 * (got_r - want_r) / want_r
            rep.item("%s %s/%s want %.3f got %.3f (%+.1f%%)" % (sid, key, ref, want_r, got_r, dev))
            if abs(dev) > tol:
                bad.append("%s/%s %.2f vs %.2f (%+.0f%%)" % (key, ref, got_r, want_r, dev))
        if bad:
            rep.fail("%s: %s (tol %d%%)" % (sid, "; ".join(bad), tol))
    return rep.done("verify_world")


if __name__ == "__main__":
    sys.exit(main())
