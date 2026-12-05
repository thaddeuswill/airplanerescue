"""Gold-master smoke test, the scriptable half (V1_PLAN step 8, roadmap tip 50), on a clean machine state.

python3 tools/gold_master.py [--godot PATH]

One fresh XDG_DATA_HOME, then real headless launches and `--self-test --gold-master=<step>` steps on the
player's save path: first launch (settings preset, career save) -> lessons 1-3 and a plain rescue
(self-test) -> a rescue signed off on the real save -> relaunch continues it -> saves from versions 3..6
migrate and load -> a corrupt save falls back to .bak -> a save from a newer version is never touched.
Needs no export. Clean Windows and Mac installs, the installer and the updater still need a person.
Detail goes to logs/gold_master_<date>.txt; failures and one summary line are printed.
"""
import hashlib, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quiet import Report, ROOT

HOME = "/tmp/gold_master_home"
USER = os.path.join(HOME, "godot", "app_userdata", "Airplane Rescue")
SAVE = os.path.join(USER, "airplane_rescue.save")
PRESETS = ("low", "medium", "high", "ultra")
rep = Report("gold_master")
godot = ""


def run(args: list, timeout: int = 600) -> str:
    env = dict(os.environ, XDG_DATA_HOME=HOME)
    try:
        out = subprocess.run([godot, "--headless", "--path", ROOT] + args, env=env, capture_output=True, text=True, timeout=timeout)
        text = out.stdout + out.stderr
    except subprocess.TimeoutExpired:
        text = "TIMEOUT\n"
    rep.item("$ godot %s\n%s" % (" ".join(args), text))
    return text


def launch(name: str) -> bool:
    """A real launch (title screen and all), left after 120 frames. Fails on any script error."""
    out = run(["--quit-after", "120"], 120)
    if "SCRIPT ERROR" in out or "Parse Error" in out or "TIMEOUT" in out:
        rep.fail("%s: launch hit a script error or hang" % name)
        return False
    rep.item("ok launch " + name)
    return True


def step(name: str, spec: str) -> bool:
    out = run(["--", "--self-test", "--gold-master=" + spec], 180)
    last = [l for l in out.splitlines() if l.startswith("GOLD-MASTER")]
    if not last or not last[-1].startswith("GOLD-MASTER PASS"):
        rep.fail("%s: %s" % (name, " | ".join(last) if last else "no GOLD-MASTER line"))
        return False
    rep.item("ok " + name)
    return True


def selftest(name: str, flags: list) -> None:
    out = run(["--", "--self-test"] + flags)
    lines = [l for l in out.splitlines() if l.startswith("SELF-TEST")]
    if not lines or not lines[-1].startswith("SELF-TEST PASS") or "SCRIPT ERROR" in out:
        rep.fail("%s: %s" % (name, lines[-1][:160] if lines else "no SELF-TEST line"))
    else:
        rep.item("ok " + name)


def settings_text() -> str:
    p = os.path.join(USER, "settings.cfg")
    return open(p).read() if os.path.exists(p) else ""


def sha(path: str) -> str:
    return hashlib.sha256(open(path, "rb").read()).hexdigest() if os.path.exists(path) else ""


def wipe_saves() -> None:
    for f in os.listdir(USER) if os.path.isdir(USER) else []:
        if f.startswith("airplane_rescue.save"):
            os.remove(os.path.join(USER, f))


def main() -> int:
    global godot
    args = sys.argv[1:]
    godot = args[args.index("--godot") + 1] if "--godot" in args else os.environ.get("GODOT") or shutil.which("godot") or ""
    if not godot:
        print("no Godot: pass --godot PATH or set $GODOT")
        return 2
    shutil.rmtree(HOME, ignore_errors=True)
    # 1. First launch: settings with a preset (tip 49), a career, a save.
    if launch("first launch"):
        m = re.search(r'^quality="(\w+)"', settings_text(), re.M)
        if not m or m.group(1) not in PRESETS:
            rep.fail("first launch: no settings.cfg with a quality preset")
        if not os.path.exists(SAVE):
            rep.fail("first launch: no career save written")
        else:
            step("fresh career save", "check:fresh")
    # 2. The lessons and a rescue, through the real code.
    for n in (1, 2, 3):
        selftest("lesson %d" % n, ["--tutorial=%d" % n])
    selftest("rescue", [])
    # 3. A rescue on the real save, then relaunch: Continue carries it on. A saved setting is not overridden.
    if step("rescue saved", "rescue"):
        cfg = settings_text()
        if 'quality="' in cfg:
            open(os.path.join(USER, "settings.cfg"), "w").write(re.sub(r'quality="\w+"', 'quality="ultra"', cfg))
        if launch("relaunch"):
            step("relaunch continues the career", "check:rescue")
            if 'quality="ultra"' not in settings_text():
                rep.fail("relaunch: a saved quality preset was overridden")
    # 4. Saves from the previous versions migrate and load.
    for v in (3, 4, 5, 6):
        if step("write v%d save" % v, "fixture%d" % v) and launch("launch on v%d save" % v):
            step("v%d save migrated and loaded" % v, "check:fixture%d" % v)
    # 5. A torn main file falls back to .bak.
    if step("write corrupt save", "corrupt") and launch("launch on corrupt save"):
        step("corrupt save fell back to .bak", "check:corrupt")
    # 6. A newer save is never overwritten.
    wipe_saves()
    if step("write newer save", "newer"):
        before = sha(SAVE)
        if launch("launch on newer save"):
            if sha(SAVE) != before or os.path.exists(SAVE + ".bak") or os.path.exists(SAVE + ".tmp"):
                rep.fail("newer save was changed or backed over by a launch")
            else:
                rep.item("ok newer save untouched")
    return rep.done("gold_master")


if __name__ == "__main__":
    sys.exit(main())
