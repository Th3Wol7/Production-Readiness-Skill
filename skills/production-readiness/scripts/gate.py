"""Execute a reviewed release contract against the current working tree."""

import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

STATE = Path(".readiness")
PLAN = STATE / "plan.json"
LOCK = STATE / "lock.json"
REPORT = STATE / "evidence.json"
SEAL = STATE / "evidence.sha256"
AREAS = ("journey", "data", "access", "failure", "operations", "release")
IGNORED = {
    ".git",
    "node_modules",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_keys(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "Duplicate JSON key")
    return result


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check_path(path):
    info = path.lstat()
    require(
        not stat.S_ISLNK(info.st_mode)
        and getattr(info, "st_reparse_tag", 0)
        != getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", -1),
        f"Unsupported link: {path}",
    )
    require(
        stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode),
        f"Unsupported file: {path}",
    )


def snapshot():
    tree = hashlib.sha256()

    def visit(folder):
        for path in sorted(folder.iterdir(), key=str):
            if path == STATE or (path.name in IGNORED and path.is_dir()):
                continue
            check_path(path)
            if path.is_dir():
                visit(path)
                continue
            tree.update(os.fsencode(path.as_posix()) + b"\0")
            tree.update(str(path.stat().st_mode).encode() + b"\0")
            content = hashlib.sha256()
            with path.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    content.update(chunk)
            tree.update(content.digest())

    visit(Path("."))
    return tree.hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))


def matches(check, output):
    if "cases" not in check:
        return True
    try:
        observed = json.loads(output, object_pairs_hook=unique_keys)
        return canonical(observed) == canonical(check["cases"])
    except (ValueError, RecursionError):
        return False


def contract():
    raw = PLAN.read_bytes()
    plan = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_keys)
    require(
        isinstance(plan, dict)
        and set(plan) == {"checks"}
        and isinstance(plan["checks"], list),
        "Expected a checks array",
    )
    commands = set()
    ids = set()
    areas = set()
    for c in plan["checks"]:
        require(
            isinstance(c, dict)
            and set(c) - {"cases"} == {"id", "area", "expect", "argv"},
            "Use id, area, expect, argv and optional cases",
        )
        name, area, expect, argv = c["id"], c["area"], c["expect"], c["argv"]
        require(
            isinstance(name, str)
            and re.fullmatch(r"[a-zA-Z0-9_.-]+", name)
            and name.casefold() not in ids,
            f"Invalid or repeated id: {name}",
        )
        require(
            area in AREAS and isinstance(expect, str) and expect.strip(),
            f"{name}: invalid area or missing expectation",
        )
        require(
            isinstance(argv, list)
            and argv
            and all(
                isinstance(arg, str) and arg.strip() and "\0" not in arg for arg in argv
            ),
            f"{name}: supply an argument array",
        )
        require(
            Path(argv[0]).stem.lower() not in {"true", "echo", "exit", "printf"}
            and not any(
                x.lower() in {"-c", "-command", "/c", "-e", "--eval"} for x in argv
            ),
            f"{name}: use a reviewable probe file",
        )
        if "cases" in c:
            cases = c["cases"]
            require(
                isinstance(cases, dict)
                and all(k.strip() for k in cases)
                and len({canonical(v) for v in cases.values()}) >= 2,
                f"{name}: provide two or more named cases with different expected outcomes",
            )
        require(tuple(argv) not in commands, f"{name}: duplicate probe command")
        commands.add(tuple(argv))
        has_probe = False
        for arg in argv[1:]:
            if not arg.startswith("-") and Path(arg).is_file():
                has_probe = True
                path = Path(arg).resolve().relative_to(Path.cwd().resolve())
                require(
                    path.parts[0] != STATE.name
                    and not IGNORED.intersection(path.parts),
                    f"{name}: keep probe files in the project source tree",
                )
        require(has_probe, f"{name}: pass a versioned probe file as an argument")
        ids.add(name.casefold())
        areas.add(area)
    require(areas == set(AREAS), f"Missing areas: {sorted(set(AREAS) - areas)}")
    return plan["checks"], digest(raw)


