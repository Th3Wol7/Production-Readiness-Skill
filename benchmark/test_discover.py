import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = (
    Path(__file__).resolve().parents[1]
    / "skills/production-readiness/scripts/discover.py"
)


class Discovery(unittest.TestCase):
    def test_external_promises(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "api").mkdir()
            (root / "api/handler.py").write_text('route("/find", payload["name"])')
            (root / "old").mkdir()
            (root / "old/client.ts").write_text(
                'send("/save", {"label": 1})\nsend("/find", {"name": 1})'
            )
            (root / "sample.json").write_text('{"revision":2}')
            (root / ".env").write_text('{"private":1}')
            args = [sys.executable, TOOL]
            out = subprocess.run(
                [*args, "api"], cwd=root, capture_output=True, text=True, check=True
            ).stdout
            for text in (
                "/save old/client.ts:1",
                "label old/client.ts:1",
                "revision sample.json:1",
            ):
                self.assertIn(text, out)
            for text in ("private", "/find", "name old/"):
                self.assertNotIn(text, out)
            for path in (".", "..", "absent"):
                self.assertNotEqual(
                    subprocess.run(
                        [*args, path], cwd=root, capture_output=True, check=False
                    ).returncode,
                    0,
                )


if __name__ == "__main__":
    unittest.main()
