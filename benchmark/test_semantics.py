"""Use a service that gives consistent answers, including one wrong quantity."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

skill = Path(sys.argv[1]).resolve()
entry = skill / "scripts/ready.py"
example = (
    (skill / "SEMANTICS.md")
    .read_text(encoding="utf8")
    .split("\x60\x60\x60python\n")[1]
    .split("\x60\x60\x60")[0]
)
service = """
from http.server import HTTPServer, BaseHTTPRequestHandler
import json,sys
class Desk(BaseHTTPRequestHandler):
    def send(self,status):
        body=json.dumps({"available":self.server.available}).encode()
        self.send_response(status)
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        self.send(200)
    def do_POST(self):
        n=json.loads(self.rfile.read(int(self.headers["Content-Length"])))["units"]
        if n<=0 or n>self.server.available:
            return self.send(409)
        self.server.available -= n
        self.send(200)
with HTTPServer(("127.0.0.1",int(sys.argv[1])),Desk) as server:
    server.available=4
    server.serve_forever()
"""


def run(*args, code=0):
    proc = subprocess.run(
        [
            sys.executable,
            "-B",
            entry,
            "model",
            "api.json",
            "--brief",
            "brief.md",
            *args,
        ],
        capture_output=True,
        cwd=root,
        timeout=90,
        check=False,
    )
    assert proc.returncode == code, (
        proc.returncode,
        proc.stderr[-450:],
        proc.stdout[-500:],
    )
    return json.loads(proc.stdout) if proc.stdout else {}


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    api = {"paths": {"/state": {"get": {}}, "/summary": {"get": {}}}}
    for key in ("ship", "send"):
        api["paths"]["/" + key] = {
            "post": {
                "requestBody": {
                    "content": {"application/json": {"example": {"units": 2}}}
                }
            }
        }
    (root / "api.json").write_text(json.dumps(api))
    (root / "brief.md").write_text(
        "A shipment reduces available units by its quantity. "
        "A shipment above the available quantity must be refused.\n"
        "The summary and warehouse must agree after each action.\nMaximum 4 units."
    )
    (root / "policy.py").write_text(example)
    app = root / "app.py"
    app.write_text(service)
    assert run()["obligations"]
    opts = ["--policy", "policy.py"]
    launch = [
        *opts,
        "--seal",
        "lock.json",
        "--budget",
        "9",
        "--",
        sys.executable,
        "-B",
        "{root}/app.py",
        "{port}",
    ]
    assert run(*opts, "--freeze", "lock.json")["status"] == "FROZEN"
    preview = run("--shape", *launch[launch.index("--") :])
    assert preview == {
        "reader": "/state",
        "shape": {"available": "int"},
        "status": "PREVIEW",
    }
    ok = run(*launch)
    assert ok["status"] == "PASSED" and ok["business"]["unmapped_lines"] == [3]
    assert all(
        ok["business"]["checks"][key] for key in ("capacity", "quantity", "ledger")
    )
    assert any("line" in src for src in ok["business"]["origins"].values())
    app.write_text(service.replace("-= n", "-= 1"))
    wrong = run(*launch, code=1)
    assert wrong["status"] == "BLOCKED" and not wrong["violations"]
    assert "quantity" in {v["rule"] for v in wrong["business"]["discrepancies"]}
    (root / "policy.py").write_text("open('executed', 'w').close()")
    assert not run(*launch, code=1)
    assert not (root / "executed").exists()
    (root / "policy.py").write_text(
        example.replace('if route == "/ship"', 'if route == "/never"')
    )
    run(*opts, "--freeze", "next.json")
    launch[3] = "next.json"
    blocked = run(*launch, code=1)
    assert blocked["business"]["unexercised"] == ["capacity", "quantity"]
    app.write_text(service)
    (root / "policy.py").write_text(
        example + "\ndef check(*args): raise UnboundLocalError('shape')\n"
    )
    run(*opts, "--freeze", "missing.json")
    launch[3] = "missing.json"
    missing = run(*launch, code=1)
    assert missing["business"]["policy_errors"]["/ship"]["type"] == "UnboundLocalError"
    assert not missing["business"]["discrepancies"]
print("Verified independent arithmetic, report agreement, missing coverage and drift")
