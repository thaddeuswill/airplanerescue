"""Quiet reporting for tools: the full per-item report goes to logs/<script>_<date>.txt, the
terminal gets only failures and one summary line. Import with
`sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))` (Blender scripts need that)."""
import datetime
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Report:
    def __init__(self, script: str):
        os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
        self.path = os.path.join(ROOT, "logs", "%s_%s.txt" % (script, datetime.date.today().isoformat()))
        self._f = open(self.path, "a", encoding="utf-8")
        self.items = 0
        self.failures = 0

    def item(self, line: str) -> None:
        """One line of detail. Log only."""
        self.items += 1
        self._f.write(line + "\n")

    def fail(self, line: str) -> None:
        """A failure: logged and printed."""
        self.items += 1
        self.failures += 1
        self._f.write("FAIL " + line + "\n")
        print("FAIL " + line)

    def done(self, what: str) -> int:
        """The one summary line. Returns the exit code (1 if anything failed)."""
        self._f.close()
        print("%s: %d item(s), %d failure(s). Log: %s" % (what, self.items, self.failures, os.path.relpath(self.path, ROOT)))
        return 1 if self.failures else 0
