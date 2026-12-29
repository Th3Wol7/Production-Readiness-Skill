"""Run the same engine oracle with two existing isolated interpreters."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

here = Path(__file__).resolve().parent
engine = here.parent / "skills/production-readiness/scripts/engine.py"
before, after = [Path(name).resolve() for name in sys.argv[1:]]


def expected(skips):
    keep = [n for n in range(16) if n + 1 not in skips]
    return [keep[i:i + 2] for i in range(0, len(keep), 2)]


with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    (root / "tests").mkdir()
    driver = "tests/observe.py"
    shutil.copyfile(here / "observe_history.py", root / driver)

    def call(py, *args, status=0):
        p = subprocess.run([py, "-B", engine, *args], cwd=root, capture_output=True, timeout=210)
        if p.returncode != status:
            raise RuntimeError((args, p.stdout, p.stderr))
        return json.loads(p.stdout)

    call(before, "init")
    path = root / ".readiness/obligations.json"
    plan = json.loads(path.read_bytes())
    plan["decisions"] = {
        "local.derived": {"expect": {"@cache.json": [False, False]}},
        "local.headers": {"expect": {"@headers.json": ["first", "second"]}},
        "local.chunks": {"expect": {"@chunks.json": expected([6])}},
        "local.control": {"expect": {"@comparison.json": expected([1, 4, 5, 8])}},
    }
    path.write_text(json.dumps(plan))
    call(before, "freeze", "--driver", driver)
    original = call(before, "run", "--driver", driver, status=1)
    assert original == {"failed": ["local.chunks", "local.derived", "local.headers"]}, original
    print(original)
    call(after, "run", "--driver", driver)
    print(call(after, "verify"))
