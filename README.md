<img src="assets/mark.svg" width="72" alt="">

# Production Readiness Skill

[Version 15 decision and focus checks](skills/production-readiness/UX.md#rehearse-a-constrained-choice) · [Keyboard evidence](skills/production-readiness/USABILITY.md#visible-keyboard-navigation)

[Version 14 follow-up checks](skills/production-readiness/USABILITY.md#continue-after-saving) · [Review newly discovered obligations](skills/production-readiness/ENGINE.md#new-obligations-after-implementation)

[Version 13 changes and replay results](benchmark/CLARITY.md)

[![Acceptance](https://github.com/Th3Wol7/Production-Readiness-Skill/actions/workflows/acceptance.yml/badge.svg)](https://github.com/Th3Wol7/Production-Readiness-Skill/actions/workflows/acceptance.yml)

Version 13 requires [display evidence for numeric comparisons](skills/production-readiness/USABILITY.md#verify-what-the-screen-says), checks consecutive keyboard navigation and adds a [rendered wording review](skills/production-readiness/UX.md#write-for-the-person-making-the-decision). Update your oracle and regenerate web evidence before verification.

Web studies require a [business state observer](skills/production-readiness/USABILITY.md#observe-intended-effects) per goal and explicit intended saves. Quantitative comparisons can check the runner-up margin before committing. Update older plans and repeat the study. See the [deployed comparison and unintended change study](benchmark/EFFECTS.md).

Web studies now [measure keyboard work and comparison](skills/production-readiness/USABILITY.md#freeze-effort-and-comparison-requirements). Re-run old studies to collect Tab positions. Mark applicable tasks with `"compare": true` before freezing. Check that navigation leaves business records unchanged. See the [keyboard and comparison trial](benchmark/CHOICES.md).

Before building a user interface, [compare two paths](skills/production-readiness/UX.md#choose-between-real-alternatives-before-building) using difficult real-world choices. Record the costs, the independent reviewer’s detours and the final decision. Web verification now requires zero failed interactions, ease of at least 5/7 on every goal and three accessibility samples per task. Re-run older web studies and complete the two new review fields. See the [paired design study](benchmark/JUDGMENT.md) for results and limitations.

Define release requirements before building. Keep them across sessions and reject failed, incomplete or stale test evidence. The [skill](skills/production-readiness/SKILL.md) guides product review. The [gate](skills/production-readiness/scripts/gate.py) runs the checks you define.

## Independent first-use evaluation

A builder can remember the correct path even when it is hard to find. For browser releases, [arrange an independent evaluation](skills/production-readiness/USABILITY.md) with a fresh operator who sees only a neutral goal and the running application. Test pointer, keyboard and touch tasks. Record the first choice, interaction errors, accessibility findings, difficulty and persisted result. Compare a completion claim with an independent outcome check whenever possible.

A web plan needs a study before freeze. A passing builder probe alone leaves the release unverified. The operator host needs Node, a Playwright browser launcher and a trusted local axe-core bundle. Installation of the skill does not install these dependencies. Test only authorized disposable environments with synthetic data. Read the [blind trial results and limits](benchmark/USABILITY.md).

## Exercise the interface before handover

For browser apps use [the UX workflow](skills/production-readiness/UX.md). Start with the actual entry page, map each role to visible actions, drive the deployed app with keyboard and touch, and review the desktop and mobile captures. Include failure recovery and the user's next step. The workflow distinguishes a page, an inspector, a dialog and inline feedback. It requires an explicit visual review before verification.

Use `init --delivery --web --task-file request.txt` with the engine below. Add `--fresh-only` for a first release without an older build. The browser helper uses a Playwright browser supplied by your probe. Ordinary engine checks need only Python. Keep the evidence directory private. Captures may contain application data.

The [browser and deployment trials](benchmark/EXPERIENCE.md) separate what builders predicted, what worked through the interface and what reviewers saw.

## Verify a deployment

Run `python -B /path/to/production-readiness/scripts/engine.py init --delivery --task-file request.txt` before repairs. Map user promises to observations of success, rejection, downstream effects, recovery and existing behavior. Review the inferred paths and [historical vocabulary](skills/production-readiness/knowledge/vocabulary.json). Supply a trusted launcher and a probe for the target environment. [Delivery mode](skills/production-readiness/ENGINE.md#delivery-mode) checks the same candidate on a clean start and over populated older state. It reports incomplete journeys and mismatches by phase. A passing result covers the mapped observations only.

Run `python -B benchmark/test_live_delivery.py` from this checkout for a self-contained [working example](benchmark/test_live_delivery.py) with a real HTTP server, a database upgrade, a stale edit, process replacement and a follow-up read. See [the paired deployment results](benchmark/COMPLETION.md).

## Independent verification

The [engine](skills/production-readiness/ENGINE.md) checks selected obligations against observed results. Its offline knowledge base has four layers.

* [38 review rules](skills/production-readiness/knowledge/rules.json) across 17 topics. The selector checks local implementation signals and, where needed, evidence of the specific operation. An explicit topic includes every rule for it.
* [102 commit-backed experiments](skills/production-readiness/knowledge/failures.json) from [34 projects](COVERAGE.md) across eleven engineering domains. Each includes the actual failure, changed file and a regression test idea.
* [105 experiments](skills/production-readiness/knowledge/experiments.json) derived from historical engineering fixes. Each has a specific probe and a line reference into an upstream release document.
* [5,549 indexed leads](skills/production-readiness/knowledge/history.json) from 20 upstream projects. These are searchable terms and references, with no guarantee of relevance or unique underlying incidents. The experiments reference a subset of these leads.

See [reference project coverage](COVERAGE.md) for the sources in each engineering domain.

Use the installed path in place of the example. Search with a few concrete terms from the change. Check competing explanations and nearby working examples before asserting a missing requirement.

```sh
python -B /path/to/production-readiness/scripts/engine.py lookup --terms "Spring Boot"
python -B /path/to/production-readiness/scripts/engine.py lookup --terms "broker restart"
python -B /path/to/production-readiness/scripts/engine.py suggest --terms "csv integer"
python -B /path/to/production-readiness/scripts/engine.py impact --task-file request.txt
python -B /path/to/production-readiness/scripts/engine.py scan --task-file request.txt
```

For a focused change supply the full nonsecret request as UTF-8 text. Use the same `--task-file` on `init`. Inspect the inferred dependency paths with `impact`. The scoped scan combines requested operations with reachable implementation clues. It can miss dynamic wiring or an undocumented consumer. Compare the broad inventory when the boundary is uncertain. Omit the option for the source inventory alone. Use `--add` when a contract is hidden from both. Editing the request after planning invalidates verification.

A scan reads local implementation signals and returns suggested checks. It does not run the app or declare defects. Freeze the applicable expectations and a reviewed adapter, run against the actual app, and verify the result. The engine independently reads emitted CSV, JSON, text and SQLite fixtures. For other observations it depends on the adapter. See the [curation workflow](CURATION.md) and [acceptance record](benchmark/ENGINE.md).

See the [version 6 coverage and blind benchmarks](benchmark/MATRIX.md), [dependency and impact trials](benchmark/IMPACT.md), [deployment and selection trials](benchmark/DELIVERY.md), [three-application comparison](benchmark/DEPTH.md) and [historical replay](benchmark/HISTORY.md) for results and limitations.

## Install

### One command

With Node 22.20+ and Git, run

```sh
npx skills add Th3Wol7/Production-Readiness-Skill
```

Choose your target and scope if prompted. Defaults depend on your environment. For a specific user-wide install, replace AGENT_ID with your tool’s identifier. The following form accepts the installer prompts, so back up local edits first.

```sh
npx skills add Th3Wol7/Production-Readiness-Skill -g -a AGENT_ID -y
```

### Upload or native installer

[Download a release](https://github.com/Th3Wol7/Production-Readiness-Skill/releases/latest). Choose production-readiness.zip for a skill importer or production-readiness-plugin.zip for a plugin importer. For a repository installer select `skills/production-readiness`. Restart the session and ask for a release review on a disposable application. The evidence helpers require a Python 3.10+ execution environment and access to the project.

### Manual installation

Use Python 3.10+ with no third-party packages. Replace the example path with your development tool's user skills directory. Pass multiple directories to install for multiple tools.

```sh
git clone https://github.com/Th3Wol7/Production-Readiness-Skill.git
cd Production-Readiness-Skill
python install.py /path/to/user/skills
```

Alternatively copy the entire `skills/production-readiness` folder into a skill search path. Start a fresh session and ask it to load production-readiness and locate scripts/gate.py. For automatic use add this to your user instructions.

> For application development, fixes, deployment and release reviews, load production-readiness before making changes and follow its evidence requirements before declaring readiness.

Reinstalling identical files is safe. To upgrade, move the old installation outside the search path, pull the reviewed version and reinstall. To uninstall, remove the installed folder and any instruction you added.

## Check for destructive writes

Use the [preservation probe](skills/production-readiness/coverage.md#preservation-probe) on disposable fixtures to verify existing files after success and rejection. It detects changes after execution and cannot prevent or reverse them.

## Verify the final build

Run the [final build check](skills/production-readiness/coverage.md#release-proof) with the exact release command. It rejects a failed build and invalidates a successful result after a source change. A successful command still needs evidence from the deployed artifact.

## Try it

From this repository run the following commands. The last suite creates eight isolated apps, configures real probes and checks that six defective variants fail and two controls pass.

```sh
python benchmark/regressions.py
python benchmark/adversary.py skills/production-readiness/scripts/gate.py
python benchmark/holdout.py skills/production-readiness/scripts/gate.py
```

Read the [acceptance criteria](benchmark/README.md), [trial results](RESULTS.md) and [blind maintenance results](benchmark/TRIAL.md).

## Apply it to your project

From the application root, use the installed gate path in each command.

1. Run `python /path/to/gate.py init` once. Map each product promise to [coverage areas](skills/production-readiness/coverage.md). Fill in .readiness/plan.json and add checks as needed. Keep all six areas.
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
4. Review every command. For application decisions add paired observations as described below and run `python /path/to/gate.py freeze --decisions`. Plain `freeze` supports existing contracts and tasks without observable decisions. Commit the probes, plan and lock. Use `.readiness/*.json text eol=lf` in .gitattributes. Ignore `.readiness/evidence.*` and `.readiness/running/` in .gitignore.
5. Run `python /path/to/gate.py run` and then `python /path/to/gate.py verify`. Both must exit zero. Each probe gets 300 seconds. Inspect exit codes and the last 2 KiB of output per check in .readiness/evidence.json. Keep secrets out of logs.
6. Require both commands in the same trusted CI checkout before release. Review coverage independently and test the exact target. Installation leaves application pipelines unchanged.

For scope changes preserve the previous contract in history, archive .readiness outside the app and repeat from init. Review removed checks. After an interruption confirm no invocation is active before clearing an abandoned .readiness/running directory and rerunning.

## Discover missing behavior

From the application root, run the installed discovery helper before editing. Give it only the producer paths. Leave clients, operator documentation, old payloads and tests outside those paths.

```sh
python /path/to/scripts/discover.py app.py handlers
```

For instance, a retired client might still call a history endpoint that the replacement service never implemented. The helper lists route and field names it can find outside the producer but cannot find inside it, with source locations. Review each lead against the consumer's current contract. Run the helper again after repairs.

This is a text comparison. It cannot establish reachability or meaning. Dynamic names, aliases, comments and copied schemas can hide omissions. It ignores hidden directories, common dependency and build trees, symlinks, unsupported file types and files over 1 MB. Keep output private. A clean list is not a pass.

Use the [discovery procedure](skills/production-readiness/SKILL.md) to trace a complete user journey. For example, after a successful upload the client may erase its only copy. Verify that an immediate restart can recover every field before treating that acknowledgment as safe. Include stale retries and a failed bulk action. Record exact outcomes in the contract and check all affected views.

For records that must survive a handoff, start with distinct facts that share a grouping key. Export the first result, a retry and a read after restart. Compare complete JSON records including duplicates. The [handoff exercise](skills/production-readiness/coverage.md#handoff-exercise) explains how to choose fields and when a different assertion is needed.

```sh
python /path/to/scripts/handoffs.py expected.json first.json retry.json reopened.json --key order
```

The [blind release comparisons](benchmark/BLIND-RELEASE.md) record wins and losses against the same engineering instructions.

See the [whole-application trial](benchmark/WHOLE-APPLICATION.md) for the comparison against standing engineering instructions and the limits of that evidence.

See the [version 6 coverage and blind benchmarks](benchmark/MATRIX.md), [dependency and impact trials](benchmark/IMPACT.md), [deployment trial protocol](benchmark/DISCOVERY.md) and [measured results](benchmark/DEPLOYMENT-RESULTS.md) for clean releases, concealed operator requirements and restart testing.

## Testing a decision

A command can exit zero while returning the wrong result. For a consequential choice, vary one input and freeze the exact expected outputs. For example, a checkout probe could run two purchases and extract the final amount due from each saved receipt.

```json
{
  "id": "total",
  "area": "data",
  "expect": "Applying the discount changes the amount due",
  "argv": ["python", "tests/receipt.py"],
  "cases": {"standard": 30, "discounted": 24}
}
```

The probe must emit only a UTF-8 JSON object of observations, at most 2048 bytes including stderr. Parse the application result independently of the plan. The gate compares all names and values on run and verify. Object key order is ignored. List order, extra keys, duplicate keys and numeric types matter. A probe returning 30 for both totals fails even if its exit status is zero.

The flag requires at least one cases check with two distinct outcomes at freeze. Any cases already in a frozen plan are always enforced. A frozen expectation can itself be wrong. Review it against the consumer contract and prove the probe rejects plausible incorrect output. Re-run after upgrading the gate because the script fingerprint changes.

## Evidence limits

Verification checks the locked plan, project path, file contents and modes, gate code, results and 24-hour freshness. Rerun after dependency, environment or service changes. The snapshot skips the root .readiness folder and directories named .git, node_modules, .venv, __pycache__, .pytest_cache, .mypy_cache and .ruff_cache. Links in the scanned tree are unsupported.

Only run trusted plans. Commands execute with your permissions. Local checksums detect drift. Anyone with write access can replace both evidence and checksum. Protect the contract and CI configuration and regenerate evidence in a trusted job. A weak probe can still exit zero. A passing gate alone cannot establish product readiness.

## Check for missed requirements

Start with the [source scan and retention check](skills/production-readiness/coverage.md#repeatable-discovery). The scanner finds likely decisions about identity, joins, parsing, selection, writes, history and output. Review these locations alongside the product's actual readers and output formats. For each, compare a normal input, a different representation with the same meaning, a meaningful change and incomplete evidence. The [contrast check](skills/production-readiness/coverage.md#contrast-check) rejects missing rows and mismatched results. Supply the inventory to require coverage of detected decision families. Supply a previous plan to reject dropped routes or changed expectations. This still depends on the quality of your fixtures and observations. Run it against the final package as well as the development version.

## Guard existing behavior

Keep a trusted set of successful cases from the previous release. Include work that was already accepted before a status change. Run the same probes on the new candidate and compare the outcomes with [the retention check](skills/production-readiness/coverage.md#existing-behavior). It rejects a lost pass even when a new test approves the changed behavior. It only protects cases you actually recorded.
