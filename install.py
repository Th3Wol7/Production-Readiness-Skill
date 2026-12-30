"""Install a standalone skill into one or more user skill directories."""

import argparse
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

SOURCE = Path(__file__).resolve().parent / "skills" / "production-readiness"
FILES = (
    "SKILL.md",
    "RUN.md",
    "HOOKS.md",
    "scripts/guard.py",
    "knowledge/fixes.json",
    "coverage.md",
    "ENGINE.md",
    "knowledge/rules.json",
    "knowledge/history.json",
    "knowledge/experiments.json",
    "knowledge/failures.json",
    "scripts/history.py",
    "knowledge/vocabulary.json",
    "scripts/delivery.py",
    "scripts/experience.py",
    "scripts/browser.cjs",
    "UX.md",
    "USABILITY.md",
    "scripts/usability.py",
    "scripts/usability.cjs",
    "scripts/impact.py",
    "scripts/ready.py",
    "scripts/behavior.py",
    "scripts/model.py",
    "scripts/semantics.py",
    "scripts/intent.py",
    "scripts/scenarios.py",
    "scripts/operations.py",
    "OPERATIONS.md",
    "INTENT.md",
    "SEMANTICS.md",
    "MODEL.md",
    "BEHAVIOR.md",
    "scripts/engine.py",
    "scripts/catalog.py",
    "scripts/gate.py",
    "scripts/finish.py",
    "scripts/preserve.py",
    "scripts/discover.py",
    "scripts/handoffs.py",
    "scripts/contrasts.py",
    "scripts/sweep.py",
    "scripts/retain.py",
)


def install(parent):
    parent = parent.expanduser().resolve()
    parent.mkdir(parents=True, exist_ok=True)
    target = parent / SOURCE.name
    if target.exists():
        if all(
            (target / f).is_file()
            and (target / f).read_bytes() == (SOURCE / f).read_bytes()
            for f in FILES
        ):
            print("Already installed:", target)
            return
        raise SystemExit(
            f"Move the existing installation aside before upgrading: {target}"
        )
    with TemporaryDirectory(dir=parent) as temp:
        stage = Path(temp) / SOURCE.name
        for name in FILES:
            (stage / name).parent.mkdir(parents=True, exist_ok=True)
            copyfile(SOURCE / name, stage / name)
        stage.rename(target)
    print("Installed:", target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", nargs="+", type=Path)
    for directory in parser.parse_args().directories:
        install(directory)
