"""Replay isolated repositories against a skill directory and a frozen manifest."""

import hashlib
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]).resolve() / "scripts"))
import catalog
import history


def inside(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root):
        raise ValueError(name)
    return path


def predict(case, folder):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        if "files" in case:
            for name, source in case["files"].items():
                path = inside(root, name)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(source.encode())
        else:
            data = inside(folder, case["file"]).read_bytes()
            if hashlib.sha256(data).hexdigest() != case["sha256"]:
                raise ValueError(case["file"])
            inside(root, Path(case["path"]).name).write_bytes(data)
        evidence = {}
        catalog.inspect(root, [], evidence)
        return history.search(case["query"], evidence, limit=5)


manifest = Path(sys.argv[2]).resolve()
rows = []
hits = extra = targets = noise = ideas = 0
for i, case in enumerate(json.loads(manifest.read_bytes())):
    result = predict(case, manifest.parent)
    observed = [r["id"] for r in result["experiments"]]
    suggestions = [r["id"] for r in result.get("request_only", [])]
    wanted = set(case["relevant"])
    hits += len(wanted.intersection(observed))
    targets += len(wanted)
    extra += len(set(observed) - wanted)
    noise += int(not wanted and bool(observed))
    ideas += len(suggestions)
    rows.append(
        {
            "index": i,
            "expected": sorted(wanted),
            "selected": observed,
            "ideas": suggestions,
        }
    )
scores = {
    "hits": hits,
    "targets": targets,
    "extra": extra,
    "negative_alerts": noise,
    "ideas": ideas,
}
print(manifest.name, scores, flush=True)
Path(sys.argv[3]).write_text(json.dumps({"scores": scores, "rows": rows}, indent=2))

if "--check" in sys.argv[4:]:
    frozen = Path(__file__).resolve().parent / "generalization" / "validation.json"
    if manifest != frozen or len(rows) != 48 or targets != 24:
        raise SystemExit("Expected the frozen clustered validation set")
    if hits < 23 or extra > 28 or noise > 20:
        raise SystemExit("Clustered retrieval regression")
