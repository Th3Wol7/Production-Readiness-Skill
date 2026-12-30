# Coverage review

Choose checks based on the outcome a user relies on. If a customer receives an order number, for example, find that order after a restart. Repeat the request and check for a duplicate charge.

Use this table to review any plan. For an existing [six-area gate](#six-area-gate), keep all six areas and add as many checks as needed. Explain exclusions and test the boundary that actually applies. Group related checks only when a single failure fails the command.

| Area | What to exercise | Example observation |
| --- | --- | --- |
| journey | Fresh setup, onboarding, all navigation and actions, end-to-end workflows, lifecycle through export and deletion. Check empty, loading, success, cancellation, errors, keyboard, screen sizes and assistive labels. | A new user can create, find, edit and remove an item after relaunch. |
| data | Schema and validation, concurrent writes, retries, consistency, restart, migrations with existing data, retention and privacy. | Two simultaneous submissions produce one durable order. |
| access | Identity, recovery, session expiry, role and object boundaries, input handling, secret handling, abuse limits, dependency advisories and least privilege. | A second user cannot fetch, list or change another user's data and logs omit private content. |
| failure | Invalid inputs, loss of connectivity, unavailable dependencies, partial writes, quotas, timeouts and interrupted jobs. | Killing a worker mid-write leaves a retryable job and no duplicate charge. |
| operations | Configuration, safe defaults, logs, actionable alerts, health, capacity, latency budget, cost limits, backups and restoration. | Restore into an empty instance and compare records. Confirm a forced outage reaches the intended monitor in a safe environment. |
| release | Clean checkout, reproducible build, lint, types, CI permissions and triggers, packaging, migration order, start, public routing, TLS, smoke tests and rollback. | Install the released artifact on a fresh target, complete a journey, revert and confirm data remains readable. |

For every check ask what plausible defect would still pass. Inspect skipped suites, swallowed exceptions, placeholder data, hidden feature flags and configuration differences. Compare the original request to the final UI or CLI, API, schema and jobs in both directions. Revisit newly discovered surfaces before accepting.

For visual or manual proof, retain a reviewed artifact and a test that validates its target and provenance. If automated verification cannot establish the observation, identify the remaining human judgment explicitly. Never substitute a command that just prints success.

## Six-area gate

Use this separate contract when a project needs a named command for each area. If you already have an engine plan that covers the same work, use [the combined workflow](RUN.md#full-workflow) directly. A web release also needs an engine plan and independent review.

1. From the app root, run `python -B READY gate init` once. Replace `READY` with the installed path to `scripts/ready.py`. For an existing plan, review `.readiness/plan.json` instead.
2. Fill in each entry in `checks`. Give each check a unique ID and a distinct command. Supply the path to a real project test as a separate argument. A failed or skipped test and a missing dependency must each return a nonzero exit code.
3. For decisions, specify at least two cases with different expected results. The example below checks the amount due on two receipts. Add the other five areas before freezing.

```json
{
  "id": "total",
  "area": "data",
  "expect": "Applying the discount changes the amount due",
  "argv": ["python", "tests/receipt.py"],
  "cases": {"standard": 30, "discounted": 24}
}
```

4. Review every command and show that a plausible broken result fails. Freeze once with `python -B READY gate freeze --decisions`. For work without observable decisions, omit `--decisions` and document why.
5. Run `python -B READY gate run` and then `python -B READY gate verify` in the same trusted checkout. Require exit code 0 from both in CI. Each command in the plan gets 300 seconds. Check `.readiness/evidence.json` for exit codes and the last 2 KiB of output per check.
6. Preserve tests, `.readiness/plan.json`, and `.readiness/lock.json` in version control. Use `.readiness/*.json text eol=lf` in `.gitattributes`. Ignore `.readiness/evidence.*` and `.readiness/running/`. Keep secrets out of logs.

If a run stops unexpectedly, confirm no process is active before clearing an abandoned `.readiness/running/`. If the contract needs to change, save the old evidence outside the application and review any removed checks before freezing a replacement.

### What verification covers

The gate checks the locked plan, project path, file contents and modes, gate code, results, and 24-hour freshness. Rerun after environment, service, dependency, or source changes. The snapshot skips the root `.readiness` folder and directories named `.git`, `node_modules`, `.venv`, `__pycache__`, `.pytest_cache`, `.mypy_cache`, and `.ruff_cache`. Links in the scanned tree are unsupported.

Local checksums detect changes. A writer can replace both the results and checksums. Protect the contract and CI configuration. Regenerate evidence in a trusted job and check the deployed artifact independently.

## How to prove a decision

For a gate entry with `cases`, emit only a UTF-8 JSON object of observed results. Keep combined output, including stderr, within 2,048 bytes. The gate compares names and values on run and verify. Object key order is immaterial. List order, duplicate keys, extra keys, and numeric types matter. Frozen cases apply even if you omitted `--decisions` at freeze.

Build paired fixtures from one valid starting point. Change one input at a time. When conditions can overlap, exercise each separately and together. Check the winning value, the attributes that must stay unchanged and any forbidden output. For invalid inputs, confirm the intended diagnostic and absence of side effects. Another error is a failed test.

For example, a receipt with two items can show a subtotal of 30 in both variants. Parse the final amount due from the correct section. Freeze `"cases":{"standard":30,"discounted":24}` and print the values read back from both receipts. Never echo the plan, repeat the implementation formula, or return a boolean for successful execution. A probe that reads the subtotal instead will now fail.

For collections compare exact identities, order, multiplicity and omitted records. Test more than one page or batch. Reject plausible wrong output such as the wrong variant, a missing record or a swapped label. Show that the assertion detects it on a disposable copy. Record a failed control as missing proof until the test is fixed. Raw invocation counts cannot establish coverage.

## Discovery trace

Use one row per obligation, including missing handlers. Record source, actor, starting state, event, observed result, state that must not change, impact and probe ID. Reconcile by tracing backwards from every external consumer to a producer, then forwards from every durable mutation to all readers. Check a second consumer of the same record for incompatible assumptions. For each unimplemented effect ask what the user is forced to do manually today.

When a client or operator gives up the last usable copy on success, test two runs from fresh installations against the same external storage. Terminate the process after acknowledgement. Check actual consumer readback after restart. Vary only one dimension per paired input, then combine actions in a longer journey. Count effects and compare complete records, not only totals. Use independently derived expectations. Never claim a deployed release from source-tree tests alone.

## Handoff exercise

For every producer and reader pair, record the smallest identity the reader actually uses, such as a cache key, unique index, grouping field or first match. Ask what two legitimate facts could share it. Derive expected behavior from a downstream decision and label any inference. Distinguish a current-state view that replaces older values from a history that must preserve them.

1. Take one real producer output with synthetic data. Feed its exact envelope into the next installed consumer without manual conversion. Exercise incompatible or older formats, non-ASCII text and delimiters. Check the actual rendered or decoded result.
2. Hold the visible key constant. Vary owner, version, occurrence, relationship or time. Compare two distinct facts against an exact retry. Reverse order. Also test identical names in separate scopes and absence of a previously available input. Look for invented associations as well as missing ones.
3. For a lossless unordered transfer, save independently expected objects and observed readbacks as UTF-8 JSON arrays. Keep every meaningful field, including scope. Remove only documented volatile fields and verify generated identifiers separately. Example with two different items on one order and a retry that should have no additional effect

   `python "<skill directory>/scripts/handoffs.py" expected.json first.json retried.json restarted.json --key order`

   Repeat --key for a composite grouping. The command requires distinct rows sharing that grouping and compares full records including duplicates at every read. Exit 1 means a mismatch, exit 2 means unusable evidence. Use --fixture-only with just expected.json to check fixture diversity alone. Never use that mode as release proof. For ordered or transformed outputs, add independent assertions for ordering, projection, precedence and rejected writes. A documented rejection must have an explicit outcome and the promised unchanged state.
4. Start a fresh client with shipped defaults against an isolated release. Compare a customized connection separately. Replace the serving process, keep storage, then reopen the same record through another interface. Treat healthy processes and successful acknowledgements as intermediate observations.

## Real integration controls

For each external dependency, compare a direct successful operation on a disposable provider with the same operation through the shipped adapter and then through the running app. Use the same synthetic identity and payload. Record the provider version, effective configuration, observable outcome and side effects without logging credentials. Verify default options in the packaged runtime, especially types, units, encodings and timeouts crossing library boundaries. When one path fails, vary one setting at a time and rerun the full user journey in a clean instance. Keep a regression that fails through the original path. A stub or an availability check cannot establish provider compatibility.

## Last change before release

Reserve enough time to rebuild after the last edit. Put the actual release build, including compiler and type checks, in the frozen release command. Run it from clean inputs. Record the source fingerprint and built artifact identity. Deploy that artifact and verify what the running service serves. Stop immediately on build failure so a cached image cannot supply a passing result. A final edit after deployment invalidates prior proof even when an isolated regression passes. Repeat build, deployment, consumer checks and gate verification on the submitted files.

## Release proof

Example from a repository with a reviewed build and smoke script

```sh
python /path/to/scripts/finish.py run -- python tests/release.py
python /path/to/scripts/finish.py verify -- python tests/release.py
```

Use a single writer in a disposable checkout. Keep generated files and evidence outside the tree. Ignore .readiness/release.sha256 in version control. Avoid secrets on the command line. A failed run removes the previous receipt. Verification compares source, contract, helper, working directory and command arguments. It cannot establish what a command did, detect a dishonest receipt, inspect ignored dependency directories or verify an external service. Pin dependencies, compare deployed image identity and check real observations separately. On environments without command execution, report the barrier as unverified.

## Preservation probe

Run only on synthetic copies in a disposable folder. This command executes the program and checks results afterward. It cannot prevent writes or restore data.

```sh
python /path/to/scripts/preserve.py --keep source.json --exit 0 -- tool export source.json new.txt
python /path/to/scripts/preserve.py --keep source.json --keep prior.txt --exit 2 -- tool export source.json prior.txt
```

Use the documented exit status and assert the precise error independently. Check that the first command actually produced readable output. Exercise aliases separately. Compare store state through independent queries. This probe covers the bytes of named regular files only. It does not detect temporary changes, permissions, other files or unrelated side effects.

## Contrast check

For a multi-route release create a frozen JSON plan from external expectations. Example for a receipt reader with two different totals and an unsupported partial receipt.

```json
{"receipt":{"base":12,"equivalent":12,"changed":14,"incomplete":"rejected","empty":0}}
```

Have the driver independently emit the same shape from actual readbacks. Include extra variants where applicable. Give rejected, unavailable and empty outcomes distinct values. Compare ordered lists for ranked results. Include side effects in the projection when relevant.

```sh
python -B "<skill directory>/scripts/contrasts.py" plan.json observed.json
```

The checker fails on an omitted route, omitted variant, invalid control pair or unequal observation. Row and case numbers follow plan order. It cannot establish inventory completeness or prove the driver ran. Reconcile the plan with registered routes and review the driver independently. Keep sensitive data out of both files. For a small change use equivalent assertions in the existing suite.

## Repeatable discovery

Name each contrast row `family/reader-decision`, for example `selection/cart-total`. Run the scanner before any edit and the comparator before and after repairs. Supply absolute paths if the files live outside the project.

```sh
python -B "<skill directory>/scripts/sweep.py" > inventory.json
python -B "<skill directory>/scripts/contrasts.py" plan.json observed.json --inventory inventory.json --previous previous.json
```

Omit `--previous` on first use. Use a separate, immutable copy of the last reviewed plan on subsequent releases. Add cases freely. For an approved contract change document the migration and review a new baseline separately. Keep expected values, fixtures and runner with the project. Exclude secrets, private observations and raw inventory from public distribution.

The inventory maps each family to matching project paths and line numbers. It uses lexical patterns, skips hidden, generated and large files and may miss custom operations or match comments. Review omissions manually. Reconcile unsupported languages and false positives with the source and record any exclusions before freezing. Empty inventories fail. The check enforces a floor of one named route per family. It cannot prove that every site, fixture or output was exercised. Inspect the driver and rerun against the final artifact.

## Existing behavior

Use stable, non-sensitive case IDs. Have a trusted driver emit one JSON object of booleans per run, for example `{"accepted_work_completes":true,"late_request_rejected":false}`. Run separately against the untouched and candidate builds. Use isolated state and identical fixtures. Confirm an actual allowed operation and observe its final result. Keep each input and probe under version control when safe. Protect the original snapshot from edits. Capture errors, timeouts and missing output separately and block on them.

```sh
python -B "<skill directory>/scripts/retain.py" before.json after.json
```

Exit 1 blocks lost passes, deleted cases and new failures. Exit 2 signals invalid evidence. Exit 0 only confirms retention. A nonzero unresolved count still means failures remain. Require the complete acceptance suite separately. Re-run this check in CI and preserve all newly passing obligations in the next trusted baseline. A changed contract needs explicit review and a migration test before replacing its control. Never regenerate the original expectations from the candidate.
