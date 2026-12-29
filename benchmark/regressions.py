"""Additional failures discovered during independent review."""

import subprocess
import sys
import unittest
from pathlib import Path

import test_gate


class Regressions(test_gate.Acceptance):
    def test_decision_observations(self):
        probe = self.root / "observe.py"
        probe.write_text("from pathlib import Path\nprint(Path('result').read_text())")
        self.checks[0].update(
            argv=[sys.executable, "observe.py"], cases={"short": [1], "full": [1]}
        )
        self.save()
        self.invoke("freeze", False)
        self.checks[0]["cases"]["full"] = [1, 2]
        self.save()
        self.invoke("freeze")
        output = self.root / "result"
        good = '{"full":[1,2],"short":[1]}'
        output.write_text(good)
        self.invoke("run")
        self.invoke("verify")
        for bad in (
            '{"short":[1],"full":[1]}',
            '{"short":[1]}',
            '{"short":[true],"full":[1,2]}',
            '{"short":[0],"short":[1],"full":[1,2]}',
            " " * 2048 + good,
            "OK",
        ):
            output.write_text(bad)
            self.invoke("run", False)
            self.invoke("verify", False)

    def test_require_decisions(self):
        args = [sys.executable, test_gate.GATE, "freeze", "--decisions"]
        result = subprocess.run(args, cwd=self.root, capture_output=True, check=False)
        self.assertIn(b"paired cases", result.stderr)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.plan.parent / "lock.json").exists())
        self.checks[0]["cases"] = {"small": 1, "large": 2}
        self.save()
        subprocess.run(args, cwd=self.root, check=True)

    def test_missing_or_repeated_probe(self):
        self.checks[0]["argv"] = [sys.executable, "--version"]
        self.save()
        self.invoke("freeze", False)
        self.checks[0]["argv"] = self.checks[1]["argv"]
        self.save()
        self.invoke("freeze", False)

    def test_excluded_probe(self):
        (self.plan.parent / "probe.py").write_text("raise SystemExit(0)")
        self.checks[0]["argv"][1] = ".readiness/probe.py"
        self.save()
        self.invoke("freeze", False)

    def test_evidence_edit_and_overlap(self):
        self.passed()
        state = self.plan.parent
        marker = state / "running"
        marker.mkdir()
        self.invoke("run", False)
        self.invoke("verify", False)
        marker.rmdir()
        self.invoke("verify")
        with (state / "evidence.json").open("ab") as report:
            report.write(b" ")
        self.invoke("verify", False)

    def test_installer_preserves_edits(self):
        installer = Path(__file__).resolve().parents[1] / "install.py"
        args = [sys.executable, installer, self.root]
        subprocess.run(args, check=True)
        subprocess.run(args, check=True)
        skill = self.root / "production-readiness/SKILL.md"
        skill.write_text("local")
        self.assertNotEqual(
            subprocess.run(args, check=False, capture_output=True).returncode, 0
        )
        self.assertEqual(skill.read_text(), "local")


if __name__ == "__main__":
    unittest.main()
