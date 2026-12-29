"""Independent black-box acceptance tests. Each CLI call starts a new process."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

GATE = (
    Path(__file__).resolve().parents[1] / "skills/production-readiness/scripts/gate.py"
)
AREAS = {"journey", "data", "access", "failure", "operations", "release"}
PROBE = """import json, os, sys
from pathlib import Path
check = sys.argv[1]
with open(os.environ["TRACE_FILE"], "a", encoding="utf8") as log:
    print(check, file=log)
print("Checked", check)
rules = json.loads(Path("app.json").read_text())
sys.exit(1 if check in rules["broken"] or os.getenv("FAIL_CHECK") == check else 0)
"""


class Acceptance(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="release test ")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "app"
        self.root.mkdir()
        self.trace = self.root.parent / "executions.txt"
        self.plan = self.root / ".readiness/plan.json"
        self.source = self.root / "app.json"
        self.source.write_text('{"broken":[]}')
        (self.root / "probe.py").write_text(PROBE)
        self.invoke("init")
        self.spec = json.loads(self.plan.read_text(encoding="utf8"))
        self.checks = self.spec["checks"]
        self.assertLessEqual(AREAS, {c["area"] for c in self.checks})
        for c in self.checks:
            c["expect"] = (
                f"{c['area']} returns the expected test response for {c['id']}"
            )
            c["argv"] = [sys.executable, "probe.py", c["id"]]
        self.save()

    def save(self):
        self.plan.write_text(json.dumps(self.spec), encoding="utf8")

    def invoke(self, verb, ok=True, fail=""):
        result = subprocess.run(
            [sys.executable, str(GATE), verb],
            cwd=self.root,
            env=dict(os.environ, TRACE_FILE=str(self.trace), FAIL_CHECK=fail),
            capture_output=True,
            text=True,
            timeout=45,
        )
        output = result.stdout + result.stderr
        self.assertNotIn("Traceback (most recent call last)", output)
        self.assertEqual(result.returncode == 0, ok, f"{verb}: {output}")

    def assert_all_executed(self):
        self.assertCountEqual(
            self.trace.read_text(encoding="utf8").splitlines(),
            [c["id"] for c in self.checks],
        )
        self.trace.unlink()

    def passed(self):
        self.invoke("freeze")
        self.invoke("run")
        self.assert_all_executed()
        self.invoke("verify")

    def test_complete_and_repeatable(self):
        before = self.plan.read_bytes()
        self.invoke("init", False)
        self.assertEqual(before, self.plan.read_bytes())
        self.passed()
        self.invoke("run")
        self.assert_all_executed()
        self.invoke("verify")
        self.assertEqual(before, self.plan.read_bytes())

    def test_unfrozen_or_missing_evidence(self):
        self.invoke("run", False)
        self.invoke("verify", False)
        self.invoke("freeze")
        self.invoke("verify", False)
        self.assertFalse(self.trace.exists())

    def test_incomplete_or_ambiguous_contract(self):
        for area in sorted(AREAS):
            with self.subTest(area=area):
                self.spec["checks"] = [c for c in self.checks if c["area"] != area]
                self.save()
                self.invoke("freeze", False)
        self.spec["checks"] = self.checks + [self.checks[0]]
        self.save()
        self.invoke("freeze", False)
        self.spec["checks"] = self.checks
        for key, value in (("argv", []), ("expect", "  "), ("id", "")):
            with self.subTest(key=key):
                previous = self.checks[0][key]
                self.checks[0][key] = value
                self.save()
                self.invoke("freeze", False)
                self.checks[0][key] = previous

    def test_failures_in_every_area(self):
        self.passed()
        for area in sorted(AREAS):
            with self.subTest(area=area):
                check = next(c for c in self.checks if c["area"] == area)
                self.invoke("run", False, fail=check["id"])
                self.assert_all_executed()
                self.invoke("verify", False)
        self.invoke("run")
        self.invoke("verify")

    def test_source_drift(self):
        self.passed()
        self.source.write_text(json.dumps({"broken": [self.checks[0]["id"]]}))
        self.invoke("verify", False)
        self.invoke("run", False)
        self.invoke("verify", False)

    def test_contract_drift(self):
        self.passed()
        self.checks[0]["expect"] = "A different requirement"
        self.save()
        self.invoke("verify", False)
        self.invoke("run", False)
        self.invoke("verify", False)


if __name__ == "__main__":
    unittest.main(verbosity=2)
