import subprocess
import sys
import tempfile
from pathlib import Path

script = (
    Path(__file__).resolve().parents[1]
    / "skills/production-readiness/scripts/preserve.py"
)
with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)

    def check(code, expected, ok):
        (root / "a").write_bytes(b"original")
        (root / "b").write_bytes(b"prior")
        result = subprocess.run(
            [
                sys.executable,
                script,
                "--keep",
                "a",
                "--keep",
                "b",
                "--exit",
                str(expected),
                "--",
                sys.executable,
                "-c",
                "from pathlib import Path; " + code,
            ],
            cwd=root,
            capture_output=True,
            check=False,
        )
        if (result.returncode == 0) != ok:
            raise AssertionError(result.stderr)

    check("Path('c').write_bytes(b'copy')", 0, True)
    check("raise SystemExit(2)", 2, True)
    check("raise SystemExit(1)", 2, False)
    check("Path('b').unlink()", 0, False)
    check("Path('a').write_bytes(b'replaced'); raise SystemExit(2)", 2, False)
    check("Path('a').replace('b')", 0, False)
