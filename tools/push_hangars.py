#!/usr/bin/env python3
"""Push hangar models you want to try out to the private assets repo (airplanerescue-assets), never to the game repo.

One hangar from files or folders:
    python3 tools/push_hangars.py "C:/models/quonset" --name quonset --source "CGTrader order 123" --licence "royalty free, games ok"
    python3 tools/push_hangars.py hangar.fbx textures/ --name steel-hangar
Several at once: a folder whose children are the hangars (each file or sub-folder becomes one hangar named after it):
    python3 tools/push_hangars.py --batch ~/Downloads/hangars --source "Sketchfab, various" --licence unknown

Each hangar goes to hangars/<name>/ in the assets repo with a MANIFEST.json (what was added, size and sha256 of every file, where it
came from and under what licence: "unknown" if you do not say, and it will say so), one commit per hangar, then one push.
Nothing is changed in the game repo. Records the licence for docs/PROVENANCE.md, which must list a model before it ships.

Where the assets repo is: --assets DIR, else $AIRPLANERESCUE_ASSETS, else a sibling folder ../airplanerescue-assets, else
~/airplanerescue-assets. Clone it first if you have none:  git clone https://github.com/thaddeuswill/airplanerescue-assets
Safe by design: it refuses unless that clone's origin is airplanerescue-assets; refuses a dirty clone, a file of 100 MB or more (GitHub
rejects it; no Git LFS here), program files (.exe, .sh ...), a name that already exists (unless --replace) and a source inside the
assets clone. All checks run before anything is touched. It never forces a push.
Options: --dry-run (show the plan, change nothing), --no-push (commit only), --replace (overwrite an existing hangar of that name).
Quiet: full detail in logs/push_hangars_<date>.txt, failures and one summary line on screen."""
import argparse, datetime, hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quiet import ROOT, Report  # noqa: E402

REMOTE_RE = re.compile(r"airplanerescue-assets(\.git)?/?$", re.I)
HARD_BYTES = 100 * 1000 * 1000      # GitHub refuses a single file this big
WARN_BYTES = 50 * 1000 * 1000       # GitHub warns above this
SKIP_FILES = {".DS_Store", "Thumbs.db", "desktop.ini"}
SKIP_DIRS = {"__MACOSX"}
BLOCKED_EXT = {".exe", ".dll", ".msi", ".bat", ".cmd", ".sh", ".ps1", ".app", ".dmg", ".pkg", ".jar", ".com", ".scr"}


def slug(text: str) -> str:
    """A folder-safe hangar name: lower case letters, digits, - and _."""
    return re.sub(r"[^a-z0-9_-]+", "-", text.lower()).strip("-_")[:60]


def git(repo, *args):
    p = subprocess.run(["git", "-C", str(repo)] + list(args), capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def find_assets(explicit):
    cands = [explicit] if explicit else [os.environ.get("AIRPLANERESCUE_ASSETS"), str(Path(ROOT).parent / "airplanerescue-assets"),
                                         str(Path.home() / "airplanerescue-assets")]
    for c in cands:
        if c and (Path(c) / ".git").exists():
            return Path(c).resolve()
    return None


def walk(path: Path):
    """(file, relative path) for a file or every file under a folder. Skips symlinks, hidden folders and OS junk."""
    if path.is_symlink():
        return
    if path.is_file():
        yield path, Path(path.name)
    elif path.is_dir():
        for dirpath, dirnames, filenames in os.walk(path):
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith("."))
            for f in sorted(filenames):
                fp = Path(dirpath) / f
                if f in SKIP_FILES or f.startswith("._") or fp.is_symlink():
                    continue
                yield fp, fp.relative_to(path)


