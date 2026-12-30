"""Local prompt and completion hooks. Never run a project's build commands."""

import argparse
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

HERE = Path(__file__).resolve().parent
READY = HERE / "ready.py"
CACHE = Path.home() / ".production-readiness" / "sessions"
EVENTS = ("UserPromptSubmit", "Stop")
MARKERS = {
    ".git",
    ".readiness",
    "readiness.json",
    "src",
    "app",
    "Dockerfile",
    "package.json",
    "pom.xml",
    "go.mod",
    "Cargo.toml",
    "pyproject.toml",
    "Gemfile",
}
SOURCE = {
    ".js",
    ".ts",
    ".tsx",
    ".jsx",
    ".vue",
    ".svelte",
    ".mjs",
    ".cjs",
    ".html",
    ".css",
    ".scss",
    ".py",
    ".rb",
    ".go",
    ".rs",
    ".php",
    ".java",
    ".kt",
    ".cs",
    ".fs",
    ".swift",
    ".sql",
    ".cpp",
    ".c",
    ".h",
    ".dart",
    ".sh",
    ".ps1",
    ".scala",
    ".ex",
    ".tf",
    ".lua",
}
SKIP = {
    ".git",
    ".readiness",
    "node_modules",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".gradle",
    ".idea",
    ".next",
    "coverage",
}
CLAIM = re.compile(
    r"\b(?:production[- ]ready|ready (?:for (?:production|release)|to (?:deploy|ship)))\b"
    r"|^\W*(?:READY|VERIFIED)\b",
    re.IGNORECASE | re.MULTILINE,
)
INCOMPLETE = re.compile(r"^(?:BLOCKED|UNVERIFIED)\s*[-: ]\s*\S.{7,}", re.MULTILINE)


def replace(path, data):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        f.write(data)
    try:
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def configure(path, remove):
    original = path.read_bytes() if path.exists() else b"{}"

    def unique(pairs):
        if len(dict(pairs)) != len(pairs):
            raise ValueError("Duplicate setting")
        return dict(pairs)

    settings = json.loads(original, object_pairs_hook=unique)
    command = [sys.executable, "-I", "-B", str(Path(__file__).resolve())]
    if os.name == "nt":
        command = subprocess.list2cmdline(command).replace("\\", "/")
        if any(c in command for c in "&|$<>;()%!^\x60"):
            raise ValueError("Use a shell-safe installation path")
    else:
        command = shlex.join(command)
    tree = settings.setdefault("hooks", {})
    for event in EVENTS:
        groups = tree.setdefault(event, [])
        item = {"hooks": [{"type": "command", "command": command, "timeout": 90}]}
        if remove:
            groups[:] = [g for g in groups if g != item]
            if not groups:
                del tree[event]
        elif item not in groups:
            groups.append(item)
    if not tree:
        settings.pop("hooks")
    if settings != json.loads(original):
        if path.exists():
            backup = path.with_name(path.name + ".before-readiness")
            if not backup.exists():
                with backup.open("xb") as f:
                    f.write(original)
            if path.read_bytes() != original:
                raise ValueError("Settings changed. Retry")
        replace(path, (json.dumps(settings, indent=2) + "\n").encode())
    print(path, "removed" if remove else "configured", command)


def project():
    root = Path.cwd().resolve()
    if root == Path.home().resolve() or root == root.parent:
        return False
    return not any(root.iterdir()) or any(
        p.name in MARKERS or p.suffix.lower() in SOURCE for p in root.iterdir()
    )


def stamp():
    def fail(error):
        raise error

    digest = hashlib.sha256()
    extensions = SOURCE | {
        ".yaml",
        ".yml",
        ".toml",
        ".json",
        ".lock",
        ".xml",
        ".gradle",
    }
    for folder, dirs, files in os.walk(".", onerror=fail):
        dirs[:] = sorted(
            name
            for name in dirs
            if name not in SKIP and not (Path(folder) / name).is_symlink()
        )
        for name in sorted(files):
            p = Path(folder) / name
            if name not in MARKERS and p.suffix.lower() not in extensions:
                continue
            if p.is_symlink() or not p.is_file():
                continue
            digest.update(os.fsencode(p) + b"\0")
            content = hashlib.sha256()
            with p.open("rb") as f:
                for chunk in iter(lambda: f.read(131072), b""):
                    content.update(chunk)
            digest.update(content.digest())
    return digest.hexdigest()


