# Production Readiness Skill

[![Acceptance](https://github.com/Th3Wol7/Production-Readiness-Skill/actions/workflows/acceptance.yml/badge.svg)](https://github.com/Th3Wol7/Production-Readiness-Skill/actions/workflows/acceptance.yml)

Define release requirements before building. Keep them across sessions and reject failed, incomplete or stale test evidence. The [skill](production-readiness/SKILL.md) guides product review. The [gate](production-readiness/scripts/gate.py) runs the checks you define.

## Install

Use Python 3.10+ with no third-party packages. Replace the example path with your development tool's user skills directory. Pass multiple directories to install for multiple tools.

```sh
git clone https://github.com/Th3Wol7/Production-Readiness-Skill.git
cd Production-Readiness-Skill
python install.py /path/to/user/skills
```

Alternatively copy the entire production-readiness folder into a skill search path. Start a fresh session and ask it to load production-readiness and locate scripts/gate.py. For automatic use add this to your user instructions.

> For application development, fixes, deployment and release reviews, load production-readiness before making changes and follow its evidence requirements before declaring readiness.

Reinstalling identical files is safe. To upgrade, move the old installation outside the search path, pull the reviewed version and reinstall. To uninstall, remove the installed folder and any instruction you added.

## Try it

From this repository run the following commands. The last suite creates eight isolated apps, configures real probes and checks that six defective variants fail and two controls pass.

```sh
python benchmark/regressions.py
python benchmark/adversary.py production-readiness/scripts/gate.py
python benchmark/holdout.py production-readiness/scripts/gate.py
```

Read the [acceptance criteria](benchmark/README.md) and [trial results](RESULTS.md).

## Apply it to your project

From the application root, use the installed gate path in each command.

1. Run `python /path/to/gate.py init` once. Map each product promise to [coverage areas](production-readiness/coverage.md). Fill in .readiness/plan.json and add checks as needed. Keep all six areas.
2. Give each check a unique ID using letters, digits, dots, underscores or hyphens. Use distinct commands with an existing project probe file as a separate argument. For example, one entry in the checks array might be

```json
{
  "id": "restart-read",
  "area": "data",
  "expect": "After restart the owner reads the entire saved value",
  "argv": ["python", "tests/release.py", "restart-read"]
}
```

3. Write the probes in your project. Require nonzero exit on failure, skipped tests and missing prerequisites. Confirm the tests fail on a broken copy. Keep generated files outside the source tree.
4. Review every command. Run `python /path/to/gate.py freeze`. Commit the probes, plan and lock. Use `.readiness/*.json text eol=lf` in .gitattributes. Ignore `.readiness/evidence.*` and `.readiness/running/` in .gitignore.
5. Run `python /path/to/gate.py run` and then `python /path/to/gate.py verify`. Both must exit zero. Each probe gets 300 seconds. Inspect exit codes and the last 2 KiB of output per check in .readiness/evidence.json. Keep secrets out of logs.
6. Require both commands in the same trusted CI checkout before release. Review coverage independently and test the exact target. Installation leaves application pipelines unchanged.

For scope changes preserve the previous contract in history, archive .readiness outside the app and repeat from init. Review removed checks. After an interruption confirm no invocation is active before clearing an abandoned .readiness/running directory and rerunning.

## Evidence limits

Verification checks the locked plan, project path, file contents and modes, gate code, results and 24-hour freshness. Rerun after dependency, environment or service changes. The snapshot skips the root .readiness folder and directories named .git, node_modules, .venv, __pycache__, .pytest_cache, .mypy_cache and .ruff_cache. Links in the scanned tree are unsupported.

Only run trusted plans. Commands execute with your permissions. Local checksums detect drift. Anyone with write access can replace both evidence and checksum. Protect the contract and CI configuration and regenerate evidence in a trusted job. A weak probe can still exit zero. A passing gate alone cannot establish product readiness.
