"""Separate evidence gaps from real observations and checker failures."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

skill = Path(sys.argv[1]).resolve()
example = (
    (skill / "INTENT.md")
    .read_text(encoding="utf8")
    .split("\x60\x60\x60python\n")[1]
    .split("\x60\x60\x60")[0]
)


def call(option, lock, code=0):
    proc = subprocess.run(
        [
            sys.executable,
            "-B",
            skill / "scripts/ready.py",
            "intent",
            "decision.py",
            option,
            lock,
        ],
        cwd=root,
        capture_output=True,
        timeout=20,
        check=False,
    )
    assert proc.returncode == code, (proc.stderr, proc.stdout)
    return json.loads(proc.stdout) if proc.stdout else {}


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    policy = root / "decision.py"
    policy.write_text(example)
    terms = root / "terms.txt"
    terms.write_text("A booking of three seats costs 30 credits.")
    first = call("--freeze", "a.json")
    assert first["decisions"][0]["survivors"] == ["per seat"]
    err = call("--seal", "a.json", 1)
    assert len(err["errors"]) == 3 and not err["violations"]
    (root / "quote.py").write_text("import sys\nprint(10*min(int(sys.argv[1]),3))")
    bad = call("--seal", "a.json", 1)
    assert bad["runs"] == 3 and [v["case"] for v in bad["violations"]] == [{"seats": 4}]
    terms.write_text("A booking of three seats costs 30 credits. Changed.")
    assert not call("--seal", "a.json", 1)
    policy.write_text(
        example.replace("lambda x: 10,", 'lambda x: min(3,x["seats"])*10,')
    )
    assert call("--freeze", "b.json")["decisions"][0]["evidence_needed"] == {"seats": 4}
    unsure = call("--seal", "b.json", 1)
    assert (
        unsure["pending"] == ["price"]
        and unsure["runs"] == 2
        and not unsure["violations"]
    )
    policy.write_text(example.replace("}, 30,", "}, 31,"))
    call("--freeze", "c.json")
    conflict = call("--seal", "c.json", 1)
    assert conflict["runs"] == 0 and conflict["pending"] and not conflict["violations"]
    policy.write_text(example.replace("[1, 2, 3, 4]", "[2, 3, 4]"))
    assert "Missing fresh control" in call("--freeze", "d.json")["decisions"][0]["gaps"]
    policy.write_text("raise RuntimeError('changed')")
    assert not call("--seal", "d.json", 1)
print(
    "Independent intent, ambiguity, contradiction, control, drift and real outcome checks passed"
)
