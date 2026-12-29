"""Check regression detection against independently recorded behavior."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

script = Path(__file__).resolve().parents[1] / "skills/production-readiness/scripts/retain.py"
with TemporaryDirectory() as temp:
    root = Path(temp)
    base = root / "before.json"
    after = root / "after.json"
    old = {"upload": True, "resume": True, "retry": False}
    base.write_text(json.dumps(old))

    def check(data, code):
        after.write_text(json.dumps(data))
        result = subprocess.run(
            [sys.executable, "-B", script, base, after], capture_output=True
        )
        assert result.returncode == code, result.stderr
        return result.stdout

    check(old, 0)
    check(dict(old, retry=True, inspect=True), 0)
    assert b"resume" in check(dict(old, resume=False), 1)
    check({"upload": True, "retry": True}, 1)
    check(dict(old, retry=1), 2)
    check({}, 2)
    check(dict(old, extra=False), 1)
    base.write_text('{"e":true,"e":false}')
    check(old, 2)
    base.write_text('{"e":false}')
    check(old, 2)
    base.write_text(json.dumps(old))
    check(dict(old, retry=True), 0)
    assert subprocess.call([sys.executable, "-B", script, base, base]) == 2
print("Known-good controls passed")
