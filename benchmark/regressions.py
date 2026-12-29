"""Additional failures discovered during independent review."""

from pathlib import Path
import subprocess
import sys
import unittest
import test_gate


class Regressions(test_gate.Acceptance):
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
        self.assertNotEqual(subprocess.run(args, capture_output=True).returncode, 0)
        self.assertEqual(skill.read_text(), "local")


if __name__ == "__main__":
    unittest.main()
