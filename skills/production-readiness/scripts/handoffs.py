"""Find identity collisions and reconcile unordered JSON records without logging values."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON member")
    return obj


def read(path):
    rows = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    if not isinstance(rows, list) or any(
        not isinstance(r, dict) or not r for r in rows
    ):
        raise ValueError("expected an array of nonempty objects")
    return rows


def canonical(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))


def collisions(rows, keys):
    groups = defaultdict(set)
    for row in rows:
        if not all(k in row and row[k] is not None for k in keys):
            raise ValueError("missing or null key")
        groups[canonical([row[k] for k in keys])].add(canonical(row))
    return sum(len(group) > 1 for group in groups.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("expected", type=Path)
    parser.add_argument("observed", type=Path, nargs="*")
    parser.add_argument("--fixture-only", action="store_true")
    parser.add_argument("--key", action="append", required=True)
    args = parser.parse_args()
    if args.fixture_only == bool(args.observed):
        parser.error("provide readbacks or explicitly select --fixture-only")
    try:
        rows = read(args.expected)
        if not rows:
            raise ValueError("empty control")
        groups = collisions(rows, args.key)
        expected = Counter(map(canonical, rows))
        checks = []
        for path in args.observed:
            if args.expected.samefile(path):
                raise ValueError("readback aliases expectation")
            actual = Counter(map(canonical, read(path)))
            checks.append(
                {
                    "missing": sum((expected - actual).values()),
                    "extra": sum((actual - expected).values()),
                }
            )
    except (ValueError, OSError, RecursionError) as error:
        parser.error(str(error))
    print(json.dumps({"ambiguous_keys": groups, "readbacks": checks}))
    if not groups:
        parser.exit(2, "Include distinct records sharing the proposed key.\n")
    return int(any(check["missing"] or check["extra"] for check in checks))


if __name__ == "__main__":
    raise SystemExit(main())
