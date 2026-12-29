"""Run the release command and bind its exit status to unchanged source."""

import argparse
import hashlib
import os
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import gate

PROOF = gate.STATE / "release.sha256"


def fingerprint(args):
    digest = hashlib.sha256(gate.snapshot().encode())
    for path in (gate.PLAN, gate.LOCK, Path(__file__), Path(gate.__file__)):
        if path.exists():
            gate.check_path(path)
            digest.update(hashlib.sha256(path.read_bytes()).digest())
        else:
            digest.update(bytes(32))
    for field in [str(Path.cwd().resolve()), *args]:
        digest.update(b"\0" + os.fsencode(field))
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run", "verify"))
    parser.add_argument("command", nargs=argparse.REMAINDER)
    options = parser.parse_args()
    command = options.command
    if command[:1] == ["--"]:
        command = command[1:]
    if not command:
        parser.error("missing release command")
    gate.STATE.mkdir(exist_ok=True)
    gate.check_path(gate.STATE)
    if options.action == "verify":
        gate.check_path(PROOF)
        gate.require(
            PROOF.read_text() == fingerprint(command),
            "Source or command changed. Rebuild.",
        )
    else:
        PROOF.unlink(missing_ok=True)
        before = fingerprint(command)
        subprocess.run(command, check=True)
        gate.require(
            before == fingerprint(command), "Inputs changed during release. Rebuild."
        )
        with PROOF.open("x", encoding="ascii") as f:
            f.write(before)
    print("Release command and source match")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"BLOCKED {error}")
