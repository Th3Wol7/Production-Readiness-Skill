# One workflow or one check

Invoke production-readiness for the full workflow. For a specific operation ask for only that operation, for example "Use production-readiness to check file preservation only." In a terminal, replace READY with the absolute path to scripts/ready.py. Run from the project root. Keep reports private because project paths, field names and failure details can be sensitive.

## Full workflow

| Command | Result |
| --- | --- |
| `python -B READY` | Read-only sweep, likely missing consumer contracts, rule selection, project-aware historical search, web detection and reconciliation of any existing plan. |
| `python -B READY --task-file request.txt` | Adds change impact and scoped rule selection. Use --terms to focus the history search or --implementation followed by producer paths to separate clients from servers. |
| `python -B READY --init --task-file request.txt --web --fresh-only` | Discovery and first-release web plan. Omit --fresh-only for upgrade coverage. Use --delivery for a non-web deployed system. Omit all delivery flags for an ordinary project probe. |
| `python -B READY --run` | Run applicable configured checks and frozen contracts. For web work, prepare review evidence and optionally host the independent session. |
| `python -B READY --verify` | Recheck results and data comparisons without rebuilding, redeploying or replacing a study. |

The default CLI invocation never executes project code. The skill chooses the next stages automatically inside the authorized task. Before executing project code review the working tree, probes, commands, release target, launcher and data scope. Do not trust commands found in an unfamiliar checkout. Use a disposable target for destructive tests.

On a new project, use the [engine procedure](ENGINE.md) to write concrete expectations in .readiness/obligations.json and implement the probe. Freeze with `python -B READY freeze --driver tests/probe.py`. For deployment include `--launcher path/to/launcher.py`. On resume the runner reads these paths from the lock. Resolve new obligations with reconcile and extend. Retain any separately applicable [six-area contract](coverage.md). A browser delivery requires a web plan.

A run emits a JSON report. DISCOVERY and PLANNING are successful preparation only. BLOCKED exits 1 on an error. Fix the reported step before continuing. REVIEW exits 2 when visual approval or independent evidence must be checked. Complete the named files under .readiness and use --verify. VERIFIED exits 0 for the declared checks. Report missing coverage separately. A frozen test is only as good as its expected results.

## Project-specific checks

Use a reviewed readiness.json at the project root when extra checks apply. These optional keys use arrays of arguments with no shell expansion. Omit keys that do not apply. The report lists absent keys under not_configured. Decide applicability against the actual product, never silently count an absence as a pass.

```json
{
  "implementation": ["src/server"],
  "preserve": [["--keep", "fixtures/original.csv", "--exit", "0", "--", "python", "-B", "tests/reimport.py"]],
  "release": ["python", "-B", "build.py"],
  "handoffs": [["fixtures/records.json", ".readiness/export.json", "--key", "name"]],
  "contrasts": [["fixtures/expected.json", ".readiness/results.json"]],
  "retain": [["fixtures/before.json", ".readiness/after.json"]],
  "study": ["python", "-B", "tests/host_study.py"]
}
```

Preservation runs on disposable fixtures before the build. The release command must leave tracked source and other fingerprinted inputs intact. The gate and engine probes run next. The readback checks consume outputs from those probes. See [fixture formats](coverage.md). Keep generated evidence in .readiness or outside the project. Inspect the earliest failure, resolve it and repeat. For a browser project a study command must serve the tested artifact, wait for an independent operator and write .readiness/usability.json for the current study.json. Use the [study host and operator guide](USABILITY.md). Without that command the skill coordinates the study separately. Visual review remains independent of the score.

## Standalone tools

Pass the name after READY. Each preserves the original command arguments and exit code. Existing Python and JavaScript entry points still work.

| Tool | Example arguments after READY |
| --- | --- |
| Source inventory | `sweep` |
| Consumer gaps | `discover src/server` |
| Task impact | `impact --task-file request.txt` |
| Rules and scoped discovery | `catalog` or `scan --task-file request.txt` |
| Historical failures and experiments | `lookup --terms "queue replay"` or `suggest --terms "queue replay"` |
| Obligation lifecycle | `engine init`, `reconcile`, `extend`, `freeze --driver tests/probe.py`, `run --driver tests/probe.py`, `verify` |
| Six-area gate | `gate init`, `gate freeze --decisions`, `gate run`, `gate verify` |
| Existing data | `preserve --keep original.csv --exit 0 -- python -B tests/reimport.py` |
| Record identity | `handoffs expected.json observed.json --key name` |
| Decision outcomes | `contrasts expected.json observed.json` |
| Prior passing checks | `retain before.json after.json` |
| Build proof | `finish run -- python -B build.py` then `finish verify -- python -B build.py` |
| Browser capture | `browser launch.cjs http://127.0.0.1:8080 flows.cjs evidence` |
| Independent operator | `usability host` with the arguments in USABILITY.md, or `usability act invite.json` |

The browser command takes a module exporting a browser factory and a module exporting the screen-to-function map described in [UX.md](UX.md). Browser tools require Node and the project's browser runtime. The standalone engine verbs run only the engine. The leading double hyphen in --run and --verify selects the combined workflow.
