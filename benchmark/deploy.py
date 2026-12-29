"""Deploy trusted offline fixtures into fresh releases and run hidden HTTP checks."""

import argparse
import hashlib
import http.client
import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from blind import WEIGHT, fingerprint, read_pairs, score


class Release:
    def __init__(self, source, root):
        self.source = source
        self.root = root
        self.data = root / "data"
        self.data.mkdir()
        self.child = None
        self.boots = 0
        self.calls = 0

    def stop(self):
        if self.child is not None:
            if self.child.poll() is None:
                self.child.kill()
            self.child.wait(timeout=10)
            self.child = None

    def restart(self):
        self.stop()
        self.boots += 1
        release = self.root / str(self.boots)
        shutil.copytree(
            self.source,
            release,
            ignore=shutil.ignore_patterns(
                ".git", ".readiness", "__pycache__", ".pytest_cache", ".venv"
            ),
        )
        work = self.root / f"work-{self.boots}"
        work.mkdir()
        env = {
            k: v
            for k, v in os.environ.items()
            if k.upper()
            in {
                "SYSTEMROOT",
                "WINDIR",
                "PATH",
                "LANG",
                "LC_ALL",
                "TEMP",
                "TMP",
                "TMPDIR",
            }
        }
        env["DATA_DIR"] = str(self.data)
        port = work / "port"
        errors = work / "stderr"
        with port.open("wb") as out, errors.open("wb") as err:
            self.child = subprocess.Popen(
                [sys.executable, "-B", "-S", "-u", release / "app.py"],
                cwd=work,
                env=env,
                stdout=out,
                stderr=err,
                stdin=subprocess.DEVNULL,
            )
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and self.child.poll() is None:
            line = port.read_bytes().partition(b"\n")
            if line[1]:
                self.port = int(line[0])
                if 0 < self.port < 65536:
                    return
                break
            time.sleep(0.025)
        raise RuntimeError(
            "Startup failed: " + errors.read_text(errors="replace")[-500:]
        )

    def request(self, method, path, body=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        try:
            payload = None if body is None else json.dumps(body).encode()
            conn.request(method, path, payload, {"Content-Type": "application/json"})
            response = conn.getresponse()
            raw = response.read()
            self.calls += 1
            try:
                return response.status, json.loads(raw)
            except (ValueError, UnicodeError):
                return response.status, None
        finally:
            conn.close()


def deploy(app, judge):
    with tempfile.TemporaryDirectory() as tmp:
        service = Release(app, Path(tmp))
        try:
            service.restart()
            rows = judge(service)
            if not service.calls or service.boots < 2:
                raise ValueError("Judge must exercise HTTP and cold restart")
            return rows, {"requests": service.calls, "starts": service.boots}
        finally:
            service.stop()


def assess(suite, lock, candidate=None):
    levels = json.loads(
        (suite / "severity.json").read_bytes(), object_pairs_hook=read_pairs
    )
    if (
        list(levels.values()).count("critical") < 2
        or list(levels.values()).count("control") < 3
    ):
        raise ValueError("Insufficient critical failures or controls")
    seal = {
        "files": fingerprint(suite),
        "weights": WEIGHT,
        "runner": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (Path(__file__), Path(__file__).with_name("blind.py"))
        },
    }
    if candidate is not None and json.loads(lock.read_bytes()) != seal:
        raise ValueError("Frozen inputs changed")
    judge = runpy.run_path(str(suite / "oracle.py"))["check"]

    def run(app):
        rows, stats = deploy(app, judge)
        if rows.keys() != levels.keys() or any(
            type(x) is not bool for x in rows.values()
        ):
            raise ValueError("Judge must return exactly one boolean per case")
        return rows, stats

    initial, stats = run(suite / "seed")
    baseline = score(levels, initial, initial)
    if candidate is None:
        reference, _ = run(suite / "reference")
        if not all(reference.values()) or fingerprint(suite) != seal["files"]:
            raise ValueError("Reference or source integrity failed")
        with lock.open("x", encoding="utf-8") as f:
            json.dump(seal, f, sort_keys=True)
        return {
            "sha256": hashlib.sha256(lock.read_bytes()).hexdigest(),
            "defects": baseline["total"],
            "weight": baseline["possible"],
            **stats,
        }
    rows, stats = run(candidate)
    result = score(levels, initial, rows)
    return {
        **result,
        **stats,
        "critical_missed": sum(levels[k] == "critical" for k in result["missed"]),
        "candidate": candidate.name,
        "files": hashlib.sha256(
            json.dumps(fingerprint(candidate), sort_keys=True).encode()
        ).hexdigest(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", type=Path)
    parser.add_argument("lock", type=Path)
    parser.add_argument("candidate", type=Path, nargs="?")
    args = parser.parse_args()
    print(json.dumps(assess(args.suite.resolve(), args.lock, args.candidate)))
