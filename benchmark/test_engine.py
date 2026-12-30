"""Black-box acceptance tests for a packaged release and its independent reader."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

skill = Path(__file__).resolve().parents[1] / "skills/production-readiness"
if len(sys.argv) > 1:
    skill = Path(sys.argv[1]).resolve()
engine = skill / "scripts/engine.py"


def call(*args, ok=True):
    result = subprocess.run([sys.executable, "-B", engine, *args], cwd=root, capture_output=True)
    assert (result.returncode == 0) == ok, (args, result.stderr, result.stdout)
    assert b"PRIVATE" not in result.stdout + result.stderr
    return json.loads(result.stdout) if ok else None


with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    app = root / "service.py"
    app.write_text("import sqlite3\n")
    (root / "README.md").write_text("argparse urllib requests FastAPI")
    (root / "tests").mkdir()
    driver = root / "tests/probe.py"
    driver.write_text("""import json, sys, subprocess
subprocess.run([sys.executable, '-B', 'service.py', sys.argv[1]], check=True)
print(json.dumps({'result': 'done'}))
""")
    state = root / ".readiness"
    rules = call("scan")
    assert rules and {r["topic"] for r in rules} == {"storage"}
    call("init", "--add", "cli", "--add", "files")
    call("init", ok=False)
    path = state / "obligations.json"
    plan = json.loads(path.read_bytes())
    call("freeze", "--driver", "tests/probe.py", ok=False)
    decisions = plan["decisions"]
    for key in decisions:
        decisions[key] = {"exclude": "This fixture has no other in-scope workflows."}
    plan["decisions"]["local.transfer"] = {"expect": {
        "result": "done", "@out.csv": [["value"], ["PRIVATE"]],
        "@store.sqlite": {"events": [[1]]}, "@out.json": {"n": 1}}}
    path.write_text(json.dumps(plan))
    call("freeze", "--driver", "tests/probe.py")
    call("run", "--driver", "tests/probe.py", ok=False)
    call("verify", ok=False)
    good = """import sys, sqlite3
from pathlib import Path
p = Path(sys.argv[1])
(p/'out.csv').write_text('value\\\\nPRIVATE\\\\n')
(p/'out.json').write_text('{"n":1}')
with sqlite3.connect(p/'store.sqlite') as c:
    c.execute('create table events (id integer)')
    c.execute('insert into events values (1)')
""".replace("\\\\n", "\\n")
    for bad in [good.replace("values (1)", "values (2)"),
                good.replace('PRIVATE', 'wrong'), good.replace('{"n":1}', '{"n":true}'),
                good.replace('{"n":1}', '{"n":0,"n":1}')]:
        app.write_text(bad)
        call("run", "--driver", "tests/probe.py", ok=False)
    app.write_text(good)
    call("run", "--driver", "tests/probe.py")
    call("verify")
    assert b"PRIVATE" not in (state / "observations.json").read_bytes()
    app.write_text(good + "\nimport logging\nlogging.info(123)\n")
    call("verify", ok=False)
    call("run", "--driver", "tests/probe.py", ok=False)
    app.write_text(good)
    call("verify", ok=False)
    call("run", "--driver", "tests/probe.py")
    app.write_text(good + "\nimport logging\nlogging.info(123)\n")
    delta = call("reconcile")
    assert delta["missing"] and not delta["pending"]
    patch = delta["patch"]
    draft = state / "extension.json"
    draft.write_text(json.dumps(patch))
    call("extend", ok=False)
    for key in patch["decisions"]:
        patch["decisions"][key] = {"exclude": "Fixture logging has no operational recipients"}
    draft.write_text(json.dumps(patch))
    call("extend")
    assert not call("reconcile")["missing"]
    call("extend", ok=False)
    call("verify", ok=False)
    call("run", "--driver", "tests/probe.py")
    call("verify")
    addition = state / "extension-0001.json"
    previous = addition.read_bytes()
    addition.write_bytes(previous.replace(b"Fixture", b"Changed"))
    call("verify", ok=False)
    addition.write_bytes(previous)
    driver.write_text("print('{}')")
    call("run", "--driver", "tests/probe.py", ok=False)
    path.write_text("{}")
    call("verify", ok=False)
print("Independent verification passed")
