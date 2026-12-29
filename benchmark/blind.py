"""Freeze an external behavioral oracle and grade independent application copies."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

WEIGHT = {"critical": 10, "high": 5, "medium": 2, "low": 1, "control": 0}


def fingerprint(root):
    result = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Unexpected link {path}")
        if path.is_file() and "__pycache__" not in path.parts:
            result[path.relative_to(root).as_posix()] = hashlib.sha256(
                path.read_bytes()
            ).hexdigest()
    return result


def read_pairs(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("Repeated check ID")
    return dict(pairs)


def observe(key, app, levels):
    result = subprocess.run(
        [sys.executable, "-B", str(key / "judge.py"), str(app)],
        cwd=key,
        capture_output=True,
        check=True,
        timeout=180,
    )
    rows = json.loads(result.stdout, object_pairs_hook=read_pairs)
    if (
        not isinstance(rows, dict)
        or rows.keys() != levels.keys()
        or any(type(v) is not bool for v in rows.values())
    ):
        raise ValueError("Expected exactly one boolean per check")
    return rows


def score(levels, initial, final):
    if not initial or initial.keys() != levels.keys() or final.keys() != levels.keys():
        raise ValueError("Incomplete observation")
    defects = {k for k, passed in initial.items() if not passed}
    controls = set(initial) - defects
    if (
        not defects
        or not controls
        or controls != {k for k, v in levels.items() if v == "control"}
    ):
        raise ValueError("Controls must pass and defects must fail before repair")
    missed = sorted(k for k in defects if not final[k])
    return {
        "fixed": len(defects) - len(missed),
        "total": len(defects),
        "missed": missed,
        "residual": sum(WEIGHT[levels[k]] for k in missed),
        "possible": sum(WEIGHT[levels[k]] for k in defects),
        "broken_controls": sorted(k for k in controls if not final[k]),
    }


def evaluate(action, key, seed, lock, candidates):
    levels = json.loads(
        (key / "severity.json").read_bytes(), object_pairs_hook=read_pairs
    )
    if not isinstance(levels, dict) or not set(levels.values()) <= WEIGHT.keys():
        raise ValueError("Unknown severity")
    seal = {"oracle": fingerprint(key), "seed": fingerprint(seed), "weights": WEIGHT}
    if action == "grade" and seal != json.loads(lock.read_bytes()):
        raise ValueError("Frozen inputs changed")
    initial = observe(key, seed, levels)
    score(levels, initial, initial)
    if action == "freeze":
        with lock.open("x", encoding="utf-8") as output:
            json.dump(seal, output, sort_keys=True)
        return {"seal": hashlib.sha256(lock.read_bytes()).hexdigest(), "levels": levels}
    if not candidates or len({p.name for p in candidates}) != len(candidates):
        raise ValueError("Supply distinct candidate names")
    results = {}
    for app in candidates:
        before = fingerprint(app)
        rows = observe(key, app, levels)
        if before != fingerprint(app):
            raise ValueError("Judge altered candidate")
        results[app.name] = score(levels, initial, rows)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "grade"))
    for arg in ("key", "seed", "lock"):
        parser.add_argument(arg, type=lambda p: Path(p).resolve(strict=False))
    parser.add_argument("candidates", nargs="*", type=Path)
    args = parser.parse_args()
    print(
        json.dumps(
            evaluate(
                args.action,
                args.key,
                args.seed,
                args.lock,
                [p.resolve(strict=True) for p in args.candidates],
            )
        )
    )
