"""Isolated behavioral holdout. Run with python holdout.py [path/to/gate.py]."""

import json
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory

APP = """
import json
from pathlib import Path
import sys

store = Path('store.json')
db = json.loads(store.read_text()) if store.exists() else {}
op, owner, value = sys.argv[1:]
if op == 'write':
    if not value.strip():
        sys.exit(2)
    db[owner] = value
    store.write_text(json.dumps(db))
elif op == 'read':
    print(db.get(owner, 'empty'))
elif op == 'remove':
    db.pop(owner, None)
    store.write_text(json.dumps(db))
elif op == 'backup':
    Path('backup.json').write_text(json.dumps(db))
elif op == 'version':
    print('1.0')
"""

CASES = {
    "journey": ("Remove a saved value", "db.pop(owner, None)", "pass"),
    "data": ("Read the complete value after restart", "= value\n", "= value[:2]\n"),
    "access": ("Keep owner records separate", "'empty'))", "db.get('a', 'empty')))"),
    "failure": ("Reject blank writes without data loss", "if not value.strip()", "if not value"),
    "operations": ("Restore all records from backup", "json.dumps(db))\nelif op == 'version'", "'{}')\nelif op == 'version'"),
    "release": ("Report installed version", "print('1.0')", "print('0.9')"),
}

PROBE = """
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory

def call(op, owner='a', value='', status=0):
    result = run([sys.executable, app, op, owner, value], cwd=root, capture_output=True, text=True)
    if result.returncode != status:
        raise RuntimeError((op, result.returncode, result.stderr))
    return result.stdout.strip()

app = Path('app.py').resolve()
case = sys.argv[1]
with TemporaryDirectory() as root:
    call('write', value='first')
    if case == 'journey':
        call('remove')
        ok = call('read') == 'empty'
    elif case == 'data':
        ok = call('read') == 'first'
    elif case == 'access':
        ok = call('read', 'b') == 'empty'
    elif case == 'failure':
        call('write', value=' ', status=2)
        ok = call('read') != 'empty'
    elif case == 'operations':
        call('backup')
        Path(root, 'backup.json').replace(Path(root, 'store.json'))
        ok = call('read') != 'empty'
    elif case == 'release':
        ok = call('version') == '1.0'
    print(case, 'pass' if ok else 'fail')
    sys.exit(0 if ok else 1)
"""


def trial(gate, fault, source):
    with TemporaryDirectory(prefix="holdout app ") as tmp:
        root = Path(tmp)
        (root / "app.py").write_text(source, encoding="utf-8")
        (root / "probe.py").write_text(PROBE, encoding="utf-8")

        def invoke(*args, succeeds=True):
            proc = run([sys.executable, *args], cwd=root, capture_output=True, text=True, timeout=90)
            if (proc.returncode == 0) != succeeds:
                raise RuntimeError((fault, args, proc.returncode, proc.stdout, proc.stderr))

        for area in CASES:
            invoke("probe.py", area, succeeds=area != fault)
        if gate:
            invoke(gate, "init")
            path = root / ".readiness/plan.json"
            plan = json.loads(path.read_text(encoding="utf-8"))
            if {check["area"] for check in plan["checks"]} != set(CASES):
                raise ValueError(plan)
            for check in plan["checks"]:
                area = check["area"]
                check.update(expect=CASES[area][0], argv=[sys.executable, "probe.py", area])
            path.write_text(json.dumps(plan), encoding="utf-8")
            invoke(gate, "freeze")
            invoke(gate, "run", succeeds=not fault)
            invoke(gate, "verify", succeeds=not fault)
        print(fault or "control", "OK", flush=True)


if __name__ == "__main__":
    gate = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
    trial(gate, None, APP)
    trial(gate, None, APP.replace("json.dumps(db)", "json.dumps(db, indent=2)"))
    for area, (_, old, new) in CASES.items():
        trial(gate, area, APP.replace(old, new))
