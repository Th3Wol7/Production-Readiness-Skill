import subprocess
import sys
import tempfile
from pathlib import Path

script = (
    Path(__file__).resolve().parents[1]
    / "skills/production-readiness/scripts/finish.py"
)
with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    app = root / "build.py"

    def check(action, ok, *extra):
        run = subprocess.run(
            [sys.executable, script, action, "--", sys.executable, "build.py", *extra],
            cwd=root,
            capture_output=True,
            check=False,
        )
        if (run.returncode == 0) != ok:
            raise AssertionError(run.stderr)

    app.write_text("pass")
    check("verify", False)
    check("run", True)
    check("verify", True)
    check("verify", False, "changed")
    app.write_text("raise SystemExit(1)")
    check("verify", False)
    check("run", False)
    app.write_text("pass")
    check("verify", False)
    app.write_text("from pathlib import Path; Path('late.ts').touch()")
    check("run", False)
    check("verify", False)
