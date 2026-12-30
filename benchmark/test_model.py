"""Exercise learning, controls and supported API discovery on loopback."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

scripts = Path(sys.argv[1]).resolve() / "scripts"
sys.path.insert(0, str(scripts))
import model

manifest = {"openapi": "3.0.0", "paths": {"/state": {"get": {}}}}
for path, data in [
    ("/thread", {"shaft": "B", "ends": 4}),
    ("/tie", {"treadle": 1, "shafts": ["B"]}),
    ("/untie", {"treadle": 1}),
]:
    manifest["paths"][path] = {
        "post": {"requestBody": {"content": {"application/json": {"example": data}}}}
    }
manifest["paths"]["/unsupported/{id}"] = {"post": {}}
assert model.sample(
    {"type": "object", "properties": {"n": {"minimum": 4, "type": "integer"}}}, manifest
) == {"n": 4}
assert (
    model.sample(
        {"$ref": "#/components/schemas/A"},
        {"components": {"schemas": {"A": {"enum": ["yes"]}}}},
    )
    == "yes"
)
states = {
    i: ((i,), model.metrics({"stock": [{"n": i}], "free": 10 - i + (i == 6)}))
    for i in range(7)
}
leads, n = model.infer(states)
assert n and any(r["trace"] == (6,) for r in leads)
# Learn an ordered counter even when examples were declared in another order.
actions = {
    "a": ("/sell", {"serial": 1, "item": "old"}),
    "b": ("/restock", {"serial": 0, "item": "old"}),
}
start = {"serial": 0, "items": {"old": {"qty": 3}, "new": {"qty": 4}}}
assert model.sequence_key(actions, start) == "serial"
assert model.sequence_key(actions, {"serial": 2}) is None
used = {"serial": 1, "items": {"old": {"qty": 3}, "new": {"qty": 1}}}
restored = {**start, "serial": 2}
branches = list(model.followups(actions, "serial", start, used, restored))
assert branches[0] == (True, "a", "/sell", {"serial": 2, "item": "new"})
assert not list(model.followups(actions, "serial", start, used, start))
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "openapi.json").write_text(json.dumps(manifest))
    argv = [sys.executable, "-B", str(scripts / "ready.py"), "model", "openapi.json"]
    launch = ["--", sys.executable, "-B", "{root}/app.py", "{port}"]

    def run(*args, expected=0):
        p = subprocess.run(
            [*argv, *args], cwd=root, capture_output=True, timeout=90, check=False
        )
        assert p.returncode == expected, (p.stderr, p.stdout[:400])
        return json.loads(p.stdout)

    plan = run()
    assert plan["status"] == "DISCOVERY" and plan["omitted"] == ["/unsupported/{id}"]
    source = (Path(__file__).parent / "behavior" / "loom.py").read_text(encoding="utf8")
    (root / "app.py").write_text(source, encoding="utf8")
    incomplete = run("--budget", "3", *launch, expected=1)
    assert incomplete["unreached"] == ["/tie", "/untie"]
    clean = run("--budget", "8", *launch)
    assert clean["status"] == "PASSED" and len(clean["contexts"]) >= 2
    assert clean["rejected"] and clean["accepted"] and clean["states"] >= 3
    assert len(clean["transitions"]) == clean["distinct_transitions"]
    lost = run("--budget", "3", "--restart", *launch, expected=1)
    assert any(v["kind"] == "restart changed observation" for v in lost["violations"])
    (root / "app.py").write_text(
        source.replace('state["ties"].copy()', 'state["ties"]'), encoding="utf8"
    )
    failure = run("--budget", "4", *launch, expected=1)
    assert failure["violations"][0]["kind"] == "rejected edit changed observation"
print(
    "Automatic context discovery, conservation, refusal effects and restart controls passed"
)
