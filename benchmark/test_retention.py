"""Selector contract across every topic, including features absent from the tree."""
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/production-readiness/scripts"))
import catalog

cases = {
    "A JSON API for floating point measurements.": "api.encoding api.nonfinite",
    "Revalidate offline cache entries with language variants.": "cache.revalidate cache.variant",
    "A batch CLI command must print results on stdout.": "cli.batch cli.status cli.streams",
    "Use a canary before expanding a deployment.": "deployment.stages",
    "Import and export CSV tables.": "export.csv-lines export.csv-quotes import.csv-spaces",
    "Write a durable replacement file.": "files.replace files.flush",
    "Support HEAD, 204 and conditional updates.": "http.head-length http.no-content http.stale-write",
    "Correlate event timestamps and trace spans in telemetry.": "logging.observation logging.span",
    "Database upgrade of old JSON blobs, default columns and downgrade support.":
        "migration.json-blob migration.default migration.downgrade storage.backup",
    "Split payments with currency rounding.": "money.exact money.round",
    "Pagination via cursors with variable page size.": "pagination.empty pagination.resize pagination.negative",
    "Deliver queued messages to a broker.": "queue.ack queue.duplicate",
    "Bound retries with a shared budget.": "retry.attempts retry.budget",
    "Atomic database transfer with aggregate queries.": "storage.rollback storage.visibility storage.empty-aggregate",
    "Schedule by local time across DST.": "time.fold time.gap",
    "Interactive forms with validation errors.": "ui.field-errors ui.focus",
}
rules = catalog.load()
assert {k for names in cases.values() for k in names.split()} == rules.keys()
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    for request, targets in cases.items():
        actual = catalog.scoped(root, [], rules, request)
        assert set(targets.split()) <= actual.keys() <= rules.keys(), (request, actual)
    (root / "service.py").write_text(
        "import argparse, sqlite3, logging, csv\n"
        "logging.info('ready')\ncsv.writer(stream)\nprint('ok')\n"
        "conn.execute('SELECT AVG(amount) FROM receipts')\n"
    )
    baseline = catalog.select(root, [], rules)
    assert len(baseline) >= 6
    for request in cases:
        for added in ([], ["storage", "cli"]):
            old = catalog.select(root, added, rules)
            new = catalog.scoped(root, added, rules, request)
            assert old.keys() <= new.keys() <= rules.keys()
            for key, refs in old.items():
                assert set(refs) <= set(new[key])
print("All 38 rule targets and source references retained")
