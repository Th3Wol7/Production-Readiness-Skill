"""Example of an independently defined, source-backed obligation pack."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

here = Path(__file__).resolve().parent
engine = here.parent / "skills/production-readiness/scripts/engine.py"
with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    (root / "tests").mkdir()
    presence = "--presence" in sys.argv
    probe = "tests/presence.py" if presence else "tests/observe.py"
    shutil.copyfile(here / "observe_sqlite.py", root / probe)

    def run(*args):
        return subprocess.check_output([sys.executable, "-B", engine, *args], cwd=root)

    run("init", "--add", "storage", "--add", "migration")
    file = root / ".readiness/obligations.json"
    plan = json.loads(file.read_bytes())
    for key in plan["decisions"]:
        plan["decisions"][key] = {"exclude": "In-memory read-only expression fixture, no stored transactions or schema changes."}
    plan["decisions"]["storage.empty-aggregate"] = {"expect": {"empty": True if presence else "", "unknown": False if presence else None}}
    plan["decisions"]["migration.json-blob"] = {"expect": {"legacy": 7}}
    file.write_text(json.dumps(plan))
    run("freeze", "--driver", probe)
    code = subprocess.call([sys.executable, "-B", engine, "run", "--driver", probe], cwd=root)
    if not code:
        run("verify")
    sys.exit(code)
