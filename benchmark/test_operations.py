"""Keep discovery, pair coverage and isolated adapter errors reproducible."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

entry = Path(sys.argv[1]).resolve() / "scripts/ready.py"


def run(*args, code=0):
    result = subprocess.run(
        [
            sys.executable,
            "-B",
            entry,
            "operations",
            "brief.md",
            "help.txt",
            "api.json",
            *args,
        ],
        cwd=root,
        capture_output=True,
        check=False,
        timeout=30,
    )
    assert result.returncode == code, (result.stderr, result.stdout[:200])
    return json.loads(result.stdout) if result.stdout else {}


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "brief.md").write_text("Filter records then count matches and report total")
    helpfile = root / "help.txt"
    helpfile.write_text(
        "--quiet   Report status only\n--all   Count all matches\n--force   Replace destinations"
    )
    get = {
        "summary": "Sort records",
        "parameters": [
            {"in": "query", "name": "order", "schema": {"enum": ["asc", "desc"]}}
        ],
    }
    (root / "api.json").write_text(json.dumps({"paths": {"/items": {"get": get}}}))
    report = run()
    assert report["priorities"][0]["id"] == "brief.md:1"
    ops = report["operations"]
    assert ops["GET /items"]["options"]["GET /items order"]["values"] == ["asc", "desc"]
    assert set(ops["brief.md:1"]["options"]) == {"--quiet", "--all"}
    script = root / "test.py"
    adapter = """
BINDINGS={"brief.md:1":{"options":"suggested","budget":64}}
def check(key,probe):
    size=len(probe["values"])
    return size, size+int(all(probe["options"].values()))
"""
    script.write_text(adapter)
    opts = ["--adapter", "test.py"]
    lock = run(*opts, "--freeze", "lock.json")
    assert lock["unbound"] == ["GET /items"]
    failure = run(*opts, "--seal", "lock.json", code=1)
    assert failure["violations"] and not failure["pending"]
    assert all(all(v["options"].values()) for v in failure["violations"])
    script.write_text(adapter.replace("64", "2"))
    run(*opts, "--freeze", "small.json")
    small = run(*opts, "--seal", "small.json", code=1)
    assert small["pending"] and not small["violations"]
    script.write_text(adapter.replace("size=len", "raise KeyError\n    size=len"))
    run(*opts, "--freeze", "error.json")
    broken = run(*opts, "--seal", "error.json", code=1)
    assert broken["errors"] and not broken["violations"]
    paths = {
        "/orders": {
            "post": {
                "operationId": "registerOrder",
                "responses": {
                    "201": {"links": {"stock": {"operationId": "stockTotals"}}}
                },
            }
        },
        "/orders/{id}": {"get": {}},
        "/stock": {"get": {"operationId": "stockTotals"}},
        "/other": {"get": {}},
    }
    (root / "api.json").write_text(json.dumps({"paths": paths}))
    create = run()["operations"]["POST /orders"]
    assert create["followups"] == {
        "GET /orders/{id}": "resource readback",
        "GET /stock": "response link",
    }
    assert "create" in create["families"]
    script.write_text("""
BINDINGS={"POST /orders":{"follow":"suggested"}}
def check(key,probe):
    size=len(probe["values"])
    return size, 0 if probe.get("follow")=="GET /stock" else size
""")
    run(*opts, "--freeze", "chain.json")
    chain = run(*opts, "--seal", "chain.json", code=1)
    assert chain["violations"] and not chain["errors"]
    assert all(v["follow"] == "GET /stock" for v in chain["violations"])
    helpfile.write_text("Changed")
    assert not run(*opts, "--seal", "chain.json", code=1)
print(
    "Discovery, paired settings, stale sources, omissions and failed adapters verified"
)
