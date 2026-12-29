"""Offline history integrity, signal specificity and engine retrieval contracts."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile

repo = Path(__file__).resolve().parents[1]
skill = repo / "skills/production-readiness"
sys.path.insert(0, str(skill / "scripts"))
import catalog
import history

cases, cards, weights = history.load()
assert len(cases) >= 5000 and len(cards) >= 100
assert len(set(x[0] for x in cases.values())) >= 20
assert len(set(x[1] for x in cards)) == len(cards)
assert all(x[0].split(".")[0] in catalog.MATCH for x in cards)
assert not set(catalog.GATES) - set(catalog.load())
assert weights and min(weights.values()) > 0
fixture = dict(sources={"a": "team/project/v1/log.md"}, cases=[["a", 3, "12", ["abc", "def", "ghi"]]])
samples = [["cli.issue", "a:3", "abc", "A concrete example with an independent observable check."]]
history.validate(fixture, samples)
for mutation in ("path", "duplicate", "anchor", "empty", "tags"):
    data, probes = copy.deepcopy((fixture, samples))
    if mutation == "path":
        data["sources"]["a"] = "team/repo/tag/../path"
    if mutation == "duplicate":
        data["cases"] *= 2
    if mutation == "anchor":
        probes[0][1] = "a:5"
    if mutation == "empty":
        probes.clear()
    if mutation == "tags":
        data["cases"][0][-1] = ["abc", "def", "ghi;"]
    try:
        history.validate(data, probes)
    except ValueError:
        continue
    raise AssertionError(mutation)


def call(*args, valid=True):
    proc = subprocess.run([sys.executable, "-B", skill / "scripts/engine.py", *args],
                          capture_output=True, cwd=root)
    assert not proc.returncode if valid else proc.returncode
    assert b"PRIVATE" not in proc.stdout + proc.stderr
    return json.loads(proc.stdout) if valid else None


with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    (root / "vendored").mkdir()
    (root / "vendored/cache.py").write_text("import sqlite3\n")
    (root / "main.py").write_text("from datetime import datetime\nimport argparse\n# timezone\n")
    assert [r["id"] for r in call("scan")] == ["cli.status"]
    explicit = call("scan", "--add", "storage")
    assert "storage.backup" in {r["id"] for r in explicit}
    assert not call("suggest", "--terms", "broker startup")["experiments"]
    (root / "worker.py").write_text("broker = 'PRIVATE'\nstartup = True\n")
    results = call("suggest", "--terms", "broker startup")
    assert results["experiments"][0]["id"] == "retry.startup"
    assert results["experiments"][0]["evidence"] == ["worker.py:1", "worker.py:2"]
    assert len(results["release_leads"]) <= 5
    assert results == call("suggest", "--terms", "startup broker")
    found = call("lookup", "--terms", "broker restart")
    assert found["release_leads"] and all("#L" in r["source"] for r in found["release_leads"])
    assert not call("lookup", "--terms", "zzzonexistent")["experiments"]
    call("lookup", valid=False)
    call("scan", "--terms", "retry", valid=False)
    (root / "db.py").write_text("import sqlite3\nconn.execute('select group_concat(name) from t')\n")
    assert {r["id"] for r in call("scan")} == {"cli.status", "storage.visibility", "storage.empty-aggregate"}
    assert not (root / ".readiness").exists()
print("Historical references, experiments, selection and retrieval passed")
