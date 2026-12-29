"""Exercise the release coverage check through its public command."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

script = Path(__file__).resolve().parents[1] / "skills/production-readiness/scripts/contrasts.py"
with TemporaryDirectory() as tmp:
    plan, results = (Path(tmp) / p for p in ("plan.json", "results.json"))
    row = dict(base={"items": [1]}, equivalent={"items": [1]}, changed={"items": [2]}, incomplete=None)
    plan.write_text(json.dumps({"first": row, "second": row}))

    def check(actual, ok=False):
        results.write_text(json.dumps(actual))
        run = subprocess.run([sys.executable, script, plan, results], capture_output=True)
        assert run.returncode == (0 if ok else 1), run.stderr
        assert b"items" not in run.stdout + run.stderr

    check({"first": row, "second": row}, True)
    check({"first": row})
    check({"first": row, "second": row, "third": row})
    check({"first": row, "second": {**row, "changed": {"items": [3]}}})
    for bad in ['{"first":1,"first":2}', 'NaN', '[]', '{']:
        results.write_text(bad)
        assert subprocess.call([sys.executable, script, plan, results]) == 1
    assert subprocess.call([sys.executable, script, plan, plan]) == 1
    for update in [dict(changed=row["base"]), dict(incomplete=False),
                   dict(equivalent={"items": [True]}), dict(base=None)]:
        check({"first": row, "second": {**row, **update}})
    check({"first": row, "second": {}})
    plan.write_text(json.dumps({"first": {**row, "changed": row["base"]}}))
    check(json.loads(plan.read_text()))
    plan.write_text("{}")
    check({})
print("Contrast coverage passed")
