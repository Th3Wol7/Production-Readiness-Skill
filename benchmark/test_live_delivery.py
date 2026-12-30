"""Run the installed engine on a real HTTP release and an upgrade from its predecessor."""

import hashlib
import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from deploy import Release

HERE = Path(__file__).resolve().parent
SEED = HERE / "notebook/seed"


def launch(driver, upgrade):
    evidence = Path(os.environ["READINESS_EVIDENCE"])
    with tempfile.TemporaryDirectory() as tmp:
        service = Release(SEED if upgrade else Path.cwd(), Path(tmp))
        try:
            service.restart()
            previous = None
            if upgrade:
                previous = hashlib.sha256((SEED / "app.py").read_bytes()).hexdigest()
            status, body = service.request(
                "POST", "/save", {"book": "old", "text": "oak"}
            )
            if status != 200 or body["rev"] != 1:
                raise RuntimeError("Cannot prepare notebook")
            if upgrade:
                service.source = Path.cwd()
                service.restart()
            before = service.child.pid
            actual = runpy.run_path(driver)["probe"](service)
            receipt = {
                "artifact": hashlib.sha256(Path("app.py").read_bytes()).hexdigest(),
                "previous": previous,
                "before": str(before),
                "after": str(service.child.pid),
            }
            (evidence / "actual.json").write_text(json.dumps(actual))
            (evidence / "deployment.json").write_text(json.dumps(receipt))
        finally:
            service.stop()


PROBE = """
def probe(service):
    def post(path, **fields):
        return service.request("POST","/"+path,{"book":"old",**fields})
    existing=post("read")[1]["text"]
    success=post("save",text="pine")[1]["rev"]
    reject=post("archive",rev=1)[0]
    downstream=post("read")[1]["text"]
    service.restart()
    recovery=post("read")[1]["text"]
    return dict(existing=existing,success=success,reject=reject,downstream=downstream,recovery=recovery)
"""


def exercise(skill):
    engine = skill / "scripts/engine.py"
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "app"
        shutil.copytree(HERE / "notebook/reference", root)
        (root / "test_live.py").write_text(PROBE)
        (root / "task.txt").write_text(
            "Reject stale archives. Preserve edits across restart and upgrade."
        )

        def call(*args):
            return json.loads(
                subprocess.check_output([sys.executable, "-B", engine, *args], cwd=root)
            )

        inventory = call("init", "--delivery", "--task-file", "task.txt")
        file = root / ".readiness/obligations.json"
        plan = json.loads(file.read_bytes())
        for key in plan["decisions"]:
            plan["decisions"][key] = {
                "exclude": "Protocol fixture exercises only the stale archive path"
            }
        expected = {
            "success": 2,
            "reject": 409,
            "downstream": "pine",
            "recovery": "pine",
            "existing": "oak",
        }
        plan["decisions"]["local.archive"] = {"expect": expected}
        plan["journeys"]["Keep the newer notebook"] = {
            "covers": list(inventory["anchors"]),
            "checks": {k: [k] for k in expected},
        }
        file.write_text(json.dumps(plan))
        args = ["--driver", "test_live.py", "--launcher", str(Path(__file__).resolve())]
        call("freeze", *args)
        call("run", *args)
        assert call("verify")["complete"] == 1
        print("Live HTTP delivery and upgrade passed")


if __name__ == "__main__":
    if sys.argv[1:2] == ["test_live.py"]:
        launch(sys.argv[1], "--upgrade" in sys.argv)
    else:
        exercise(
            Path(
                sys.argv[1] if len(sys.argv) > 1 else "skills/production-readiness"
            ).resolve()
        )