def probe(check):
    started = time.time()
    with tempfile.TemporaryFile() as log:
        try:
            code = subprocess.run(
                check["argv"],
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=subprocess.STDOUT,
                check=False,
                timeout=300,
            ).returncode
            size = log.tell()
            if "cases" in check and size > 2048:
                tail = "Decision output exceeded 2048 bytes"
            else:
                log.seek(max(0, size - 2048))
                tail = log.read(2048).decode(
                    "utf-8", "strict" if "cases" in check else "replace"
                )
        except (OSError, UnicodeDecodeError, subprocess.TimeoutExpired) as exc:
            code, tail = None, str(exc)
    status = f"FAILED ({code})"
    if code == 0:
        status = "PASS" if matches(check, tail) else "FAILED (decision mismatch)"
    print(check["id"], status, flush=True)
    return {
        "id": check["id"],
        "exit": code,
        "started": started,
        "finished": time.time(),
        "tail": tail,
    }


def create(path, payload):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2)
        stream.write("\n")


def main(action, decisions):
    if action == "init":
        STATE.mkdir(mode=0o700, exist_ok=True)
        check_path(STATE)
        create(
            PLAN,
            {
                "checks": [
                    {"id": area, "area": area, "expect": "", "argv": []}
                    for area in AREAS
                ]
            },
        )
        print(f"Review and complete {PLAN} before freezing")
        return

    check_path(STATE)
    marker = STATE / "running"
    marker.mkdir()
    try:
        evaluate(action, decisions)
    finally:
        marker.rmdir()


def evaluate(action, decisions):
    for path in (PLAN, LOCK, REPORT, SEAL):
        if os.path.lexists(path):
            check_path(path)
    if action == "run":
        SEAL.unlink(missing_ok=True)
        REPORT.unlink(missing_ok=True)
    checks, fingerprint = contract()
    if action == "freeze":
        require(
            not decisions or any("cases" in c for c in checks),
            "Add a paired cases check before freezing",
        )
        create(LOCK, {"plan": fingerprint, "generation": uuid.uuid4().hex})
        print(f"Frozen {fingerprint}")
        return

    raw = LOCK.read_bytes()
    lock = json.loads(raw, object_pairs_hook=unique_keys)
    require(
        lock["plan"] == fingerprint and uuid.UUID(lock["generation"]).version == 4,
        "Plan differs from frozen contract",
    )
    context = {
        "lock": digest(raw),
        "source": snapshot(),
        "root": str(Path.cwd().resolve()),
        "gate": digest(Path(__file__).read_bytes()),
    }
    if action == "run":
        results = [probe(c) for c in checks]
        require(
            snapshot() == context["source"]
            and raw == LOCK.read_bytes()
            and digest(PLAN.read_bytes()) == fingerprint,
            "Files changed during run. Keep generated artifacts outside the tree",
        )
        create(REPORT, {**context, "results": results})
        with SEAL.open("x", encoding="ascii") as stream:
            stream.write(digest(REPORT.read_bytes()))

    data = REPORT.read_bytes()
    require(SEAL.read_bytes() == digest(data).encode(), "Evidence digest mismatch")
    report = json.loads(data, object_pairs_hook=unique_keys)
    results = report.pop("results")
    require(report == context, "Stale evidence or changed project")
    require(len(results) == len(checks), "Incomplete evidence")
    now = time.time()
    for c, row in zip(checks, results):
        require(
            row["id"] == c["id"]
            and matches(c, row["tail"])
            and type(row["exit"]) is int
            and row["exit"] == 0
            and now - 86400 <= row["started"] <= row["finished"] <= now,
            f"{c['id']}: failed or stale evidence. Inspect {REPORT}",
        )
    print(f"PASS: {len(results)} frozen checks verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("init", "freeze", "run", "verify"))
    parser.add_argument(
        "--decisions", action="store_true", help="require a cases check at freeze"
    )
    args = parser.parse_args()
    if args.decisions and args.action != "freeze":
        parser.error("--decisions applies only to freeze")
    try:
        main(args.action, args.decisions)
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        AttributeError,
        RecursionError,
    ) as error:
        sys.exit(f"BLOCKED: {error}")
