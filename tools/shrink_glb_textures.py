#!/usr/bin/env python3
"""Shrinks the textures inside a .glb so a downloaded model fits the asset budget: every embedded image is
scaled to at most MAX px on its long side (default 512) and re-encoded as PNG; normal maps are dropped (the
game's look is hand-painted, and they were the heaviest part). Rewrites the file in place. Quiet: one line.
Usage: shrink_glb_textures.py [--max=512] [--bark=r,g,b] model.glb [more.glb ...]"""
import io, json, struct, sys
from PIL import Image


def read(path):
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    return j, b[20 + n + 8:]


def shrink(path, mx, bark=None):
    j, binb = read(path)
    for m in j.get("materials", []):
        m.pop("normalTexture", None)
    def tex_refs(m):
        pm = m.get("pbrMetallicRoughness", {})
        return [pm.get("baseColorTexture"), pm.get("metallicRoughnessTexture"), m.get("emissiveTexture"), m.get("occlusionTexture")]
    used_tex = sorted({r["index"] for m in j.get("materials", []) for r in tex_refs(m) if r})
    tex_new = {old: new for new, old in enumerate(used_tex)}
    img_old = [j["textures"][t]["source"] for t in used_tex]
    views = [binb[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]] for v in j["bufferViews"]]
    images = []
    for src in img_old:
        im = j["images"][src]
        img = Image.open(io.BytesIO(views[im["bufferView"]]))
        img.thumbnail((mx, mx), Image.LANCZOS)
        if bark and "bark" in str(im.get("name", "")).lower():   # darken and de-pink the pack's salmon bark: multiply each channel
            px = img.convert("RGBA")
            r, g, b, a = px.split()
            img = Image.merge("RGBA", (r.point(lambda v: int(v * bark[0])), g.point(lambda v: int(v * bark[1])), b.point(lambda v: int(v * bark[2])), a))
        out = io.BytesIO()
        img.save(out, "PNG", optimize=True)
        views[im["bufferView"]] = out.getvalue()
        images.append(im)
    drop_views = {im["bufferView"] for i, im in enumerate(j["images"]) if i not in img_old}
    j["textures"] = [dict(j["textures"][t], source=n) for n, t in enumerate(used_tex)]
    j["images"] = images
    for m in j.get("materials", []):
        for r in tex_refs(m):
            if r:
                r["index"] = tex_new[r["index"]]
    new_bin, keep_views, remap = b"", [], {}
    for vi, (v, data) in enumerate(zip(j["bufferViews"], views)):
        if vi in drop_views:
            continue
        new_bin += b"\0" * ((-len(new_bin)) % 4)
        remap[vi] = len(keep_views)
        keep_views.append(dict(v, byteOffset=len(new_bin), byteLength=len(data)))
        new_bin += data
    new_bin += b"\0" * ((-len(new_bin)) % 4)
    for a in j.get("accessors", []):
        if "bufferView" in a:
            a["bufferView"] = remap[a["bufferView"]]
    for im in j["images"]:
        im["bufferView"] = remap[im["bufferView"]]
    j["bufferViews"] = keep_views
    j["buffers"] = [{"byteLength": len(new_bin)}]
    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * ((-len(js)) % 4)
    open(path, "wb").write(b"glTF" + struct.pack("<II", 2, 12 + 8 + len(js) + 8 + len(new_bin))
                           + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(new_bin), 0x004E4942) + new_bin)


if __name__ == "__main__":
    mx = 512
    bark = None
    files = []
    for a in sys.argv[1:]:
        if a.startswith("--max="):
            mx = int(a[6:])
        elif a.startswith("--bark="):   # e.g. --bark=0.6,0.5,0.4
            bark = [float(x) for x in a[7:].split(",")]
        else:
            files.append(a)
    for f in files:
        before = len(open(f, "rb").read())
        shrink(f, mx, bark)
        print("%s: %d KB -> %d KB" % (f, before // 1024, len(open(f, "rb").read()) // 1024))
