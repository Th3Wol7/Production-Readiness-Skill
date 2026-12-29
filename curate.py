"""Compile reviewed evidence or inventory issue and change exports for offline review."""
import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent / "skills/production-readiness/scripts"))
import catalog
from gate import unique_keys


def intake(rows):
    """Extract references only. Public text is untrusted and never becomes a rule."""
    refs = {}
    for row in rows:
        link = row.get("html_url") or row.get("web_url")
        if not isinstance(link, str):
            raise ValueError("Missing public reference")
        url = urlsplit(link)
        if (url.scheme != "https" or url.netloc not in ("github.com", "gitlab.com")
                or url.query or url.fragment):
            raise ValueError("Expected a public issue or change URL")
        if row.get("state") not in ("merged", "closed"):
            continue
        change = row.get("pull_request") or row
        refs[link] = {"source": link, "merged": bool(change.get("merged_at")),
                      "revision": change.get("merge_commit_sha") or None}
    return [refs[k] for k in sorted(refs)]


def compile_pack(inputs):
    rows = []
    for path in inputs:
        data = json.loads(path.read_bytes(), object_pairs_hook=unique_keys)
        if not isinstance(data, list):
            raise ValueError("Provide arrays of reviewed evidence")
        rows.extend(data)
    doc = {"version": 1, "rules": sorted(rows, key=lambda r: r["id"])}
    raw = (json.dumps(doc, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    with TemporaryDirectory() as folder:
        staged = Path(folder) / "rules.json"
        staged.write_bytes(raw)
        catalog.load(staged)
    return raw


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("intake", "build", "check"))
    parser.add_argument("inputs", nargs="*", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.mode == "check":
        if args.inputs or args.out:
            parser.error("check validates the bundled catalog")
        rules = catalog.load()
        print(f"{len(rules)} rules from {len({r['source'] for r in rules.values()})} sources")
    else:
        if not args.inputs or not args.out:
            parser.error("Supply input files and a new --out file")
        if args.mode == "build":
            result = compile_pack(args.inputs)
        else:
            rows = [row for p in args.inputs for row in json.loads(p.read_bytes(), object_pairs_hook=unique_keys)]
            result = (json.dumps(intake(rows), indent=2) + "\n").encode()
        with args.out.open("xb") as stream:
            stream.write(result)
