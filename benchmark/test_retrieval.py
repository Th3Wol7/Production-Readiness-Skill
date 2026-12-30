"""Replay pre-existing user questions and test paging, new references and abstention."""

import argparse
import json
import sys
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument(
    "skill", type=Path, nargs="?", default=here.parent / "skills/production-readiness"
)
cli.add_argument(
    "--baseline",
    action="store_true",
    help="Measure the earlier skill without requiring new features",
)
args = cli.parse_args()
sys.path.insert(0, str(args.skill.resolve() / "scripts"))
import catalog
import history

# Preserve the precision and recall of each earlier suite separately.
floors = {
    "search-cases": (27, 28, 31),
    "confirmation-search": (30, 32, 50),
    "completion-search": (38, 39, 41),
    "experience-search": (41, 41, 44),
}
total = 0
for suite, (hits, returned, labels) in floors.items():
    relevant = selected = expected = 0
    cases = json.loads((here / (suite + ".json")).read_bytes())
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        for record in cases:
            (root / "app.py").write_text(record["code"], encoding="utf8")
            evidence = {}
            catalog.inspect(root, [], evidence)
            response = history.search(record["query"], evidence)
            actual = {row["id"] for row in response["experiments"]}
            wanted = set(record["relevant"])
            assert len(actual) == len(response["experiments"])
            relevant += len(wanted & actual)
            selected += len(actual)
            expected += len(wanted)
    print(
        suite,
        len(cases),
        "questions",
        relevant,
        "relevant",
        selected,
        "selected",
        expected,
        "expected",
    )
    assert expected == labels
    if not args.baseline:
        assert relevant == labels and relevant * returned >= hits * selected, suite
        assert selected - relevant <= (2 if suite == "confirmation-search" else 0), suite
    total += relevant
if args.baseline:
    sys.exit(0)
assert total == 166

# Test alternative names and syntactically similar code without a local witness.
assert history.SIGNATURES.keys() <= history.profiles()[0].keys()
terms = "Do adjacent windows overlap?"
interval = {"sort": "time.py:4", "start": "time.py:5", "end": "time.py:6"}
assert "time.overlap" in history.operations(terms, {k: {k} for k in interval}, interval)
for location in ("time.py:90", "other.py:6"):
    separated = dict(interval, end=location)
    assert not history.operations(terms, {k: {k} for k in interval}, separated)
assert not history.operations("Improve typography", {k: {k} for k in interval}, interval)
assert not history.search("Translate this message", interval)["experiments"]


# A missing implementation must not invent evidence in the project.
query = json.loads((here / "search-paraphrases.json").read_bytes())[0]["task"]
missing = history.search(query, {})
assert not missing["experiments"]
assert len(missing["request_only"]) == 1 and not missing["request_only"][0]["evidence"]
assert "request_only" not in history.search("change the header color", {})

# More than five relevant results from the same topic must remain reachable.
terms = "retry queue timeout worker connection broker restart task"
full = history.search(terms, limit=50)["experiments"]
assert len(full) > 5
for offset in range(0, len(full), 3):
    assert (
        history.search(terms, limit=3, offset=offset)["experiments"]
        == full[offset : offset + 3]
    )

# Test a deterministic real record for every source, using only its distinctive
# terms. This is a source-link integrity check, not a natural language benchmark.
data = json.loads(history.FIXES.read_bytes())
found = 0
for project, group in data.items():
    ranked = history.search(project)
    assert ranked["fix_leads"] and all(
        row["project"] == project for row in ranked["fix_leads"]
    )
    row = max(group["records"], key=lambda r: len(set(r["title"].split())))
    query = project + " " + row["title"]
    source = "https://github.com/" + group["repository"] + "/commit/" + row["sha"]
    matches = history.search(query)["fix_leads"]
    assert any(hit["source"] == source for hit in matches), project
    found += 1
assert found >= 34
assert not history.search("zzzznoarticle")["fix_leads"]
assert not history.search("broker startup", {})["fix_leads"]
print(found, "project references, pagination and negative controls passed")

evidence = {
    key: "worker.py:1"
    for key in ["celery", "retry", "countdown", "delay", "callback", "broker"]
}
evidence.update({key: "http.py:1" for key in ["iter_lines", "readline", "stream"]})
for query, expected_ids in [
    ("retry delay callback", {"retry.arguments"}),
    ("iter_lines readline stream", {"http.lines"}),
    (
        "retry countdown delay callback iter_lines readline stream",
        {"retry.arguments", "http.lines"},
    ),
]:
    response = history.search(query, evidence)
    assert {r["id"] for r in response["experiments"]} == expected_ids
assert history.search("205")["experiments"][0]["id"] == "http.reset-length"
assert history.search("", evidence)["fix_leads"]
first = history.search("Django")
cursor = first["next_offsets"]["fix_leads"]
second = history.search("Django", offset=cursor)
assert cursor == 5 and second["fix_leads"]
assert not {r["source"] for r in first["fix_leads"]} & {
    r["source"] for r in second["fix_leads"]
}
print("Multiple files, focused operations, HTTP codes and project pages passed")
