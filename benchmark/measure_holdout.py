"""Replay paraphrases with identical source evidence and a fixed top-five cutoff."""

import json
import sys
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(sys.argv[1]).resolve() / "scripts"))
import catalog
import history

for name in sys.argv[2:]:
    rows = json.loads((here / name).read_bytes())
    hits = extra = proposed = matches = 0
    for case in rows:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / Path(case.get("file", "app.py")).name
            path.write_text(case.get("source", case.get("code")), encoding="utf8")
            evidence = {}
            catalog.inspect(root, [], evidence)
            result = history.search(
                case.get("task", case.get("query")), evidence, limit=5
            )
        wanted = set(case["relevant"]) if "relevant" in case else {case["target"]}
        observed = {r["id"] for r in result["experiments"]}
        ideas = {r["id"] for r in result.get("request_only", [])}
        assert not (ideas and observed)
        hits += len(observed & wanted)
        extra += len(observed - wanted)
        proposed += len(ideas)
        matches += len(ideas & wanted)
    if hasattr(history, "SIGNATURES") and name == "search-operation-transfer.json":
        assert len(rows) == 36 and hits == 24 and extra == 0
    if name == "search-targeted.json" and hasattr(history, "SIGNATURES"):
        assert len(rows) == 40 and hits >= 17 and hits * 19 >= 17 * (hits + extra)
    if name == "search-sealed.json" and hasattr(history, "SIGNATURES"):
        assert len(rows) == 50 and hits >= 22 and hits * 32 >= 22 * (hits + extra)
    if hasattr(history, "FIXES"):
        floor = {
            "search-paraphrases.json": (20, 15, 19),
            "search-transfer.json": (30, 23, 24),
        }
        if name in floor:
            size, minimum, combined = floor[name]
            assert len(rows) == size and hits >= minimum and hits + matches >= combined
            assert extra == 0 and proposed == matches
    print(
        name,
        len(rows),
        "tasks",
        hits,
        "hits",
        extra,
        "other",
        matches,
        "of",
        proposed,
        "request-only",
    )
