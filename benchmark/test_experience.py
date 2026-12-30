"""Check delivery mode using a real browser against a disposable HTTP process."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
engine = (
    Path(sys.argv[2])
    if len(sys.argv) > 2
    else here.parent / "skills/production-readiness"
).resolve() / "scripts/engine.py"
launcher = Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)

    def run(*args, ok=True):
        p = subprocess.run(
            [sys.executable, "-B", engine, *args], cwd=root, capture_output=True
        )
        assert (p.returncode == 0) == ok, (args, p.stdout, p.stderr)
        return json.loads(p.stdout) if ok else None

    (root / "task.txt").write_text("Book a seat with a capacity limit.")
    (root / "index.html").write_text("""<!doctype html><title>Box office</title>
<button onclick="this.textContent='Reserved'">Submit</button>""")
    (root / "test_flow.cjs").write_text("""
(async()=>{
 const browser=await require(process.env.LAUNCH)();
 try {
 await require(process.env.READINESS_BROWSER)(browser,process.argv[2],{
   reserve:async(page,mode)=>{
     if(mode==='phone')await page.getByRole('button').tap();
     else {await page.keyboard.press('Tab');await page.keyboard.press('Enter');}
     return page.getByText('Reserved');
   }
 });
 } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
""")
    (root / "test_probe.py").write_text("""import os,sys,subprocess,json,pathlib
folder=pathlib.Path(os.environ['READINESS_EVIDENCE'])
if not os.getenv('NO_UI'):
 subprocess.run(['node','test_flow.cjs',sys.argv[1]],check=True)
(folder/'actual.json').write_text(json.dumps(dict.fromkeys('success existing downstream reject recovery'.split(),True)))
""")
    (
        root / "test_launcher.py"
    ).write_text("""import os,sys,subprocess,pathlib,json,http.server,threading
with http.server.ThreadingHTTPServer(('127.0.0.1',0),http.server.SimpleHTTPRequestHandler) as server:
 threading.Thread(target=server.serve_forever,daemon=True).start()
 subprocess.run([sys.executable,'-B',sys.argv[1],f'http://127.0.0.1:{server.server_port}/'],check=True)
 server.shutdown()
# Stub only the deployment receipt. test_live_delivery exercises actual replacement.
pathlib.Path(os.environ['READINESS_EVIDENCE'],'deployment.json').write_text(json.dumps(dict(artifact='app',before='a',after='b',previous=None)))
""")
    os.environ["LAUNCH"] = str(launcher)
    inv = run("init", "--delivery", "--fresh-only", "--task-file", "task.txt")
    assert inv["web"] and "race" in inv["contrasts"] and "bounds" in inv["contrasts"]
    state = root / ".readiness"
    file = state / "obligations.json"
    plan = json.loads(file.read_bytes())
    plan["decisions"] = {
        key: {"exclude": "Fixture exercises browser evidence only"}
        for key in plan["decisions"]
    }
    cases = "success existing downstream reject recovery".split()
    plan["decisions"]["local.seat"] = {"expect": dict.fromkeys(cases, True)}
    row = {"covers": list(inv["anchors"]), "checks": {k: [k] for k in cases}}
    plan["journeys"]["Book a seat"] = row
    file.write_text(json.dumps(plan))
    args = ["--launcher", "test_launcher.py", "--driver", "test_probe.py"]
    run("freeze", *args, ok=False)
    row["screen"] = "reserve"
    plan["study"] = {
        "author": "maker",
        "tasks": [
            {
                "goal": "Reserve one seat for the performance",
                "mode": mode,
                "id": "reserve",
                "budget": 10,
                "effects": "local:book",
            }
            for mode in ("pointer", "touch", "keyboard")
        ],
    }
    file.write_text(json.dumps(plan))
    run("freeze", *args)
    os.environ["NO_UI"] = "1"
    run("run", *args, ok=False)
    del os.environ["NO_UI"]
    def unified(action, code):
        p = subprocess.run(
            [sys.executable, "-B", engine.with_name("ready.py"), action],
            cwd=root, capture_output=True,
        )
        assert p.returncode == code, (p.stderr, p.stdout[-500:])
        return json.loads(p.stdout)["status"]

    assert unified("--run", 2) == "REVIEW"
    assert unified("--verify", 1) == "BLOCKED"
    run("verify", ok=False)
    review = state / "visual-review.json"
    record = json.loads(review.read_bytes())
    record["pass"] = True
    record["findings"] = {
        k: "Synthetic validation fixture for " + k for k in record["findings"]
    }
    review.write_text(json.dumps(record))
    run("verify", ok=False)
    packet = json.loads((state / "study.json").read_bytes())
    rows = [
        dict(
            id=t["id"],
            mode=t["mode"],
            actions=["key" if t["mode"] == "keyboard" else "click"],
            checks={"saved": True},
            claimed=True,
            errors=0,
            overflow=False,
            dialogs=0,
            issues={},
            effects=dict(source="local:book", commits=[1], changes=[1], outside=0),
            audits=3,
            tabs=[], travel=[],
            first="Choose a seat",
            note="Reservation stayed saved",
            ease=6,
        )
        for t in packet["tasks"]
    ]
    (state / "usability.json").write_text(
        json.dumps({**packet, "rows": rows, "reviewer": "independent"})
    )
    assert record["copy_review"] == {"vague": ""}
    run("verify", ok=False)
    record["copy_review"]["vague"] = "Synthetic submit control for the review test"
    review.write_text(json.dumps(record))
    run("verify", ok=False)
    assert set(record["frame_review"]) == {"reserve/desktop", "reserve/phone"}
    for key in record["frame_review"]:
        record["frame_review"][key] = "Entry exposes booking and saved seat status is visible on " + key
    review.write_text(json.dumps(record))
    assert run("verify")["upgrade_tested"] is False
    del record["findings"]["alternatives"]
    review.write_text(json.dumps(record))
    run("verify", ok=False)
    record["findings"]["alternatives"] = "Two distinct paths were compared on mobile"
    review.write_text(json.dumps(record))
    assert run("verify")["upgrade_tested"] is False
    assert unified("--verify", 0) == "VERIFIED"
    next(state.glob("fresh-*.png")).write_bytes(b"changed")
    assert unified("--verify", 1) == "BLOCKED"
    run("verify", ok=False)
print("Live browser gate, missing coverage, review and screenshot integrity passed")
