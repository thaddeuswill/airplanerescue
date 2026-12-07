#!/usr/bin/env python3
"""The commit gate in one run (CLAUDE.md: a job done more than twice is a script).

python3 tools/gate.py [--quick] [--godot PATH]

Steps, in order, each one quiet (full output of every step in logs/gate_<step>_<date>.txt, the terminal gets
failures and one summary line):
  cub_fit        check_cub_fit.py on models/plane_cub.glb
  verify_assets  verify_assets.py (budgets). A second run with --strict is logged for reference, not counted.
  vignette_map   vignette_map.py: hard rule breaks and unplaced props across the 20 cities
  landscape      check_landscape.py: items on the ground within 5 mm, the wheels, trees clear of the strip
  regress        regress.py --jobs 2: the self-test set including --text-fit (--quick: four runs)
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


def main():
    args = sys.argv[1:]
    py = sys.executable
    godot = ["--godot", args[args.index("--godot") + 1]] if "--godot" in args else []
    r = Report("gate")
    steps = [
        ("cub_fit", [py, "tools/check_cub_fit.py", "models/plane_cub.glb"], 300),
        ("verify_assets", [py, "tools/verify_assets.py"], 600),
        ("vignette_map", [py, "tools/vignette_map.py"] + godot, 1800),
        ("landscape", [py, "tools/check_landscape.py"] + godot, 1800),
        ("regress", [py, "tools/regress.py", "--jobs", "2"] + (["--quick"] if "--quick" in args else []) + godot, 3600),
    ]
    for name, cmd, timeout in steps:
        ok, last = step(name, cmd, timeout)
        (r.item if ok else r.fail)("%s: %s" % (name, last))
        if name == "verify_assets":  # for reference only: --strict also fails on warnings (the 26 MB music file, M9)
            _, strict_last = step("verify_assets_strict", [py, "tools/verify_assets.py", "--strict"], 600)
            r.item("verify_assets --strict (reference, not counted): %s" % strict_last)
    return r.done("gate")


if __name__ == "__main__":
    sys.exit(main())
