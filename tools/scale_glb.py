#!/usr/bin/env python3
"""Bakes a non-uniform scale into a .glb's vertices (positions, and normals by the inverse transpose), so a model
reaches real-world proportions without a scaled node (Godot's physics rejects non-uniform node scale).
Usage: scale_glb.py model.glb sx sy sz     Rewrites in place; prints the new size. Quiet."""
import json, struct, sys
import numpy as np


def main(path, sx, sy, sz):
    b = bytearray(open(path, "rb").read())
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(bytes(b[20:20 + n]))
    off = 20 + n + 8
    s = np.array([sx, sy, sz], np.float32)
    done = set()
    for m in j["meshes"]:
        for p in m["primitives"]:
            for key, fn in (("POSITION", lambda a: a * s), ("NORMAL", lambda a: a / s)):
                ai = p["attributes"].get(key)
                if ai is None or (key, ai) in done:
                    continue
                done.add((key, ai))
                a = j["accessors"][ai]
                v = j["bufferViews"][a["bufferView"]]
                o = off + v.get("byteOffset", 0) + a.get("byteOffset", 0)
                stride = v.get("byteStride", 12)
                for i in range(a["count"]):
                    q = o + i * stride
                    x = np.frombuffer(bytes(b[q:q + 12]), "<f4").astype(np.float32)
                    y = fn(x)
                    if key == "NORMAL":
                        y = y / (np.linalg.norm(y) or 1.0)
                    b[q:q + 12] = y.astype("<f4").tobytes()
                if key == "POSITION":
                    a["min"] = [float(x * k) for x, k in zip(a["min"], s)]
                    a["max"] = [float(x * k) for x, k in zip(a["max"], s)]
    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * ((-len(js)) % 4)
    binb = bytes(b[off:])
    open(path, "wb").write(b"glTF" + struct.pack("<II", 2, 12 + 8 + len(js) + 8 + len(binb)) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(binb), 0x004E4942) + binb)
    pos = [j["accessors"][i] for i in sorted({q["attributes"]["POSITION"] for m in j["meshes"] for q in m["primitives"]})]
    lo = np.min([a["min"] for a in pos], 0)
    hi = np.max([a["max"] for a in pos], 0)
    print("%s: size %s" % (path, [round(float(x), 3) for x in hi - lo]))


if __name__ == "__main__":
    main(sys.argv[1], *[float(x) for x in sys.argv[2:5]])
