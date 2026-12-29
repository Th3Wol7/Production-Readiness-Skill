"""Exercise the command on synthetic fulfillment records."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class Handoffs(unittest.TestCase):
    def test_contract(self):
        command = (
            Path(__file__).resolve().parents[1]
            / "skills/production-readiness/scripts/handoffs.py"
        )
        with tempfile.TemporaryDirectory() as tmp:

            def check(records, status, *options):
                paths = []
                for i, rows in enumerate(records):
                    path = Path(tmp) / str(i)
                    path.write_text(
                        json.dumps(rows) if isinstance(rows, list) else rows,
                        encoding="utf-8",
                    )
                    paths.append(path)
                run = subprocess.run(
                    [sys.executable, command, *paths, *options, "--key", "order"],
                    capture_output=True,
                    check=False,
                    text=True,
                )
                self.assertEqual(run.returncode, status, run.stderr)
                self.assertNotIn("private", run.stdout + run.stderr)
                return json.loads(run.stdout) if run.stdout else None

            a = {"order": "private", "item": {"size": 1}}
            b = {"order": "private", "item": {"size": 2}}
            pair = [a, b]
            self.assertEqual(check([pair], 0, "--fixture-only")["ambiguous_keys"], 1)
            check([pair, [b, a], pair], 0)
            result = check([pair, pair, [a], [b, b], [a, b, b], []], 1)
            self.assertEqual(
                [(x["missing"], x["extra"]) for x in result["readbacks"]],
                [(0, 0), (1, 0), (1, 1), (0, 1), (2, 0)],
            )
            check([pair, [a, {"order": "private", "item": {"size": True}}]], 1)
            for bad in [
                [],
                [a, a],
                [{"item": 1}],
                [{"order": None}],
                "{}",
                '[{"order":1,"order":2}]',
            ]:
                check([bad], 2, "--fixture-only")
            check([pair, "{}"], 2)
            check([pair], 2)
            check([pair, pair], 2, "--fixture-only")
            check([pair], 2, str(Path(tmp) / "0"))


if __name__ == "__main__":
    unittest.main()
