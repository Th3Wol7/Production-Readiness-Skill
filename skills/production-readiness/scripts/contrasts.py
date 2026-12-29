"""Compare independently frozen expectations with final consumer observations."""

import argparse
import json
from pathlib import Path

from handoffs import canonical, unique


def read(path):
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    if not isinstance(data, dict) or not data:
        raise ValueError
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("observed", type=Path)
    parser.add_argument("--inventory", type=Path)
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()
    try:
        if args.plan.samefile(args.observed):
            raise ValueError
        expected, actual = read(args.plan), read(args.observed)
        if expected.keys() != actual.keys():
            raise ValueError
        if args.inventory:
            required = read(args.inventory)
            covered = {key.partition("/")[0] for key in expected if key.partition("/")[2].strip()}
            missing = sorted(required.keys() - covered)
            if missing:
                raise SystemExit(f"Uncovered decision families: {len(missing)}")
        if args.previous:
            if args.previous.samefile(args.plan):
                raise ValueError
            for key, prior in read(args.previous).items():
                current = expected.get(key)
                if not isinstance(prior, dict) or not isinstance(current, dict):
                    raise SystemExit("Missing previous route")
                for case, value in prior.items():
                    if case not in current or canonical(current[case]) != canonical(value):
                        raise SystemExit("Removed or changed previous expectation")
        failures = 0
        for i, (key, row) in enumerate(expected.items(), 1):
            if not key.strip() or not isinstance(row, dict) or not isinstance(actual[key], dict):
                raise ValueError
            if not {"base", "changed", "equivalent", "incomplete"} <= row.keys():
                raise ValueError
            if row.keys() != actual[key].keys():
                raise ValueError
            base = canonical(row["base"])
            if base != canonical(row["equivalent"]) or base == canonical(row["changed"]):
                raise ValueError
            for j, (case, value) in enumerate(row.items(), 1):
                if canonical(value) != canonical(actual[key][case]):
                    print(f"Mismatch at row {i}, case {j}")
                    failures += 1
    except (OSError, ValueError, RecursionError):
        raise SystemExit("Invalid or incomplete contrast evidence") from None
    print(f"{len(expected)} routes, {failures} mismatches")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
