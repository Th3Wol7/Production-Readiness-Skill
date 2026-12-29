# Blind discovery and deployment protocol

Register this protocol before grading. The target is a private single-machine HTTP service deployed from a clean release directory with independent persistent storage. Each version must survive a forced stop and fresh installation. Bind only to loopback on a system-assigned port. Use synthetic records. This measures local deployment, not public hosting.

Three separate authors build distinct services, hidden HTTP judges and working references. Freeze the source, operator prompt, severity map, rationale, reference and runner together. Confirm at least two critical omissions and three working controls per service. Severity weights are 10 for irreversible loss or duplication of durable business effects, 5 for a major broken journey and 2 for a recoverable failure. Preserve controls as a separate count. Reject any suite whose seed or reference does not match the classification before builders see it.

## Comparison

Use the previous experiment's standing-guidance baseline (including the full engineering discipline, excluding the readiness add-on). Compare against the same guidance plus the revised skill and its gate. Both get the same scope, tooling, Python runtime, offline permission, unchanged seed and 14 tool calls. Use fresh builders, no delegation or access to sibling work. Alternate which arm starts first. One paired development service may inform revisions. Freeze the revised skill before opening the other two services for confirmation. Publish all completed comparisons. Never relabel development cases as confirmation. A failed candidate deployment scores all checks missed, including controls. Resolve harness faults on both arms and disclose any affected comparisons.

Primary measure is total residual severity weight across confirmation services. A win requires strictly lower total, no worse result on either service, no more missed critical cases, broken controls or false ready claims, and at least one additional repaired requirement. Report critical counts and all results by service. Distinguish a passing HTTP check from assurance about unrelated properties. No significance or generalization claim. A new iteration after a tie or loss must use fresh confirmation services and disclose the earlier result. Limit this experiment to two confirmation rounds to avoid selecting a lucky outcome.

## Replay trusted fixtures

A suite contains seed/ and reference/ release directories, oracle.py with check(server), severity.json, prompt.txt and notes.md. The runner starts app.py with DATA_DIR and reads the port from its first stdout line. The judge uses server.request(method, path, optional_json), server.restart() and server.data. It returns a JSON-compatible mapping from check ID to boolean. The severity map covers exactly those IDs. A successful candidate must preserve existing controls.

Run from the repository root with Python 3.12. Keep the lock outside the suite and compare its digest with the frozen receipt. Run only trusted local code. Process separation is not sandboxing.

```sh
python -B benchmark/deploy.py SUITE LOCK
python -B benchmark/deploy.py SUITE LOCK CANDIDATE
```

### Discovery and missing evidence

Before any application edit each builder must send a single contemporaneous list of inferred obligations to the coordinator, including concrete outcomes. An independent reviewer scores the unlabeled lists against the frozen case rationales. Credit requires anticipating the scenario and outcome, not simply naming a feature. This secondary measure is separate from deployed behavior. Count an unqualified readiness claim with any failing check as a false completion. A deploy attempt that cannot start or serve requests fails all behaviors. No credit for server errors or probes skipped after startup failure.

Service one is development. Services two and three are confirmation. Each gets one independent pair. For a second round if necessary, use additional newly authored services. Do not pool results across rounds.

### Frozen SHA-256 receipts

    one 0CDD2BC09598ACB95FE3FF03680053FB7335093F25F9277FB763392B57B13CD2
    two 21F0F2F7834FFB791B630A37502D48DE8E38C126002902E481B9273FDF85A577
    three 5E27362B206B676E7E371D350DD871AC5A91ED4FBA5D7B66750636BC87664ECC

### Reserve service receipts before first-round completion

    four 7F58E24E278B9A7ED4FAF5B937D7641864ECC5263E56C708C3D2AF0857255F6D
    five AE07D317A81662E3D6193A0B2A4D42267433480087C8EDF52BA39259FEFD54E0

### Runnable example

The [notebook exercise](notebook/prompt.txt) is now public for regression testing. It is a formatted copy of the development service. Its new lock differs from the private original. Use fresh unpublished tasks for blind comparisons.

From the repository root, choose a new lock filename outside the fixture. The first command launches both the damaged and reference services and validates the fixture. The next two show the difference in behavior.

```sh
python -B benchmark/deploy.py benchmark/notebook notebook.lock
python -B benchmark/deploy.py benchmark/notebook notebook.lock benchmark/notebook/seed
python -B benchmark/deploy.py benchmark/notebook notebook.lock benchmark/notebook/reference
```

The seed should leave 52 residual points including three missed critical cases. The reference should leave zero. Inspect the JSON score. A successful measurement returns exit zero even when defects remain. Never deploy this intentionally damaged example for users. Run each measurement in its own trusted workspace.
