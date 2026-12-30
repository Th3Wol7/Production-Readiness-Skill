"""Keep implementation details of a dependency out of unrelated operations."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

skill = (
    Path(sys.argv[1]).resolve()
    if len(sys.argv) > 1
    else Path(__file__).resolve().parents[1] / "skills/production-readiness"
)

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "Dockerfile").write_text('CMD ["python","app.py"]')
    (root / "app.py").write_text("""import sqlite3, json
from helper import render
@app.post('/orders')
def edit():
    if match:
        db.execute("BEGIN IMMEDIATE")
    return render(json.loads(row[0]))
""")
    (root / "helper").mkdir()
    (root / "helper/__init__.py").write_text("""import os, argparse
def render(x): return x
def maintenance():
    os.fsync(fd)
    os.replace(a,b)
    if isinstance(x, bytes): return 204
    return float(x)
""")

    def run(task, *flags):
        (root / "task.txt").write_text(task)
        return json.loads(
            subprocess.check_output(
                [
                    sys.executable,
                    "-B",
                    skill / "scripts/engine.py",
                    "scan",
                    "--task-file",
                    "task.txt",
                    *flags,
                ],
                cwd=root,
            )
        )

    task = "POST /orders accepts split payments in whole cents. Keep existing command conventions across container replacement."
    selected = {row["id"] for row in run(task)}
    assert "storage.visibility" in selected
    assert not selected & {
        "http.stale-write",
        "http.no-content",
        "migration.json-blob",
        "api.nonfinite",
        "money.round",
        "files.replace",
        "files.flush",
        "cli.status",
    }, selected
    assert "http.stale-write" in {row["id"] for row in run(task, "--add", "http")}
    assert {"money.round", "money.exact"} <= {
        row["id"]
        for row in run("Calculate split payments with percentage discounts in cents.")
    }
    assert {"cli.status"} <= {
        row["id"] for row in run("Fix command line exit code for invalid CSV.")
    }
    (root / "helper/__init__.py").write_text(
        "def put(env): return env.get('HTTP_IF_MATCH')\n"
    )
    assert "http.stale-write" in {
        row["id"]
        for row in run("Enforce exclusive access on DAV write updates to app.py")
    }
    (root / "app.py").write_text("import helper\nbox['rev'] += 1\n")
    assert "http.stale-write" in {
        row["id"] for row in run('POST /move takes {"rev":0}')
    }
print("Operation and dependency isolation passed")
