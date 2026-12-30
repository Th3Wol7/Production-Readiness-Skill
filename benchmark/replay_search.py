"""Replay frozen historical suggestion cases with a selected local skill."""

import argparse
import json
import sys
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "skill", type=Path, nargs="?", default=here.parent / "skills/production-readiness"
)
sets = parser.add_mutually_exclusive_group()
sets.add_argument(
    "--experience", action="store_true", help="Replay browser trial retrieval cases"
)
sets.add_argument(
    "--confirmation", action="store_true", help="Replay independent confirmation cases"
)
sets.add_argument(
    "--completion", action="store_true", help="Replay the 44 delivery trial queries"
)
parser.add_argument(
    "--check", action="store_true", help="Enforce recorded minimum pooled results"
)
args = parser.parse_args()
sys.path.insert(0, str(args.skill.resolve() / "scripts"))
import catalog
import history

fixture = "completion-search.json" if args.completion else "search-cases.json"
if args.experience:
    fixture = "experience-search.json"
elif args.confirmation:
    fixture = "confirmation-search.json"
cases = json.loads((here / fixture).read_bytes())
hits = suggestions = labels = 0
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    for index, case in enumerate(cases, 1):
        # Treat fixture source as text only.
        (root / "app.py").write_text(case["code"], encoding="utf8")
        evidence = {}
        catalog.inspect(root, [], evidence)
        returned = history.search(case["query"], evidence)["experiments"]
        actual = {r["id"] for r in returned}
        expected = set(case["relevant"])
        print(
            index,
            "hits",
            sorted(actual & expected),
            "missed",
            sorted(expected - actual),
            "extra",
            sorted(actual - expected),
        )
        suggestions += len(actual)
        labels += len(expected)
        hits += len(actual & expected)
print(f"Relevant selections {hits}/{suggestions}, recovered labels {hits}/{labels}")

if args.check:
    targets, minimum, precision = (41, 20, 80) if args.completion else (31, 21, 95)
    if args.experience:
        targets, minimum, precision = 44, 39, 100
    if args.confirmation:
        targets, minimum, precision = (50, 24, 88)
    if labels != targets or hits < minimum or 100 * hits < precision * suggestions:
        sys.exit("Search regression")
