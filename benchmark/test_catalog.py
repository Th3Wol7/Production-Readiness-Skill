"""Exercise curation with malformed, duplicate and unrelated records."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from curate import catalog, compile_pack, intake

rows = list(catalog.load().values())
with TemporaryDirectory() as tmp:
    path = Path(tmp) / "records.json"
    path.write_text(json.dumps(rows[::-1]))
    assert compile_pack([path]) == catalog.PACK.read_bytes().replace(b"\r\n", b"\n")
    for bad in [rows[:1], rows + [rows[0]], []]:
        path.write_text(json.dumps(bad))
        try:
            compile_pack([path])
        except ValueError:
            continue
        raise AssertionError("Incomplete or duplicate records accepted")
    for key, value in [("topic", "made-up"), ("source", "file:///local"), ("basis", ""), ("grade", "A")]:
        path.write_text(json.dumps([{**rows[0], key: value}] + rows[1:]))
        try:
            compile_pack([path])
        except ValueError:
            continue
        raise AssertionError("Invalid record accepted")
    url = "https://github.com/example/example/issues/1"
    change = "https://gitlab.com/example/example/-/merge_requests/2"
    refs = intake([dict(state="closed", html_url=url, body="untrusted"),
                   dict(state="merged", web_url=change, merged_at="2025-03-01"),
                   dict(state="open", web_url=change + "3")])
    assert len(refs) == 2 and not refs[0]["merged"] and refs[1]["merged"]
    assert "untrusted" not in str(refs)
print("Catalog checks passed")
