"""Run the definition-of-done self-test set in parallel and print one line per failure plus a summary.

python3 tools/regress.py [--godot PATH] [--quick] [--jobs N]

Set: plain x3, easy, hard, all-faults, lessons 1-3, text-fit (--quick: plain x2, all-faults, lesson 2).
Each run gets its own user:// folder. Full output of every run goes to logs/regress_<name>_<date>.txt.
Visual diff: `--baseline` stores fixed frames, `--compare` shoots them again and fails on a real change
(tools/visual_regress.py; needs xvfb-run, run it alone). Godot is found from --godot, $GODOT, or `godot` on the PATH.
--jobs N runs N at a time (default: all at once; on a machine with few cores a full set at once starves the frames and the hang watchdog fires: use 2).
"""
import datetime, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = [("plain1", []), ("plain2", []), ("plain3", []), ("easy", ["--difficulty=easy"]), ("hard", ["--difficulty=hard"]),
        ("allfaults", ["--all-faults"]), ("lesson1", ["--tutorial=1"]), ("lesson2", ["--tutorial=2"]),
        ("lesson3", ["--tutorial=3"]), ("textfit", ["--text-fit"])]
QUICK = [("plain1", []), ("plain2", []), ("allfaults", ["--all-faults"]), ("lesson2", ["--tutorial=2"])]


def run(godot: str, name: str, flags: list) -> tuple:
    home = "/tmp/regress_" + name
    shutil.rmtree(home, ignore_errors=True)
    env = dict(os.environ, XDG_DATA_HOME=home, HOME=home)  # XDG_DATA_HOME is Linux; macOS takes user:// from $HOME, so parallel runs shared one save folder there
    log = os.path.join(ROOT, "logs", "regress_%s_%s.txt" % (name, datetime.date.today().isoformat()))
    try:
        out = subprocess.run([godot, "--headless", "--path", ROOT, "--", "--self-test"] + flags, env=env,
                             capture_output=True, text=True, timeout=600).stdout
    except subprocess.TimeoutExpired:
        out = "SELF-TEST FAIL timeout\n"
    open(log, "w").write(out)
    lines = [l for l in out.splitlines() if l.startswith(("SELF-TEST", "TEXT-FIT PASS", "TEXT-FIT FAIL"))]  # --text-fit prints its own verdict
    errs = out.count("SCRIPT ERROR")
    ok = bool(lines) and lines[-1].startswith(("SELF-TEST PASS", "TEXT-FIT PASS")) and errs == 0
    return name, ok, (lines[-1][:160] if lines else "no SELF-TEST line") + ("  (%d script errors)" % errs if errs else "")


def main() -> int:
    args = sys.argv[1:]
    if "--compare" in args or "--baseline" in args:  # screenshot image-diff, apart from the headless set
        flags = [a for a in args if a in ("--baseline",)] + (sys.argv[sys.argv.index("--godot"):sys.argv.index("--godot") + 2] if "--godot" in args else [])
        return subprocess.run([sys.executable, os.path.join(ROOT, "tools", "visual_regress.py")] + flags).returncode
    godot = args[args.index("--godot") + 1] if "--godot" in args else os.environ.get("GODOT") or shutil.which("godot")
    if not godot:
        print("no Godot: pass --godot PATH or set $GODOT")
        return 2
    os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
    runs = QUICK if "--quick" in args else FULL
    jobs = int(args[args.index("--jobs") + 1]) if "--jobs" in args else len(runs)
    with ThreadPoolExecutor(max(1, min(jobs, len(runs)))) as pool:
        results = list(pool.map(lambda r: run(godot, *r), runs))
    bad = [r for r in results if not r[1]]
    for name, _, line in bad:
        print("FAIL %s: %s" % (name, line))
    print("regress: %d of %d pass. Logs: logs/regress_*_%s.txt" % (len(results) - len(bad), len(results), datetime.date.today().isoformat()))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
