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
args = parser.parse_args()
sys.path.insert(0, str(args.skill.resolve() / "scripts"))
import catalog
import history

cases = json.loads((here / "search-cases.json").read_bytes())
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
