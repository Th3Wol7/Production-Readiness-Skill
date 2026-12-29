"""Verify independent discovery and retention through the installed command."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

scripts = Path(__file__).resolve().parents[1] / "skills/production-readiness/scripts"
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "a.py").write_text("key = value.casefold()")
    (root / "test_fake.py").write_text("SELECT LIKE ")
    (root / "b.ts").write_text("items.slice(0, 5)")
    (root / "db.sql").write_text("INSERT OR IGNORE INTO events VALUES (1)")
    (root / "README.md").write_text("SELECT LIKE ")

    def scan():
        return subprocess.check_output([sys.executable, "-B", scripts / "sweep.py"], cwd=root)

    raw = scan()
    assert raw == scan()
    families = json.loads(raw)
    assert {"identity", "selection", "writes"} <= families.keys()
    assert b"fake" not in raw and b"README" not in raw and b"VALUES" not in raw
    (root / "scan.json").write_bytes(raw)
    row = {"base": 1, "equivalent": 1, "changed": 2, "incomplete": None}
    rows = {key + "/first": row for key in families}
    previous = {"identity/old": row}
    (root / "old.json").write_text(json.dumps(previous))

    def verify(data, ok=False):
        for path in ("plan.json", "results.json"):
            (root / path).write_text(json.dumps(data))
        result = subprocess.run(
            [sys.executable, "-B", scripts / "contrasts.py", "plan.json", "results.json",
             "--inventory", "scan.json", "--previous", "old.json"],
            cwd=root, capture_output=True,
        )
        assert result.returncode == (0 if ok else 1), result.stderr

    verify(rows)
    verify(previous)
    verify({**rows, "identity/old": {**row, "changed": 3}})
    verify({**rows, **previous}, True)
    (root / "scan.json").write_text("{}")
    verify({**rows, **previous})
print("Discovery and retention passed")
