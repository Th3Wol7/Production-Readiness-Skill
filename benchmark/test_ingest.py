"""Exercise the collector offline, including failed refresh and retention."""

import copy
import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ingest


def rejected(call):
    try:
        call()
    except ValueError:
        return
    raise AssertionError("Accepted invalid input")


def batch(repo, page, head):
    stamp = "2025-01-03T12:23:45Z"
    sha = "a" * 40
    if repo != "django/django":
        return [[sha, 2, stamp, "Fix a duplicate merge entry"]]
    if page == 1:
        assert head is None
        return [
            [sha, 1, stamp, "Fix duplicate task scheduling after retry"],
            ["b" * 40, 1, stamp, "Fix duplicate task scheduling after retry"],
            ["c" * 40, 1, stamp, "Fix docs for an unavailable worker"],
            ["d" * 40, 1, stamp, "Fix user instructions for task dispatch"],
            ["e" * 40, 1, stamp, "Fix dispatch response for excluded fixture"],
        ] * 20
    assert head == sha and page == 2
    return [["f" * 40, 1, stamp, "Avoid overlapping task execution on timeout"]]


base = json.loads(ingest.BASE.read_bytes())
ingest.validate(base, base)
assert len(base) == 34 and all(len(g["records"]) >= 20 for g in base.values())
rejected(lambda: ingest.refresh(ingest.BASE, 1))
for change in ("missing", "rewritten", "wrong-source", "duplicate"):
    data = copy.deepcopy(base)
    rows = data["Django"]["records"]
    if change == "missing":
        rows.pop()
    elif change == "rewritten":
        rows[0]["title"] = "Fix caller handling during a different operation"
    elif change == "wrong-source":
        data["Django"]["repository"] = "other/example"
    else:
        rows.append(rows[0])
    rejected(lambda data=data: ingest.validate(data, base))

with (
    tempfile.TemporaryDirectory() as folder,
    patch.dict("os.environ", {"READINESS_EXCLUDE_TERMS": "excluded fixture"}),
):
    path = Path(folder) / "stage/fixes.json"
    with patch.object(ingest, "fetch", batch):
        added = ingest.refresh(path, 2)
        rows = added["Django"]["records"]
        assert len(rows) == len(base["Django"]["records"]) + 2
        assert {"a" * 40, "f" * 40} <= {row["sha"] for row in rows}
        before = path.read_bytes()
        ingest.refresh(path, 2)
        assert before == path.read_bytes()
    with patch.object(ingest, "fetch", return_value=[]):
        rejected(lambda: ingest.refresh(path, 1))
        assert before == path.read_bytes()
    path.write_bytes(b"not a candidate")
    rejected(lambda: ingest.refresh(path, 1))
    assert path.read_bytes() == b"not a candidate"
print(
    "Ingestion coverage, paging, retention, deduplication and failure controls passed"
)
