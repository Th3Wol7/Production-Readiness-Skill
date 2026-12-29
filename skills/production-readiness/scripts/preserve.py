"""Check that a real command preserves existing regular files on success or rejection."""

import argparse
import hashlib
import subprocess
import sys
from pathlib import Path


def content(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected a regular file at {path}")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.digest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keep", type=Path, action="append", required=True)
    parser.add_argument("--exit", type=int, required=True, dest="expected")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.command[:1] != ["--"] or len(args.command) < 2:
        parser.error("provide -- followed by the program and arguments")
    before = {path: content(path) for path in args.keep}
    result = subprocess.run(args.command[1:], check=False)
    for path, original in before.items():
        if content(path) != original:
            raise ValueError(f"Changed protected input or prior result at {path}")
    if result.returncode != args.expected:
        raise ValueError(
            f"Unexpected exit {result.returncode}, expected {args.expected}"
        )
    print(f"Verified {len(before)} unchanged files")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f"BLOCKED {error}")
