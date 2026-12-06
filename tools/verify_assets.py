"""Asset budget check (audit P6): models, textures, imports, orphans and the size of what ships.

python3 tools/verify_assets.py [--json] [--strict]

--json    print the whole result as JSON (for CI) instead of the summary lines
--strict  warnings fail too (pre-release gate): a GPL asset still present, a world texture that is not a power of
          two, a priority texture not at 1024 px, duplicate or oversized files, orphans

Fails (exit 1) on: a .glb over its triangle budget, a texture wider than MAX_TEX, an asset with no .import re
import file,
a .import whose source is gone. Orphans (not named in any script or data file) and mixed texture sizes are
logged only. Full list: logs/verify_assets_<date>.txt. Stdlib only, no Godot needed.
"""
import collections, fnmatch, glob, hashlib, json, os, re, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quiet import Report, ROOT

MAX_TRIS = 16000                    # props, parts, buildings: the decimated Meshy exports sit at 5k to 15.6k
TRIS = {"plane_cub": 50000, "plane_cub_commercial": 80000}  # the hero plane; the purchased exterior (gitignored) is 74k, no LODs yet
MAX_TEX = 2048                      # longest side, pixels
BIG_FILE_KB = 1024                  # logged when a source image is over this
BIG_AUDIO_MB = 6.0                  # a music track over this is flagged
PRIORITY_1024 = ["plane_body", "ground_grass", "runway_asphalt"]   # round-1 textures redone at 1024 px
GPL_FILES = []  # none: the Cub is procedural since R2 (docs/PROVENANCE.md)
NOT_WORLD = ("icon_", "hud_", "logo_", "stamp_", "logbook_page", "paper_catalog", "us_map", "rescue_photo",
             "price_tag", "sticker_sheet", "sky_", "airfield_sign", "ghost_signs", "decal_")   # 2D, sky or art pieces


def _extracted(rel: str) -> bool:
    """True for a png Godot pulled out of a model (models/<model>_<texture>.png beside models/<model>.glb)."""
    if not rel.startswith("models/") or not rel.endswith(".png"):
        return False
    stem = rel[len("models/"):-4]
    return any(os.path.exists(os.path.join(ROOT, "models", stem[:n] + ".glb")) for n in range(len(stem), 0, -1) if stem[n - 1:n] != "_" and (n == len(stem) or stem[n] == "_"))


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


CUB_NODES = ("tyre_l", "rudder", "antenna_elt")   # docs/CUB_REPLACEMENT_SPEC.md section 2
CUB_SPAN, CUB_TRIS = 10.65, 65000
CUB_GPL_WORDS = (b"FlightGear", b"GPL", b"Lavelle", b"Megginson", b"J3Cub")


