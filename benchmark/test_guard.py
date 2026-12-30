"""Exercise real hook subprocesses without touching the user's settings."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

skill = Path(sys.argv[1]).resolve()
guard = skill / "scripts/guard.py"
ready = skill / "scripts/ready.py"


def event(phase, message="OK", session="trial"):
    packet = {
        "session_id": session,
        "cwd": str(app),
        "hook_event_name": phase,
        "last_assistant_message": message,
    }
    result = subprocess.check_output(
        [sys.executable, "-I", "-B", guard],
        input=json.dumps(packet).encode(),
        cwd=app,
        env=env,
    )
    return json.loads(result)


def search(*args):
    return subprocess.run(
        [sys.executable, "-B", ready, *args], cwd=app, capture_output=True, check=False
    )


with tempfile.TemporaryDirectory() as folder:
    home = Path(folder)
    app = home / "Demo app"
    app.mkdir()
    env = dict(os.environ, HOME=folder, USERPROFILE=folder, PYTHONPATH=str(app))
    conf = home / "settings.json"
    existing = {
        "other": True,
        "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "existing"}]}]},
    }
    conf.write_text(json.dumps(existing))
    for action in ("--install", "--install", "--remove", "--remove"):
        subprocess.check_call(
            [sys.executable, "-I", "-B", guard, action, conf], env=env
        )
        updated = json.loads(conf.read_bytes())
        if action == "--install":
            assert (
                len(updated["hooks"]["Stop"]) == 2
                and len(updated["hooks"]["UserPromptSubmit"]) == 1
            )
        else:
            assert updated == existing
    start = "UserPromptSubmit"
    assert "Discovery ran" in event(start)["hookSpecificOutput"]["additionalContext"]
    assert event("Stop") == {}
    (app / "app.py").write_text("print('example')")
    assert event("Stop", "Done")["decision"] == "block"
    assert event("Stop", "UNVERIFIED missing tests") == {}
    assert event("Stop", "UNVERIFIED missing tests\nREADY")["decision"] == "block"
    assert event("Stop", session="other")["decision"] == "block"
    event(start)
    assert event("Stop") == {}
    assert event("Stop", "Ready for production")["decision"] == "block"
    payload = "open('unexpected','w').close()"
    (app / "readiness.json").write_text(
        json.dumps({"release": [sys.executable, "-c", payload]})
    )
    (app / "sitecustomize.py").write_text(payload)
    assert event("Stop")["decision"] == "block"
    assert not (app / "unexpected").exists()
    assert not (app / ".readiness").exists()

    args = ["lookup", "--terms", "Django"]
    first = json.loads(search(*args).stdout)["fix_leads"]
    second = json.loads(search(*args, "--offset", "5").stdout)["fix_leads"]
    assert (
        first
        and second
        and not {r["source"] for r in first}.intersection(r["source"] for r in second)
    )
    assert search(*args, "--offset", "-1").returncode == 2
    assert search("init", "--offset", "1").returncode == 2
print(
    "Hook lifecycle, changed source, untrusted commands, settings and search paging passed"
)
