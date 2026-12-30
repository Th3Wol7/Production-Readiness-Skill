# Run the full workflow or one check

**Using an agent?** Ask it to use `production-readiness` for the change. It prepares the plan, writes the tests, and runs the applicable steps. To limit scope, ask for a specific tool, such as "Check file preservation only." See [automatic execution](HOOKS.md) for host configuration.

**Using a terminal?** Run commands from the application root with Python 3.10 or later. Replace `READY` in each command with the installed path to `production-readiness/scripts/ready.py`. Quote paths that contain spaces. On systems where Python 3 is named `python3`, use that command throughout.

## Try discovery first

```sh
python -B READY
```

Look for `"status": "DISCOVERY"`. The runner reads project files, compares producers with their consumers, and searches the bundled engineering records. It also checks existing plans for new or unresolved requirements. It does not execute project code. Treat matches as leads to investigate. Keep the report private because it can contain paths, field names, and failure details.

To focus the search, save the full request without secrets as UTF-8 text in `request.txt`. Keep it unchanged during verification.

```sh
python -B READY --task-file request.txt
python -B READY --task-file request.txt --implementation src/server --terms "retry timeout"
```

The first command adds an impact analysis. Inspect the affected files and the paths that connect them. The second narrows the search to a specific operation and identifies the server as the producer. Replace `src/server` with real implementation paths. Keep clients and tests outside those paths so the tool can find promises the server may have missed.

## Full workflow

A **plan** records what must happen. A **probe** is a test that calls the product and records what actually happened. **Freeze** locks the reviewed plan and probe before the repair. A **launcher** starts the packaged app in an isolated environment and runs the probe against it.

### 1. Choose one starting point

