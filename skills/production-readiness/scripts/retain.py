"""Detect lost passing checks in two independently produced boolean maps."""

import argparse
import json
from pathlib import Path

from contrasts import read


def outcomes(path):
    rows = read(path)
    if any(not key.strip() or type(value) is not bool for key, value in rows.items()):
        raise ValueError
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    try:
        if args.before.samefile(args.after):
            raise ValueError
        before = outcomes(args.before)
        after = outcomes(args.after)
        if not any(before.values()):
            raise ValueError
    except (OSError, ValueError, RecursionError):
        parser.error("Need distinct, nonempty boolean maps and at least one prior pass")
    missing = before.keys() - after.keys()
    lost = {k for k in before.keys() & after.keys() if before[k] and not after[k]}
    new_failures = {k for k in after.keys() - before.keys() if not after[k]}
    unresolved = sum(not v for v in after.values())
    print(json.dumps(dict(missing=sorted(missing), lost=sorted(lost),
                          new_failures=sorted(new_failures), unresolved=unresolved)))
    return int(bool(missing or lost or new_failures))


if __name__ == "__main__":
    raise SystemExit(main())
