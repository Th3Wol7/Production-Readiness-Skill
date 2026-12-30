"""Exercise dependency propagation and pruning against the actual installed command."""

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


def call(*args):
    p = subprocess.run(
        [sys.executable, "-B", skill / "scripts/engine.py", *args],
        cwd=root,
        check=False,
        capture_output=True,
    )
    assert p.returncode == 0, (p.stdout, p.stderr)
    assert b"PRIVATE" not in p.stdout + p.stderr
    return json.loads(p.stdout)


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "src/shop").mkdir(parents=True)
    (root / "src/shop/__init__.py").write_text("")
    (root / "src/shop/orders.py").write_text(
        "from .ledger import debit as apply\n\ndef checkout(): return apply()\n"
    )
    (root / "src/shop/ledger.py").write_text(
        "import sqlite3\ndef debit(): return sqlite3.connect('PRIVATE').commit()\n"
    )
    (root / "src/shop/feed.py").write_text(
        "from .orders import checkout\nimport csv\ndef send(out): csv.writer(out).writerow([checkout()])\n"
    )
    (root / "server.py").write_text(
        "import shop.orders as orders\n@app.get('/orders')\ndef read(): return orders.checkout()\n"
    )
    (root / "client.js").write_text("fetch('/orders')\n")
    (root / "preview.ts").write_text("import './client';\n")
    (root / "unrelated.py").write_text(
        "import argparse, logging\nlogging.info('PRIVATE')\nprint('unrelated')\n"
    )
    (root / "tests").mkdir()
    (root / "tests/side.py").write_text("from shop.orders import checkout\n")
    (root / "request.txt").write_text(
        "Change checkout in src/shop/orders.py to atomically debit stored records."
    )
    args = ["--task-file", "request.txt"]
    before = {x["id"] for x in call("scan")}
    assert {"cli.status", "logging.observation"} <= before
    report = call("impact", *args)
    assert report == call("impact", *args)
    links = {(e["from"], e["to"]) for e in report["edges"]}
    assert {
        ("server.py", "src/shop/orders.py"),
        ("client.js", "server.py"),
        ("src/shop/orders.py", "src/shop/ledger.py"),
        ("preview.ts", "client.js"),
    } <= links, links
    assert {"src/shop/feed.py", "src/shop/ledger.py", "preview.ts"} <= set(
        report["affected"]
    )
    assert not {"unrelated.py", "tests/side.py"} & set(report["affected"])
    rows = call("scan", *args)
    ids = {x["id"] for x in rows}
    assert {
        "storage.rollback",
        "storage.visibility",
        "export.csv-lines",
        "export.csv-quotes",
    } <= ids, ids
    assert not {"cli.status", "logging.observation"} & ids
    assert "cli.status" in {x["id"] for x in call("scan", *args, "--add", "cli")}
    (root / "src/shop/feed.py").write_text("import csv\ncsv.writer(out)\n")
    assert "export.csv-lines" not in {x["id"] for x in call("scan", *args)}
    (root / "src/shop/ledger.py").write_text("from .orders import checkout\n")
    assert "src/shop/ledger.py" in call("impact", *args)["affected"]
    (root / "src/shop/broken.py").write_text("def bad(:\n")
    assert "src/shop/broken.py" in call("impact", *args)["unparsed"]
    assert {x["id"] for x in call("scan")} <= {x["id"] for x in call("scan", *args)}
    assert not (root / ".readiness").exists()
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "pkg").mkdir()
    (root / "pkg/__init__.py").write_text("from .view import Reader\n")
    (root / "pkg/view.py").write_text("class Reader: pass\n")
    (root / "store.py").write_text("import sqlite3\nDB = 'PRIVATE'\n")
    (root / "formats.py").write_text(
        "import csv\ndef export(out): csv.writer(out).writerow([])\n"
    )
    (root / "Dockerfile").write_text('CMD ["python", "start.py"]\n')
    (root / "start.py").write_text(
        "from pkg import Reader as View\nfrom store import DB\nimport formats\nView([DB], renderer=formats.export)\n"
    )
    (root / "request.txt").write_text(
        "Add atomic POST accepting text/csv in pkg/view.py."
    )
    report = call("impact", *args)
    injected = {
        e["to"]
        for e in report["edges"]
        if e["from"] == "pkg/view.py"
        and e["kind"] == "injection"
        and e["site"] == "start.py"
        and e["line"] == 4
    }
    assert injected == {"store.py", "formats.py"}, report
    (root / "start.py").write_text(
        "from pkg import Reader\nimport store, formats\nReader()\n"
    )
    assert {"formats.py", "store.py"} <= set(call("impact", *args)["affected"])
    ids = {r["id"] for r in call("scan", *args)}
    assert {
        "import.csv-spaces",
        "export.csv-lines",
        "export.csv-quotes",
        "storage.rollback",
        "storage.visibility",
    } <= ids, ids
    (root / "writer.py").write_text("q = 'UPDATE customers SET country=?'\n")
    (root / "report.py").write_text("q = 'SELECT country FROM customers'\n")
    (root / "request.txt").write_text("Change writer.py")
    assert "report.py" in call("impact", *args)["consumers"]
    (root / "contract.md").write_text(
        "PRIVATE retries count attempts. Reject an outdated base."
    )
    (root / "pkg/view.py").write_text("class Reader: pass\nretry = True\n")
    (root / "start.py").write_text(
        "from pkg import Reader\nimport store\nfrom store import DB\nservice = DB()\nr = Reader(service)\n"
    )
    (root / "request.txt").write_text(
        "Update pkg/view.py per contract.md and ../outside.md"
    )
    report = call("impact", *args)
    assert report["documents"] == ["contract.md"]
    assert any(
        e["from"] == "pkg/view.py" and e["to"] == "store.py" for e in report["edges"]
    )
    ids = {r["id"] for r in call("scan", *args)}
    assert {"retry.attempts", "http.stale-write"} <= ids, ids
    (root / "contract.md").write_text("PRIVATE retries " * 5000)
    assert call("impact", *args)["documents"] == []
    (root / "pkg/view.py").write_text(
        "def lease(db): return db.execute('SELECT * FROM jobs')\n"
    )
    (root / "request.txt").write_text("Update routing in pkg/view.py")
    ids = {r["id"] for r in call("scan", *args)}
    assert {"queue.ack", "queue.duplicate"} <= ids, ids
    (root / "pkg/view.py").write_text("def page(): return 'pending'\n")
    assert not {"queue.ack", "queue.duplicate"} & {r["id"] for r in call("scan", *args)}
print("Dependency selection and conservative fallback passed")
