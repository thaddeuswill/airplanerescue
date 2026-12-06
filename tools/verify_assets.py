"""Asset budget check (audit P6): models, textures, imports, orphans and the size of what ships.

python3 tools/verify_assets.py

Fails (exit 1) on: a .glb over its triangle budget, a texture wider than MAX_TEX, an asset with no .import file,
a .import whose source is gone. Orphans (not named in any script or data file) and mixed texture sizes are
logged only. Full list: logs/verify_assets_<date>.txt. Stdlib only, no Godot needed.
"""
import fnmatch, glob, json, os, re, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quiet import Report, ROOT

MAX_TRIS = 16000                    # props, parts, buildings: the decimated Meshy exports sit at 5k to 15.6k
TRIS = {"plane_cub": 50000}         # the hero plane
MAX_TEX = 2048                      # longest side, pixels
BIG_FILE_KB = 1024                  # logged when a source image is over this


def glb_stats(path: str) -> tuple:
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    acc, tris, uv, prims = j.get("accessors", []), 0, True, 0
    for m in j.get("meshes", []):
        for p in m["primitives"]:
            prims += 1
            uv = uv and "TEXCOORD_0" in p["attributes"]
            tris += acc[p["indices"]]["count"] // 3 if "indices" in p else acc[p["attributes"]["POSITION"]]["count"] // 3
    return tris, uv, prims


def png_size(path: str) -> tuple:
    with open(path, "rb") as f:
        h = f.read(26)
    if h[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", h[16:24])
    if h[:2] == b"\xff\xd8":  # jpeg: scan for a frame marker
        data = open(path, "rb").read()
        i = 2
        while i < len(data) - 9:
            if data[i] != 0xFF:
                i += 1
                continue
            m = data[i + 1]
            if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
                return struct.unpack(">HH", data[i + 5:i + 9])[::-1]
            i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    return (0, 0)


def export_excludes() -> list:
    cfg = open(os.path.join(ROOT, "export_presets.cfg")).read()
    m = re.search(r'exclude_filter="([^"]*)"', cfg)
    return [x.strip() for x in m.group(1).split(",") if x.strip()] if m else []


def main() -> int:
    excl = export_excludes()
    r = Report("verify_assets")
    src = "".join(open(f, errors="ignore").read() for f in glob.glob(os.path.join(ROOT, "scripts", "*.gd")) +
                  glob.glob(os.path.join(ROOT, "data", "*.json")) + [os.path.join(ROOT, "project.godot")])
    shipped = 0

    for f in sorted(glob.glob(os.path.join(ROOT, "models", "*.glb"))):
        name = os.path.basename(f)[:-4]
        tris, uv, prims = glb_stats(f)
        budget = TRIS.get(name, MAX_TRIS)
        line = "%s: %d tris (budget %d), %d primitives, uv=%s" % (name, tris, budget, prims, uv)
        skipped = any(fnmatch.fnmatch("models/" + name + ".glb", pat) for pat in excl)  # not in the build: not our budget
        over = tris > budget and not skipped
        (r.fail if over else r.item)(line + ("  OVER BUDGET" if over else "  (excluded from builds)" if skipped else ""))

    sizes = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "textures", "**", "*.png"), recursive=True) +
                    glob.glob(os.path.join(ROOT, "models", "*.png")) + glob.glob(os.path.join(ROOT, "models", "*.jpg"))):
        rel = os.path.relpath(f, ROOT)
        w, h = png_size(f)
        kb = os.path.getsize(f) // 1024
        over = max(w, h) > MAX_TEX and not any(fnmatch.fnmatch(rel, pat) for pat in excl)
        (r.fail if over else r.item)("%s: %dx%d, %d KB%s" % (rel, w, h, kb, "  OVER MAX_TEX" if over else ""))
        if kb > BIG_FILE_KB:
            r.item("  note: %s is %d KB as a source file" % (rel, kb))
        if os.path.dirname(rel) == "textures":
            sizes.setdefault(max(w, h), []).append(os.path.basename(f))

    for ext in ("glb", "png", "jpg", "wav", "ogg", "mp3"):
        for f in glob.glob(os.path.join(ROOT, "**", "*." + ext), recursive=True):
            rel = os.path.relpath(f, ROOT)
            if rel.split(os.sep)[0] in (".godot", "dist", "build", "logs", "models_raw", "reference", "docs", "prototype", "installer", "tools"):
                continue
            if not os.path.exists(f + ".import"):
                r.fail("no .import for %s (open the project once in Godot)" % rel)
            if not any(fnmatch.fnmatch(rel, pat) for pat in excl):
                shipped += os.path.getsize(f)
    for imp in glob.glob(os.path.join(ROOT, "**", "*.import"), recursive=True):
        rel = os.path.relpath(imp, ROOT)
        if rel.split(os.sep)[0] in (".godot", "dist", "build", "models_raw"):
            continue
        if not os.path.exists(imp[:-7]):
            r.fail("%s has no source file" % rel)

    orphans = []
    for f in glob.glob(os.path.join(ROOT, "textures", "*.png")) + glob.glob(os.path.join(ROOT, "models", "*.glb")):
        stem = os.path.basename(f).rsplit(".", 1)[0]
        rel = os.path.relpath(f, ROOT)
        if stem not in src and not any(fnmatch.fnmatch(rel, p) for p in excl):
            orphans.append(rel)
    for o in orphans:
        r.item("ORPHAN (ships but no script names it): " + o)
    r.item("texture sizes in textures/: " + ", ".join("%d px x%d" % (k, len(v)) for k, v in sorted(sizes.items())))
    r.item("source assets that ship: %.1f MB (before Godot compression)" % (shipped / 2 ** 20))
    print("assets: %d orphan(s) that ship, %.1f MB of source assets ship" % (len(orphans), shipped / 2 ** 20))
    return r.done("verify_assets")


if __name__ == "__main__":
    sys.exit(main())
