"""Exercise combined and standalone operation through the installed entry point."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

skill = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else (
    Path(__file__).resolve().parents[1] / "skills/production-readiness"
)
entry = skill / "scripts/ready.py"


def call(*args, status=0):
    p = subprocess.run([sys.executable, "-B", entry, *args], cwd=root, capture_output=True, check=False)
    assert p.returncode == status, (args, p.stderr[-500:], p.stdout[-700:])
    return p.stdout


def put(path, data):
    path.write_text(json.dumps(data), encoding="utf8")


with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    state = root / ".readiness"
    (root / "app.py").write_text("def result(): return 42\n")
    (root / "task.txt").write_text("Check integer results after import")
    (root / "test_probe.py").write_text(
        "from app import result\nimport json\nprint(json.dumps({'result':result()}))\n"
    )
    (root / "test_build.py").write_text(
        "from pathlib import Path\nPath('.readiness/built').write_text('done')\n"
    )
    example = (skill / "BEHAVIOR.md").read_text(encoding="utf8").split("```python\n")
    adapter = root / "adapter.py"
    adapter.write_text("\n".join(s.split("```")[0] for s in example[1:]), encoding="utf8")
    fixture = Path(__file__).resolve().parent / "behavior" / "loom.py"
    put(root / "openapi.json", {"openapi": "3.0.0", "paths": {
        "/state": {"get": {}},
        **{path: {"post": {"requestBody": {"content": {"application/json": {"example": data}}}}}
           for path, data in [("/thread", {"shaft": "B", "ends": 4}), ("/tie", {"treadle": 1, "shafts": ["B"]})]}
    }})
    (root / "brief.md").write_text("The total counts all ends across shafts.")
    (root / "policy.py").write_text(
        'RULES = {"ends": "The total counts all ends across shafts."}\n'
        'def check(before, route, payload, status, after, reports):\n'
        '    yield "ends", sum(after["ends"].values()), after["total"]\n'
    )
    model = ["openapi.json", "--brief", "brief.md", "--policy", "policy.py"]
    call("model", *model, "--freeze", "contract.lock.json")
    decision = (skill / "INTENT.md").read_text(encoding="utf8").split("```python\n")[1].split("```")[0]
    (root / "decision.py").write_text(decision)
    (root / "terms.txt").write_text("A booking of three seats costs 30 credits.")
    (root / "quote.py").write_text("import sys\nprint(int(sys.argv[1])*10)")
    call("intent", "decision.py", "--freeze", "decisions.lock.json")
    operations = (skill / "OPERATIONS.md").read_text(encoding="utf8").split("```python\n")[1].split("```")[0]
    (root / "sort.md").write_text("Sort records for export")
    (root / "sort_rows.py").write_text("import json,sys\nprint(json.dumps(sorted(json.load(sys.stdin))))")
    (root / "checks.py").write_text(operations.replace("brief.md:1","sort.md:1"))
    call("operations","sort.md","--adapter","checks.py","--freeze","sort.lock.json")
    config = {
        "operations": ["sort.md","--adapter","checks.py","--seal","sort.lock.json"],
        "intent": ["decision.py", "--seal", "decisions.lock.json"],
        "model": [*model, "--seal", "contract.lock.json", "--budget", "4", "--",
                  sys.executable, "-B", str(fixture), "{port}"],
        "behavior": ["adapter.py"],
        "implementation": ["app.py"],
        "preserve": [["--keep", "app.py", "--exit", "0", "--", sys.executable, "-B", "test_probe.py"]],
        "release": [sys.executable, "-B", "test_build.py"],
        "contrasts": [["a.json", "b.json"]],
        "handoffs": [["left.json", "right.json", "--key", "name"]],
        "retain": [["previous.json", "current.json"]],
    }
    for name in ("a", "b"):
        put(root / (name + ".json"), {"result": {"base": 1, "equivalent": 1, "changed": 2, "incomplete": None}})
    for name in ("left", "right"):
        put(root / (name + ".json"), [{"name": "shared", "n": n} for n in [1, 2]])
    for name in ("previous", "current"):
        put(root / (name + ".json"), {"read": True})
    put(root / "readiness.json", config)
    scan = json.loads(call("--task-file", "task.txt"))
    outside = json.loads(call("--implementation", str(entry), status=1))
    assert outside["reason"] == "Select implementation inside project"
    assert scan["status"] == "DISCOVERY" and not state.exists()
    assert {"sweep", "scan", "suggest", "impact", "discover"} <= scan.keys()
    assert json.loads(call("--run", status=1))["status"] == "BLOCKED"
    assert not state.exists()
    assert json.loads(call("sweep")) == scan["sweep"]
    assert json.loads(call("--init", "--task-file", "task.txt"))["status"] == "PLANNING"
    assert not (state / "built").exists()
    plan = state / "obligations.json"
    data = json.loads(plan.read_bytes())
    for key in data["decisions"]:
        data["decisions"][key] = {"exclude": "Fixture contains only the integer result function"}
    data["decisions"]["local.result"] = {"expect": {"result": 42}}
    put(plan, data)
    call("freeze", "--driver", "test_probe.py")
    call("gate", "init")
    checks = json.loads((state / "plan.json").read_bytes())
    for row in checks["checks"]:
        row.update(expect="probe runs", argv=[sys.executable, "-B", "test_probe.py", row["area"]])
    put(state / "plan.json", checks)
    call("gate", "freeze")
    def hook(phase):
        packet = {"hook_event_name": phase, "session_id": "test", "cwd": str(root),
                  "last_assistant_message": "READY"}
        result = subprocess.check_output(
            [sys.executable, "-I", "-B", entry.with_name("guard.py")],
            input=json.dumps(packet).encode(), env=dict(os.environ, HOME=str(state), USERPROFILE=str(state))
        )
        return json.loads(result)

    assert "Discovery ran" in hook("UserPromptSubmit")["hookSpecificOutput"]["additionalContext"]
    assert hook("Stop")["decision"] == "block"
    report = json.loads(call("--run"))
    assert report["status"] == "VERIFIED" and (state / "built").is_file()
    assert [s["step"] for s in report["steps"]] == [
        "preserve", "finish run", "model", "behavior", "intent", "operations", "gate run", "engine run", "contrasts", "handoffs",
        "retain", "finish verify", "gate verify", "engine verify"
    ]
    assert report["model"]["states"] >= 3 and report["model"]["runs"] == 4
    assert report["model"]["business"]["checks"]["ends"] >= 4
    assert report["behavior"]["model"] and report["behavior"]["runs"] == 27
    verified = json.loads(call("--verify"))
    assert report["intent"]["runs"] == 3
    assert report["operations"]["runs"] >= 5
    for tool in ("model", "behavior", "intent", "operations"):
        assert verified[tool] == report[tool]
    (state / "built").unlink()
    assert hook("Stop") == {}
    assert json.loads(call("--verify"))["status"] == "VERIFIED"
    assert not (state / "built").exists()
    original = adapter.read_text(encoding="utf8")
    adapter.write_text(original.replace("available += delta", "available += 0"), encoding="utf8")
    call("--verify", status=1)
    failure = json.loads(call("--run", status=1))
    assert failure["status"] == "BLOCKED" and failure["steps"][-1]["step"] == "behavior"
    adapter.write_text(original, encoding="utf8")
    call("--verify", status=1)
    call("--run")
    put(root / "current.json", {"read": False})
    assert hook("Stop")["decision"] == "block"
    call("--verify", status=1)
    assert json.loads(call("--run", status=1))["steps"][-1] == {"step": "retain", "exit": 1}
    call("--verify", status=1)
    put(root / "readiness.json", {"releasee": ["bad"]})
    call("--run", status=1)
    for flag in ("--help", "--he", "--fixture-only", "--fi"):
        put(root / "readiness.json", {"preserve": [[flag]]})
        assert "real outcomes" in json.loads(call("--run", status=1))["reason"]
    put(root / "readiness.json", config)
    (root / "app.py").write_text("def result(): return 41\n")
    call("--run", status=1)
    call("engine", "verify", status=1)
    call("unknown", status=2)
print("Unified discovery, two contracts, build, standalone tools and failure controls passed")