If `.readiness/obligations.json` already exists, reuse it. Run discovery to check the plan and [resolve new requirements](ENGINE.md#new-obligations-after-implementation) before continuing. For a new project, choose one command.

| What you are testing | Command |
| --- | --- |
| Local script or library | `python -B READY --init --task-file request.txt` |
| Packaged service with an existing release | `python -B READY --init --delivery --task-file request.txt` |
| Browser app with an existing release | `python -B READY --init --web --task-file request.txt` |
| First browser release | `python -B READY --init --web --fresh-only --task-file request.txt` |

The runner also enables web checks when it detects an interface. Use `--fresh-only` only when there is no previous version to upgrade. For a first service release combine it with `--delivery`.

### 2. Define the expected results

Open `.readiness/obligations.json`. For each proposed check, record an expected observation or explain why the check cannot apply. Add missing user promises under `local.*`. For example, after retrying a timed-out order, expect one persisted order and one charge. Test the next reader, such as the order history.

Write a probe in the application, such as `tests/probe.py`. Read the actual value from the product, independently of the plan. See the [ordinary probe example](ENGINE.md#ordinary-workflow-and-shared-decisions) or [deployment protocol](ENGINE.md#delivery-mode). For web releases also [prepare the operator goals](USABILITY.md#prepare-and-run) and [plan the browser checks](UX.md#run-browser-evidence).

Check `not_configured` in the report. Set up [project-specific checks](#project-specific-checks) that apply. If an existing project has a separate [six-area gate](coverage.md#six-area-gate), preserve it. You do not need two plans for the same checks.

### 3. Freeze and run

For a local probe, freeze once with the command below. For deployment, append `--launcher ../launch.py` using the actual launcher path. Skip the freeze step if the reviewed lock already exists.

```sh
python -B READY freeze --driver tests/probe.py
```

Review all commands, files, permissions, and target addresses before execution. The runner executes project commands with your permissions. Use a disposable target and synthetic data.

```sh
python -B READY --run
```

### 4. Read the result

The combined workflow prints JSON. Check the status even when the process exits successfully.

| Status | Exit | What to do next |
| --- | --- | --- |
| `DISCOVERY` | 0 | Review the proposed checks. Application behavior is still untested. |
| `PLANNING` | 0 | Complete the plan and freeze it before running tests. |
| `BLOCKED` | 1 | Read `reason` and the last entry in `steps` if present. Fix the problem and rerun. |
| `REVIEW` | 2 | Inspect the screenshots and complete the independent session on the same build. Check the files named in `review`, then use `--verify`. |
| `VERIFIED` | 0 | Report the exact checks, build, environment, and exclusions. Identify any untested paths separately. |

An invalid command can also exit 2. Look for the JSON status before treating that exit as a review request.

```sh
python -B READY --verify
```

Verification rechecks the evidence without rebuilding, redeploying, or replacing the study. Use it after a review or to confirm a previous result. Rerun `--run` after source changes or stale evidence. A new web run requires fresh review.

## Project-specific checks

Create `readiness.json` at the application root only when extra checks apply. Adapt this example to existing files and scripts. Omit unused keys. Pass each argument separately. The runner does not expand shell expressions.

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

| Key | What it controls |
| --- | --- |
| `implementation` | Producer paths for discovery. Use paths inside the project. |
| `model` | [Learn transitions from OpenAPI](MODEL.md) with a reviewed disposable service. |
| `operations` | [Discover operations and test interactions](OPERATIONS.md) with a reviewed adapter and seal. |
| `intent` | [Compare independent predictions](INTENT.md) with a reviewed adapter and --seal file. |
| `behavior` | One [reviewed action adapter](BEHAVIOR.md) for isolated stateful exploration. |
| `preserve` | Commands to run on disposable fixtures before the build. Check that protected files survive. |
| `release` | The build command. Keep generated files outside the source snapshot. |
| `contrasts` | Compare each planned input variant with observed results. |
| `handoffs` | Check that records survive a transfer, including duplicates. |
| `retain` | Compare the current results with previously passing cases. |
| `study` | Launch the independent session for a web plan and wait for completion. |

The gate and engine run after the build. Their probes must produce the files used by the comparison tools. See [fixture formats](coverage.md). Keep generated evidence under `.readiness` or outside the project.

A study command must serve the exact tested artifact and write `.readiness/usability.json` for the current `.readiness/study.json`. Without that command, [run the study separately](USABILITY.md#prepare-and-run). Either way, inspect the captures and complete the visual review.

## Standalone tools

Append one row's arguments to `python -B READY`. Each tool keeps its own arguments and exit code. For example, compare a general search with one informed by the local source.

```sh
python -B READY lookup --terms "pagination"
python -B READY suggest --terms "pagination"
python -B READY lookup --terms "pagination" --offset 5
```

Use `lookup` for features you have yet to implement or for a named dependency such as `Spring Boot`. Use `suggest` to look for matches in the current project. Review the source, version, and trigger conditions. Test a suspected failure and a nearby valid case before drawing conclusions.

| Search result | How to use it |
| --- | --- |
| `experiments` | Read the proposed test. Adapt it to your product and include a working control. |
| `release_leads` | Open the linked release notes. Confirm what changed and whether your version is affected. |
| `fix_leads` | Read the upstream commit. A title match can be unrelated to your problem. |

Read `next_offsets` for the list you want to continue. If it shows `"fix_leads": 5`, repeat the same query with `--offset 5`. This skips the first five matches in **each** list. Use the offset for the list you are reading because page sizes can differ. If one list is empty, the other lists can still contain results. Try a specific project name or a shorter symptom when a query misses a likely match.

| Tool | Example arguments after READY |
| --- | --- |
| Source inventory | `sweep` |
| Consumer gaps | `discover src/server` |
| Task impact | `impact --task-file request.txt` |
| Rules and scoped discovery | `catalog` or `scan --task-file request.txt` |
| Historical failures and experiments | `lookup --terms "queue replay"` or `suggest --terms "queue replay"` |
| Obligation lifecycle | `engine init`, `reconcile`, `extend`, `freeze --driver tests/probe.py`, `run --driver tests/probe.py`, `verify` |
| Six-area gate | `gate init`, `gate freeze --decisions`, `gate run`, `gate verify` |
| Operation selection | [`operations brief.md help.txt`](OPERATIONS.md) |
| Incomplete requirements | [`intent decision.py --freeze decisions.lock.json`](INTENT.md) |
| Business rules | [`model openapi.json --brief brief.md`](SEMANTICS.md) |
| API model discovery | [`model openapi.json`](MODEL.md) |
| Stateful operations | [`behavior tests/behavior.py`](BEHAVIOR.md) |
| Existing data | `preserve --keep original.csv --exit 0 -- python -B tests/reimport.py` |
| Record identity | `handoffs expected.json observed.json --key name` |
| Decision outcomes | `contrasts expected.json observed.json` |
| Prior passing checks | `retain before.json after.json` |
| Build proof | `finish run -- python -B build.py` then `finish verify -- python -B build.py` |
| Browser capture | `browser launch.cjs http://127.0.0.1:8080 flows.cjs evidence` |
| Independent operator | `usability host` with the arguments in USABILITY.md, or `usability act invite.json` |

The browser command takes a module exporting a browser factory and a module exporting the screen-to-function map described in [UX.md](UX.md). Browser tools require Node and the project's browser runtime. Use `run` and `verify` for the engine alone. Use `--run` and `--verify` for the combined workflow.
