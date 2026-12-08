#!/usr/bin/env python3
"""The commit gate in one run (CLAUDE.md: a job done more than twice is a script).

python3 tools/gate.py [--quick] [--godot PATH] [--only step,step]

Steps, in order, each one quiet (full output of every step in logs/gate_<step>_<date>.txt, the terminal gets
failures and one summary line):
  cub_fit        check_cub_fit.py on models/plane_cub.glb
  verify_world   verify_world.py plane_cub: length and span against docs/world/specs/plane_cub.json
  verify_assets  verify_assets.py (budgets). A second run with --strict is logged for reference, not counted.
  biome_repro    generate_biome_map.py --all, then git must see no change in data/ (the committed terrain maps are what the generator makes)
  vignette_map   vignette_map.py: hard rule breaks and unplaced props across the 20 cities
  landscape      check_landscape.py: items on the ground within 5 mm, the wheels, trees clear of the strip
  regress        regress.py --jobs 2: the self-test set including --text-fit (--quick: four runs)
--only runs just the named steps (for example --only cub_fit,verify_world,verify_assets,biome_repro,landscape for the terrain and the Cub).
Exit 1 if any step fails. A step's own exit code decides; nothing is excused here."""
import datetime, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quiet import Report  # noqa: E402


def step(name, cmd, timeout):
    """Runs one step. Returns (ok, last non-empty output line). Full output goes to logs/gate_<name>_<date>.txt."""
    log = os.path.join(ROOT, "logs", "gate_%s_%s.txt" % (name, datetime.date.today().isoformat()))
    try:
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
        out, rc = p.stdout + p.stderr, p.returncode
    except subprocess.TimeoutExpired:
        out, rc = "timeout after %d s\n" % timeout, 1
    with open(log, "w", encoding="utf-8") as f:
        f.write(out)
    lines = [l for l in out.splitlines() if l.strip()]
    return rc == 0, (lines[-1] if lines else "no output")


def git(*a):
    return subprocess.run(["git", "-C", ROOT] + list(a), capture_output=True, text=True).stdout


def biome_repro(py, timeout):
    """Regenerates every city's terrain maps and requires git to see no change in the generated data (the generator is deterministic).
    The .png.import files are ignored: they hold Godot's own importer fields (uid, hashed path, metadata) that the generator never writes.
    data/ must be clean first. Anything the run changed is put back. Returns (ok, last line); log: logs/gate_biome_repro_<date>.txt."""
    log = os.path.join(ROOT, "logs", "gate_biome_repro_%s.txt" % datetime.date.today().isoformat())
    if git("status", "--porcelain", "--", "data").strip():
        return False, "data/ has uncommitted changes: commit or stash them first, so a change can be told from the generator's"
    try:
        p = subprocess.run([py, "tools/generate_biome_map.py", "--all"], cwd=ROOT, capture_output=True, text=True, timeout=timeout)
        out, rc = p.stdout + p.stderr, p.returncode
    except subprocess.TimeoutExpired:
        out, rc = "timeout after %d s\n" % timeout, 1
    touched = git("status", "--porcelain", "--", "data").strip().splitlines()
    changed = [l for l in touched if not l.strip().endswith(".import")]
    with open(log, "w", encoding="utf-8") as f:
        f.write(out + "\nfiles touched (%d, .import ignored):\n" % len(touched) + "\n".join(touched) + "\n")
    if touched:
        git("checkout", "--", "data")  # put back what the run rewrote
        git("clean", "-fdq", "--", "data")  # and drop anything it created (data/ was clean before)
    if rc != 0:
        return False, "generate_biome_map.py exited %d" % rc
    if changed:
        return False, "%d file(s) differ from the committed terrain maps, first: %s (restored)" % (len(changed), changed[0].strip())
    return True, "20 cities regenerated, terrain PNG and JSON identical to the committed ones (%d .import files ignored)" % len(touched)


def main():
    args = sys.argv[1:]
    py = sys.executable
    godot = ["--godot", args[args.index("--godot") + 1]] if "--godot" in args else []
    r = Report("gate")
    steps = [
        ("cub_fit", [py, "tools/check_cub_fit.py", "models/plane_cub.glb"], 300),
        ("verify_world", [py, "tools/verify_world.py", "plane_cub"], 300),
        ("verify_assets", [py, "tools/verify_assets.py"], 600),
        ("biome_repro", None, 900),
        ("vignette_map", [py, "tools/vignette_map.py"] + godot, 1800),
        ("landscape", [py, "tools/check_landscape.py"] + godot, 1800),
        ("regress", [py, "tools/regress.py", "--jobs", "2"] + (["--quick"] if "--quick" in args else []) + godot, 3600),
    ]
    only = args[args.index("--only") + 1].split(",") if "--only" in args else []
    unknown = [n for n in only if n not in [s[0] for s in steps]]
    if unknown:
        r.fail("unknown step(s) in --only: %s" % ", ".join(unknown))
        return r.done("gate")
    for name, cmd, timeout in steps:
        if only and name not in only:
            continue
        ok, last = biome_repro(py, timeout) if name == "biome_repro" else step(name, cmd, timeout)
        (r.item if ok else r.fail)("%s: %s" % (name, last))
        if name == "verify_assets":  # for reference only: --strict also fails on warnings (the 26 MB music file, M9)
            _, strict_last = step("verify_assets_strict", [py, "tools/verify_assets.py", "--strict"], 600)
            r.item("verify_assets --strict (reference, not counted): %s" % strict_last)
    return r.done("gate")


if __name__ == "__main__":
    sys.exit(main())
