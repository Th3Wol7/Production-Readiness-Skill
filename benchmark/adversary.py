"""Run with python adversary.py /absolute/path/to/gate.py."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


PROBE = """
import os
import sys
from pathlib import Path

target = Path("app.txt")
if os.getenv("CHANGE") == sys.argv[1]:
    target.write_text("broken")
print("checked", sys.argv[1])
sys.exit(7 if os.getenv("FAIL_CHECK") == sys.argv[1] else 0)
"""


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="release checks ")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "app.txt"
        self.source.write_text("stable")
        (self.root / "probe.py").write_text(PROBE)
        self.gate("init")
        self.file = self.root / ".readiness" / "plan.json"
        self.plan = json.loads(self.file.read_text(encoding="utf-8"))
        self.checks = self.plan["checks"]
        for check in self.checks:
            check["argv"] = [sys.executable, "probe.py", check["id"]]
            check["expect"] = f"Validate {check['area']} against release fixture"
        self.save()

    def save(self):
        self.file.write_text(json.dumps(self.plan), encoding="utf-8")

    def gate(self, command, success=True, **env):
        result = subprocess.run(
            [sys.executable, str(GATE), command],
            cwd=self.root,
            capture_output=True,
            timeout=45,
            env={**os.environ, **env},
        )
        self.assertEqual(
            result.returncode == 0,
            success,
            f"{command} returned {result.returncode}: {result.stdout} {result.stderr}",
        )

    def green(self):
        for command in ("freeze", "run", "verify"):
            self.gate(command)

    def test_repeated_verification(self):
        self.green()
        self.gate("verify")

    def test_failed_rerun_replaces_old_pass(self):
        self.green()
        self.gate("run", False, FAIL_CHECK=self.checks[0]["id"])
        self.gate("verify", False)

    def test_repeated_id(self):
        self.checks[-1]["id"] = self.checks[0]["id"]
        self.save()
        self.gate("freeze", False)

    def test_whitespace_expectation(self):
        self.checks[0]["expect"] = "  "
        self.save()
        self.gate("freeze", False)

    def test_mid_run_source_change(self):
        self.gate("freeze")
        self.gate("run", False, CHANGE=self.checks[-1]["id"])
        self.gate("verify", False)

    def test_changed_plan_cannot_reuse_results(self):
        self.green()
        self.checks[0]["expect"] += " with stronger guarantees"
        self.save()
        self.gate("verify", False)

    def test_preserved_timestamp_and_length(self):
        self.green()
        meta = self.source.stat()
        self.source.write_text("broken")
        os.utime(self.source, ns=(meta.st_atime_ns, meta.st_mtime_ns))
        self.gate("verify", False)

    def test_added_hidden_config(self):
        self.green()
        (self.root / ".runtime.toml").write_text("online = false")
        self.gate("verify", False)

    def test_deleted_probe(self):
        self.green()
        (self.root / "probe.py").unlink()
        self.gate("verify", False)

    def test_no_run(self):
        self.gate("freeze")
        self.gate("verify", False)


if __name__ == "__main__":
    GATE = Path(sys.argv.pop(1)).resolve(strict=True)
    unittest.main(verbosity=2)