def plan_hangar(name: str, paths, assets: Path) -> dict:
    """What would be added for one hangar, and everything wrong with it."""
    files, problems, warns, seen = [], [], [], {}
    for p in paths:
        p = Path(p).expanduser()
        if not p.exists():
            problems.append("%s: %s does not exist" % (name, p))
            continue
        try:
            p.resolve().relative_to(assets)
            problems.append("%s: %s is inside the assets clone; give the folder where the files are now" % (name, p))
            continue
        except ValueError:
            pass
        for src, rel in walk(p):
            if rel in seen:
                problems.append("%s: two files would both be %s (%s and %s)" % (name, rel.as_posix(), seen[rel], src))
                continue
            seen[rel] = src
            size = src.stat().st_size
            if src.suffix.lower() in BLOCKED_EXT:
                problems.append("%s: %s is a program file (%s), refused" % (name, rel.as_posix(), src.suffix))
            elif size >= HARD_BYTES:
                problems.append("%s: %s is %.0f MB; GitHub refuses 100 MB or more" % (name, rel.as_posix(), size / 1e6))
            elif size >= WARN_BYTES:
                warns.append("%s: %s is %.0f MB" % (name, rel.as_posix(), size / 1e6))
            files.append((src, rel, size))
    if not files and not problems:
        problems.append("%s: no files found" % name)
    if not name:
        problems.append("a hangar needs a name made of letters, digits, - or _")
    return {"name": name, "files": files, "bytes": sum(f[2] for f in files), "problems": problems, "warns": warns}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def add_hangar(assets: Path, plan: dict, source: str, licence: str, replace: bool) -> str:
    """Copies one hangar in, writes its manifest and commits it. Returns "" or an error. Puts things back if it fails."""
    name = plan["name"]
    dest = assets / "hangars" / name
    existed = dest.exists()
    try:
        if existed:
            shutil.rmtree(dest)
        entries = []
        for src, rel, size in plan["files"]:
            target = dest / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)
            entries.append({"path": rel.as_posix(), "bytes": size, "sha256": sha256(target)})
        manifest = {"name": name, "added": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                    "source": source or "unknown", "licence": licence or "unknown", "files": entries,
                    "added_with": "tools/push_hangars.py"}
        (dest / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        rc, out = git(assets, "add", "-A", "--", "hangars/" + name)
        if rc:
            raise RuntimeError("git add failed: " + out)
        msg = "%s hangar candidate %s (%d files, %.1f MB)\n\nSource: %s\nLicence: %s\n\nAdded with tools/push_hangars.py." % (
            "Replace" if existed else "Add", name, len(entries), plan["bytes"] / 1e6, manifest["source"], manifest["licence"])
        rc, out = git(assets, "commit", "-q", "-m", msg)
        if rc:
            raise RuntimeError("git commit failed: " + out)
        return ""
    except Exception as e:  # leave the clone as it was
        git(assets, "reset", "-q")
        shutil.rmtree(dest, ignore_errors=True)
        if existed:
            git(assets, "checkout", "--", "hangars/" + name)
        git(assets, "clean", "-fdq", "--", "hangars/" + name)
        return "%s: %s" % (name, e)


def main() -> int:
    ap = argparse.ArgumentParser(description="Push hangar models to the private assets repo (see the file's docstring).")
    ap.add_argument("paths", nargs="*", help="files or folders that make up ONE hangar (with --name)")
    ap.add_argument("--name", help="the hangar's folder name (default: the file or folder name, when there is one path)")
    ap.add_argument("--batch", metavar="DIR", help="every file or folder directly inside DIR becomes its own hangar")
    ap.add_argument("--source", default="", help="where it came from (shop, URL, order number, author)")
    ap.add_argument("--licence", default="", help="the terms it comes under, as the seller or author states them")
    ap.add_argument("--assets", help="your clone of airplanerescue-assets")
    ap.add_argument("--dry-run", action="store_true", help="show the plan, change nothing")
    ap.add_argument("--no-push", action="store_true", help="commit in the assets clone but do not push")
    ap.add_argument("--replace", action="store_true", help="overwrite a hangar that already has this name")
    a = ap.parse_args()
    r = Report("push_hangars")

    if bool(a.batch) == bool(a.paths):
        r.fail("give either the files of one hangar (with --name) or --batch DIR, not both and not neither")
        return r.done("push_hangars")
    assets = find_assets(a.assets)
    if assets is None:
        r.fail("no assets clone found: git clone https://github.com/thaddeuswill/airplanerescue-assets then pass --assets <folder>")
        return r.done("push_hangars")
    rc, origin = git(assets, "remote", "get-url", "origin")
    if rc or not REMOTE_RE.search(origin):
        r.fail("%s: origin is '%s', not airplanerescue-assets: refusing to push hangars anywhere else" % (assets, origin))
        return r.done("push_hangars")

    plans = []
    if a.batch:
        d = Path(a.batch).expanduser()
        if not d.is_dir():
            r.fail("--batch %s is not a folder" % d)
            return r.done("push_hangars")
        for c in sorted(d.iterdir()):
            if c.name.startswith(".") or c.name in SKIP_FILES or c.name in SKIP_DIRS:
                continue
            plans.append(plan_hangar(slug(c.stem if c.is_file() else c.name), [c], assets))
    else:
        name = slug(a.name) if a.name else (slug(Path(a.paths[0]).expanduser().stem or Path(a.paths[0]).expanduser().name) if len(a.paths) == 1 else "")
        if not name:
            r.fail("several paths need --name (letters, digits, - or _)")
            return r.done("push_hangars")
        plans.append(plan_hangar(name, a.paths, assets))
    if not plans:
        r.fail("nothing to push: no hangars found")
        return r.done("push_hangars")

    names = [p["name"] for p in plans]
    for n in {n for n in names if names.count(n) > 1}:
        r.fail("two hangars would both be called '%s': rename one of the files or folders" % n)
    for p in plans:
        for line in p["problems"]:
            r.fail(line)
        if (assets / "hangars" / p["name"]).exists() and not a.replace and p["name"]:
            r.fail("%s: hangars/%s already exists in the assets repo (use --replace to overwrite it, or another --name)" % (p["name"], p["name"]))
    if r.failures:
        return r.done("push_hangars (nothing was changed)")

    total_files = sum(len(p["files"]) for p in plans)
    total_mb = sum(p["bytes"] for p in plans) / 1e6
    for p in plans:
        for line in p["warns"]:
            r.item("WARN " + line)
        r.item("hangar %s: %d files, %.1f MB" % (p["name"], len(p["files"]), p["bytes"] / 1e6))
        for src, rel, size in p["files"]:
            r.item("  %s  (%.2f MB)" % (rel.as_posix(), size / 1e6))
    unknown = ", ".join(n for n in names) if not (a.source and a.licence) else ""
    if a.dry_run:
        for p in plans:
            print("would add hangars/%s/ : %d files, %.1f MB%s" % (p["name"], len(p["files"]), p["bytes"] / 1e6, "".join("  [" + w + "]" for w in p["warns"])))
        return r.done("push_hangars dry run (%d hangar(s), %d files, %.1f MB; nothing changed)" % (len(plans), total_files, total_mb))

    rc, out = git(assets, "status", "--porcelain")
    if out.strip():
        r.fail("the assets clone has uncommitted changes; commit or stash them first: " + out.splitlines()[0])
        return r.done("push_hangars (nothing was changed)")
    rc, out = git(assets, "pull", "--ff-only", "-q")
    if rc:
        r.fail("could not update the assets clone (offline, or its history has diverged): " + out.splitlines()[-1] if out else "git pull failed")
        return r.done("push_hangars (nothing was changed)")

    done_names = []
    for p in plans:
        err = add_hangar(assets, p, a.source, a.licence, a.replace)
        if err:
            r.fail(err)
            break
        done_names.append(p["name"])
    pushed = False
    if done_names and not a.no_push and not r.failures:
        rc, out = git(assets, "push", "-q", "origin", "HEAD")
        if rc:
            r.fail("committed %d hangar(s) in %s but the push failed (%s); fix that and run 'git push' there" % (len(done_names), assets, out.splitlines()[-1] if out else "?"))
        else:
            pushed = True
    state = "pushed" if pushed else ("committed, not pushed (--no-push)" if a.no_push and done_names else "NOT pushed")
    note = "; source or licence not given (recorded as unknown)" if unknown and done_names else ""
    return r.done("push_hangars (%d of %d hangar(s), %d files, %.1f MB, %s%s)" % (len(done_names), len(plans), total_files, total_mb, state, note))


if __name__ == "__main__":
    sys.exit(main())