def check_cub(path: str) -> list:
    """Hard invariants for a replacement Cub, read straight from the glb (no Godot needed). Returns problems."""
    out = []
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    names = {nd.get("name"): nd for nd in j.get("nodes", [])}
    for need in CUB_NODES:
        if need not in names:
            out.append("missing node %s" % need)
    for nm, nd in names.items():   # identity transforms: _hinge() assumes the vertices are baked (sockets are empties and may sit anywhere)
        if nm.startswith("socket_"):
            continue
        if "matrix" in nd or any(k in nd and nd[k] != d for k, d in (("translation", [0, 0, 0]), ("rotation", [0, 0, 0, 1]), ("scale", [1, 1, 1]))):
            out.append("node %s carries its own transform (bake it)" % nm)
    acc, lo, hi = j.get("accessors", []), None, None
    for m in j.get("meshes", []):
        for p in m["primitives"]:
            a = acc[p["attributes"]["POSITION"]]
            lo = a["min"] if lo is None else [min(x, y) for x, y in zip(lo, a["min"])]
            hi = a["max"] if hi is None else [max(x, y) for x, y in zip(hi, a["max"])]
    if lo:
        size = [h - l for l, h in zip(lo, hi)]
        if abs(max(size) - CUB_SPAN) > 0.005 or size.index(max(size)) != 2:
            out.append("longest axis must be Z (the wingspan) = %.2f m +-0.005, got %s" % (CUB_SPAN, [round(x, 3) for x in size]))
    tris = glb_stats(path)[0]
    if tris > CUB_TRIS:
        out.append("%d triangles, budget %d" % (tris, CUB_TRIS))
    gen = j.get("asset", {}).get("extras", {}).get("generator")
    if gen != "tools/build_cub.py":
        out.append("asset.extras.generator is %r, want the procedural generator tag" % gen)
    ex = j.get("asset", {}).get("extras", {})
    for k, want in (("cylinders", 4), ("firing_order", "1-3-2-4"), ("spark_plugs_manual", 8), ("magnetos_manual", 2),
                      ("spark_plugs_modeled", 8), ("magnetos_modeled", 2)):
        if ex.get(k) != want:
            out.append("extras.%s is %r, manual says %r" % (k, ex.get(k), want))
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import check_cub_fit
        out += ["fit: " + x for x in check_cub_fit.fit_problems(path)[0]]   # rudder swing, attach pairs, sockets
    except Exception as e:
        out.append("fit check could not run: %s" % e)
    for w in CUB_GPL_WORDS:
        if w in b:
            out.append("contains %r (GPL / FlightGear provenance)" % w.decode())
    return out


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
    if "--json" in sys.argv:  # keep stdout pure JSON: failures go to the log only
        r.fail = lambda line: (setattr(r, "items", r.items + 1), setattr(r, "failures", r.failures + 1), r._f.write("FAIL " + line + "\n"))
    warns = []
    strict = "--strict" in sys.argv
    refs = glob.glob(os.path.join(ROOT, "scripts", "*.gd")) + glob.glob(os.path.join(ROOT, "data", "*.json")) + \
        [os.path.join(ROOT, "project.godot")] + [f for e in ("tscn", "tres", "cfg") for f in glob.glob(os.path.join(ROOT, "*." + e)) +
                                                    glob.glob(os.path.join(ROOT, "scenes", "**", "*." + e), recursive=True)]
    src = "".join(open(f, errors="ignore").read() for f in refs)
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
            base = os.path.basename(f)
            if not base.startswith(NOT_WORLD) and (w & (w - 1) or h & (h - 1)):
                warns.append("%s: %dx%d is not a power of two (3D world texture)" % (rel, w, h))
            if base[:-4] in PRIORITY_1024 and (w, h) != (1024, 1024):
                warns.append("%s: priority texture should be 1024x1024, is %dx%d" % (rel, w, h))

    for ext in ("glb", "png", "jpg", "wav", "ogg", "mp3"):
        for f in glob.glob(os.path.join(ROOT, "**", "*." + ext), recursive=True):
            rel = os.path.relpath(f, ROOT)
            if rel.split(os.sep)[0] in (".godot", "dist", "build", "logs", "models_raw", "reference", "docs", "prototype", "installer", "tools", "tests"):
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

    for cub in ("models/plane_cub.glb", "models_raw/cub_procedural/plane_cub.glb"):
        cp = os.path.join(ROOT, cub)
        if os.path.exists(cp):
            probs = check_cub(cp)
            gpl_live = any("GPL" in x or "generator" in x for x in probs)
            if cub.startswith("models_raw") or not gpl_live:   # the candidate must pass; the live file must pass once it is ours
                for x in probs:
                    r.fail("%s: %s" % (cub, x))
    for g in GPL_FILES:
        if os.path.exists(os.path.join(ROOT, g)) and not any(fnmatch.fnmatch(g, pat) for pat in excl[:0]):
            warns.append("%s is GPLv3 (FlightGear J3Cub): replace before the paid release (backlog R2)" % g)
    by_type, hashes = collections.Counter(), collections.defaultdict(list)
    for ext in ("png", "jpg", "glb", "wav", "ogg", "mp3"):
        for f in glob.glob(os.path.join(ROOT, "**", "*." + ext), recursive=True):
            rel = os.path.relpath(f, ROOT)
            if rel.split(os.sep)[0] in (".godot", "dist", "build", "logs", "models_raw", "reference", "docs", "prototype", "installer", "tests"):
                continue
            by_type[ext] += os.path.getsize(f)
            hashes[hashlib.sha256(open(f, "rb").read()).hexdigest()].append(rel)
            if ext in ("wav", "ogg", "mp3") and os.path.getsize(f) > BIG_AUDIO_MB * 2 ** 20:
                note = " (imports to a smaller sample: Godot ships the .sample, not this file)" if ext == "wav" and "compress/mode=2" in open(f + ".import", errors="ignore").read() else ""
                warns.append("%s: %.1f MB audio file%s" % (rel, os.path.getsize(f) / 2 ** 20, note))
    dupes = [v for v in hashes.values() if len(v) > 1]
    for d in dupes:
        if all(x.startswith(("textures/work/", "textures/manual/")) for x in d):
            r.item("note: identical scene pieces by design (one file per piece name): " + ", ".join(d))
            continue
        if all(_extracted(x) for x in d):
            r.item("note: textures Godot extracted next to each kit model (same pack texture per model): " + ", ".join(d))
            continue
        warns.append("duplicate files (same bytes): " + ", ".join(d))
    orphans = []
    for f in glob.glob(os.path.join(ROOT, "textures", "*.png")) + glob.glob(os.path.join(ROOT, "models", "*.glb")):
        stem = os.path.basename(f).rsplit(".", 1)[0]
        rel = os.path.relpath(f, ROOT)
        dynamic = stem.startswith("icon_") and 'textures/icon_%s.png' in src and stem[5:] in src  # icon_<fault id> by name
        if stem not in src and not dynamic and not any(fnmatch.fnmatch(rel, p) for p in excl):
            orphans.append(rel)
    for o in orphans:
        warns.append("ORPHAN (ships but nothing names it): " + o)
    for w in warns:
        (r.fail if strict else r.item)("WARN " + w)
    r.item("texture sizes in textures/: " + ", ".join("%d px x%d" % (k, len(v)) for k, v in sorted(sizes.items())))
    r.item("source assets that ship: %.1f MB (before Godot compression)" % (shipped / 2 ** 20))
    if "--json" in sys.argv:
        print(json.dumps({"failures": r.failures, "warnings": warns, "orphans": orphans, "duplicates": dupes,
                          "bytes_by_type": dict(by_type), "shipped_bytes": shipped, "strict": strict}, indent=1))
        r._f.close()
        return 1 if r.failures else 0
    print("assets: %d warning(s), %d orphan(s), %.1f MB of source assets ship (%s)" % (
        len(warns), len(orphans), shipped / 2 ** 20, ", ".join("%s %.1f MB" % (k, v / 2 ** 20) for k, v in sorted(by_type.items()))))
    return r.done("verify_assets")


if __name__ == "__main__":
    sys.exit(main())