def check(*args, prompt=""):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("PYTHON")}
    env["PYTHONNOUSERSITE"] = "1"
    result = subprocess.run(
        [sys.executable, "-s", "-B", READY, *args],
        input=prompt.encode("utf8"),
        capture_output=True,
        timeout=60,
        env=env,
        check=False,
    )
    report = json.loads(result.stdout)
    if result.returncode or report["status"] not in ("DISCOVERY", "VERIFIED"):
        raise ValueError("Readiness check failed")
    return report


def handle(event):
    phase = event["hook_event_name"]
    if phase not in EVENTS:
        raise ValueError("Unsupported event")
    os.chdir(event["cwd"])
    key = hashlib.sha256(
        (event["session_id"] + "\0" + str(Path.cwd().resolve())).encode()
    ).hexdigest()
    memo = CACHE / (key + ".json")
    if phase == "UserPromptSubmit":
        memo.unlink(missing_ok=True)
        if not project():
            if Path.cwd().resolve() in (
                Path.home().resolve(),
                Path.cwd().resolve().parent,
            ):
                return {}
            return {
                "hookSpecificOutput": {
                    "hookEventName": phase,
                    "additionalContext": f"For a new application use {HERE.parent / 'SKILL.md'} before editing. "
                    "Start discovery from the actual project root.",
                }
            }
        replace(memo, json.dumps({"before": stamp()}).encode())
        report = check("--terms", "-", prompt=event.get("prompt", ""))
        matches = report["suggest"]
        ids = ", ".join(row["id"] for row in matches["experiments"]) or "none"
        hypothesis = (
            ", ".join(row["id"] for row in matches.get("request_only", [])) or "none"
        )
        info = f"Discovery ran in this project. {len(report['contracts'])} contracts, {len(report['web_signals'])} web signals."
        return {
            "hookSpecificOutput": {
                "hookEventName": phase,
                "additionalContext": f"Production readiness. {info} Candidate experiments: {ids}. Request only, unconfirmed: {hypothesis}. "
                f"Upstream fix leads: {len(matches['fix_leads'])}. For app work read {HERE.parent / 'SKILL.md'} now. "
                f"Use {READY} for scoped discovery, reviewed checks and --verify after edits. "
                "For unrelated questions answer normally.",
            }
        }
    message = event.get("last_assistant_message") or ""
    if INCOMPLETE.search(message) and not CLAIM.search(message):
        return {}
    if not memo.exists() and not project():
        return {}
    if (
        memo.exists()
        and not CLAIM.search(message)
        and json.loads(memo.read_bytes())["before"] == stamp()
    ):
        return {}
    if not memo.exists():
        check()
    if check("--verify")["status"] != "VERIFIED":
        raise ValueError("Missing proof")
    return {}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--install", type=Path)
    parser.add_argument("--remove", type=Path)
    args = parser.parse_args()
    if args.install or args.remove:
        if args.install and args.remove:
            parser.error("Select one action")
        configure(args.install or args.remove, bool(args.remove))
        return
    event = json.load(sys.stdin.buffer)
    try:
        reply = handle(event)
    except (OSError, KeyError, ValueError, subprocess.TimeoutExpired):
        reason = (
            f"Production readiness needs fresh evidence. Read {HERE.parent / 'SKILL.md'} and "
            f"run {READY} from the project. Review and repair, then --run and --verify. "
            "If genuinely blocked, report a line starting UNVERIFIED with the specific missing "
            "evidence and no readiness claim."
        )
        if event["hook_event_name"] == "Stop":
            reply = {"decision": "block", "reason": reason}
        else:
            reply = {
                "hookSpecificOutput": {
                    "hookEventName": "UserPromptSubmit",
                    "additionalContext": reason,
                }
            }
    print(json.dumps(reply))


if __name__ == "__main__":
    main()
