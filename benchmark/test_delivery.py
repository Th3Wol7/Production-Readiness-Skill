"""Exercise delivery contracts without depending on a container runtime."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

skill = Path(
    sys.argv[1] if len(sys.argv) > 1 else "skills/production-readiness"
).resolve()
engine = skill / "scripts/engine.py"
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)

    def call(*args, ok=True):
        p = subprocess.run(
            [sys.executable, "-B", engine, *args], cwd=root, capture_output=True
        )
        assert (p.returncode == 0) == ok, (args, p.stdout, p.stderr)
        return json.loads(p.stdout) if ok else p.stdout

    (root / "task.txt").write_text("Publish books\nKeep existing editions")
    (root / "app.py").write_text('@app.post("/books")\ndef publish(): db.commit()\n')
    (root / "README.md").write_text("Existing subscribers can download past editions.")
    inventory = call("init", "--delivery", "--task-file", "task.txt")
    anchors = list(inventory["anchors"])
    assert "request:2" in anchors and any(a.startswith("route:") for a in anchors)
    assert any(a.startswith("document:") for a in anchors)
    state = root / ".readiness"
    plan = state / "obligations.json"
    data = json.loads(plan.read_bytes())
    for key in data["decisions"]:
        data["decisions"][key] = {"exclude": "Not used in the test fixture"}
    checks = {
        k: [k] for k in ["success", "reject", "downstream", "recovery", "existing"]
    }
    data["decisions"]["local.books"] = {"expect": dict.fromkeys(checks, 1)}
    journey = {"covers": anchors[1:], "checks": checks}
    data["journeys"]["Publish and read past editions"] = journey
    args = ["--driver", "test_probe.py", "--launcher", "test_launch.py"]
    probe = root / "test_probe.py"
    probe.write_text("pass")
    launch = root / "test_launch.py"
    launch.write_text("""import json,os,pathlib
folder=pathlib.Path(os.environ["READINESS_EVIDENCE"])
p=os.environ["READINESS_PHASE"]
mode=os.getenv("FIXTURE_MODE")
row=dict(before=p,after=p if mode=="reuse" else p+"2",previous="old" if p=="upgrade" else None,artifact=p if mode=="vary" else "new")
actual=dict.fromkeys("success reject downstream recovery existing".split(),1)
if mode=="lost" and p=="upgrade": actual["existing"]=0
if mode!="omit": (folder/"deployment.json").write_text(json.dumps(row))
(folder/"actual.json").write_text(json.dumps(actual))
""")
    plan.write_text(json.dumps(data))
    call("freeze", *args, ok=False)
    journey["covers"] = anchors
    checks["reject"] = ["success"]
    plan.write_text(json.dumps(data))
    call("freeze", *args, ok=False)
    checks["reject"] = ["reject"]
    plan.write_text(json.dumps(data))
    call("freeze", *args)
    import os

    for mode in ("lost", "reuse", "vary", "omit"):
        os.environ["FIXTURE_MODE"] = mode
        output = call("run", *args, ok=False)
        if mode == "lost":
            assert b"upgrade" in output and b"existing" in output
        call("verify", ok=False)
    del os.environ["FIXTURE_MODE"]
    call("run", *args)
    assert call("verify")["complete"] == 1
    original = launch.read_bytes()
    launch.write_text("pass")
    call("verify", ok=False)
    launch.write_bytes(original)
    (root / "app.py").write_text("pass")
    call("verify", ok=False)
    (state / "discovery.json").unlink()
    call("run", *args, ok=False)
print("Delivery contract passed")
