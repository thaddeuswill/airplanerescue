"""Visual regression (audit P5): shoot fixed frames, compare each to a stored baseline, fail on a real change.

python3 tools/visual_regress.py [--godot PATH] [--baseline | --update] [--compare]
(also reachable as `python3 tools/regress.py --compare` and `--baseline`)

Frames: Wichita world views (day, night, fog, rain; the same place every run) and a set of work scenes (flat art).
Baselines are 320x180 PNGs in tests/visual/. A frame fails when more than CHANGED_FRACTION of its pixels moved by
more than PIXEL_DELTA, or its mean difference passes MEAN_DELTA: that catches a missing texture, a lighting break
or a shifted camera, and lets birds, rain streaks and sun-flecks pass. --baseline (alias --update) re-saves the baselines after a
change you meant (look at the frames first: logs/visual_<date>/). Needs xvfb-run and Godot; run apart from other
Godot jobs (the container's memory is shared). Full detail in logs/visual_regress_<date>.txt. A failed frame also gets a red heat map,
logs/visual_<date>/diff_<name>.png (logs/ is gitignored).

Determinism: same machine class, same flags, same frames. Fixed: city Wichita, the world-shots times and weather, scene
starts, 1280x720 under `xvfb-run -s "-screen 0 1280x800x24"` with `--rendering-driver opengl3`, a fresh user:// folder per
run. Not fixed: birds, rain streaks and sun flecks, so the thresholds allow a few percent of moved pixels. Baselines made on
another GPU or driver need a fresh --baseline once.
"""
import datetime, os, shutil, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quiet import Report, ROOT
from PIL import Image, ImageChops

BASE = os.path.join(ROOT, "tests", "visual")
SIZE = (320, 180)
PIXEL_DELTA = 40          # per-channel change that counts as "moved"
CHANGED_FRACTION = 0.06   # share of pixels that may move before a frame fails
MEAN_DELTA = 9.0          # mean abs difference (0-255) before a frame fails
WORLD = ["day_arrive", "day_strip", "day_hangar", "day_above", "night_arrive", "fog_arrive", "rain_arrive"]
SCENES = ["carb_heat_a", "air_filter_a", "oil_change_a", "brakes_a", "magneto_a", "tire_a"]


def shoot(godot: str, out: str) -> None:
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out, exist_ok=True)
    home = os.path.join(out, "_home")
    env = dict(os.environ, XDG_DATA_HOME=home)
    base = ["xvfb-run", "-a", "-s", "-screen 0 1280x800x24", godot, "--path", ROOT, "--rendering-driver", "opengl3",
            "--resolution", "1280x720", "--", "--self-test"]
    subprocess.run(base + ["--world-shots=%s/w:Wichita" % out], env=env, capture_output=True, timeout=900)
    subprocess.run(base + ["--scene-shots=%s/s:carb_heat,air_filter,oil_change,brakes,magneto,tire" % out], env=env,
                   capture_output=True, timeout=900)


def frames(out: str) -> dict:
    d = {}
    for n in WORLD:
        d["world_" + n] = os.path.join(out, "w_Wichita_%s.png" % n)
    for n in SCENES:
        d["scene_" + n] = os.path.join(out, "s_%s.png" % n)
    return d


def compare(a: Image.Image, b: Image.Image) -> tuple:
    diff = ImageChops.difference(a, b)
    px = list(diff.get_flattened_data()) if hasattr(diff, "get_flattened_data") else list(diff.getdata())
    mean = sum(sum(p) / 3 for p in px) / len(px)
    moved = sum(1 for p in px if max(p) > PIXEL_DELTA) / len(px)
    return mean, moved


def heat_map(a: Image.Image, b: Image.Image, path: str) -> None:
    """Side by side: the baseline, the new frame, and the difference in red (brighter = bigger change)."""
    diff = ImageChops.difference(a, b).convert("L").point(lambda v: min(255, v * 4))
    red = Image.merge("RGB", (diff, Image.new("L", diff.size, 0), Image.new("L", diff.size, 0)))
    sheet = Image.new("RGB", (SIZE[0] * 3, SIZE[1]))
    sheet.paste(b, (0, 0))
    sheet.paste(a, (SIZE[0], 0))
    sheet.paste(red, (SIZE[0] * 2, 0))
    sheet.save(path)


def main() -> int:
    args = sys.argv[1:]
    godot = args[args.index("--godot") + 1] if "--godot" in args else os.environ.get("GODOT") or shutil.which("godot")
    if not godot or not shutil.which("xvfb-run"):
        print("visual_regress: needs Godot (--godot PATH or $GODOT) and xvfb-run")
        return 2
    out = os.path.join(ROOT, "logs", "visual_" + datetime.date.today().isoformat())
    shoot(godot, out)
    r = Report("visual_regress")
    os.makedirs(BASE, exist_ok=True)
    for name, path in frames(out).items():
        if not os.path.exists(path):
            r.fail("%s: frame was not produced" % name)
            continue
        img = Image.open(path).convert("RGB").resize(SIZE, Image.LANCZOS)
        ref = os.path.join(BASE, name + ".png")
        if ("--update" in args or "--baseline" in args) or not os.path.exists(ref):
            img.save(ref)
            r.item("%s: baseline saved" % name)
            continue
        mean, moved = compare(img, Image.open(ref).convert("RGB"))
        bad = mean > MEAN_DELTA or moved > CHANGED_FRACTION
        (r.fail if bad else r.item)("%s: mean %.2f, %.1f%% moved%s" % (name, mean, moved * 100, "  CHANGED" if bad else ""))
        if bad:
            heat_map(img, Image.open(ref).convert("RGB"), os.path.join(out, "diff_%s.png" % name))
    return r.done("visual_regress")


if __name__ == "__main__":
    sys.exit(main())
