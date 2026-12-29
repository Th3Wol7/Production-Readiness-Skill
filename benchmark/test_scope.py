"""Task scope must separate operations, recover absent edges and fail closed on stale input."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

skill = Path(__file__).resolve().parents[1] / "skills/production-readiness"
if len(sys.argv) > 1:
    skill = Path(sys.argv[1]).resolve()


def run(*args, ok=True):
    result = subprocess.run([sys.executable, "-B", skill / "scripts/engine.py", *args],
                            capture_output=True, cwd=root)
    assert (result.returncode == 0) == ok, (args, result.stderr)
    assert b"PRIVATE" not in result.stdout + result.stderr
    return json.loads(result.stdout) if ok else None


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "app.py").write_text("import sqlite3, argparse, logging, csv\ncsv.writer(out)\nlogging.info(1)\n")
    task = root / "request.txt"
    flag = ["--task-file", task]
    broad = {row["id"] for row in run("scan")}
    assert {"storage.visibility", "cli.status", "logging.observation"} <= broad
    for request, include, exclude in [
        ("Export arbitrary SQL results to CSV, preserving NULL and empty strings.",
         {"export.csv-lines", "export.csv-quotes", "storage.empty-aggregate"}, {"cli.status", "storage.visibility"}),
        ("Add a command to atomically move rows. Require an account. Print the count.",
         {"cli.status", "cli.streams", "cli.batch", "storage.rollback", "storage.visibility"}, {"logging.observation"}),
        ("Expose a JSON API accepting conditional writes with If-Match.",
         {"api.encoding", "http.stale-write"}, {"export.csv-lines", "cli.status"}),
        ("Publish a replacement file only after the build succeeds.",
         {"files.replace"}, {"storage.visibility"}),
        ("Acknowledge queued messages only after processing. Redelivery is possible.",
         {"queue.ack", "queue.duplicate"}, {"cli.status"}),
        ("Resolve nonexistent and repeated local times in a named timezone.",
         {"time.fold", "time.gap"}, {"storage.visibility"}),
        ("Keep multiline CSV fields during download. Do not add a CLI.",
         {"export.csv-lines"}, {"cli.status"}),
    ]:
        task.write_text(request)
        rows = run("scan", *flag)
        ids = [row["id"] for row in rows]
        assert broad <= set(ids) and len(ids) == len(set(ids))
        found = {r["id"] for r in rows if r["priority"] == "requested"}
        assert ids[:len(found)] == [key for key in ids if key in found]
        assert include <= found and not exclude & found, (request, found)
    task.write_text("Unfamiliar vocabulary only")
    assert {row["id"] for row in run("scan", *flag)} == broad
    task.write_text("")
    run("scan", *flag, ok=False)
    task.write_text("Publish a replacement file. PRIVATE")
    run("init", *flag, "--add", "cli")
    plan = root / ".readiness/obligations.json"
    assert b"PRIVATE" not in plan.read_bytes()
    doc = json.loads(plan.read_bytes())
    assert broad | {"cli.batch", "files.replace"} <= doc["decisions"].keys()
    for k in doc["decisions"]:
        doc["decisions"][k] = {"expect": {k: True}}
    plan.write_text(json.dumps(doc))
    driver = root / "measure.py"
    driver.write_text("print(" + repr(json.dumps({k: True for k in doc["decisions"]})) + ")")
    run("freeze", "--driver", driver.name)
    run("run", "--driver", driver.name)
    run("verify")
    task.write_text("A different task")
    run("verify", ok=False)
    run("run", "--driver", driver.name, ok=False)
print("Scope selection, fallback, explicit coverage and drift checks passed")
