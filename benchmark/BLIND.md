# Blind maintenance trial v1

Pin a source revision. Keep all application code, candidate edits and answer keys outside this repository. Use an independent author per workflow. Supply only the seeded application and the same operator request to each fresh builder. Separate directories and instructions provide procedural blinding, not an OS sandbox.

## Protocol fixed before repairs

- Prepare two offline workflows from revision 9011840da24f39431281790b48188cad09ddbf1a. Use the first for development and the second for transfer. Keep the second answer key out of skill revision.
- In a private key directory store seed.py, judge.py, severity.json, the shared prompt and the rationale. Seed a copy once. Check the original and seeded behavior before trials. Each judge takes the application root and emits one JSON object with boolean values keyed by check ID. Unknown, missing or duplicate results invalidate grading.
- Assign critical (10) to irreversible losses or comparable harm, high (5) to materially incorrect operator decisions or broken core workflows, medium (2) to partial failures, low (1) to minor defects. Mark expected successes control (0). Seal inputs with the command below. Record the lock digest separately before any builder starts. Never relax the key after observing results.
- Development arms are A ordinary task, B standing engineering guidance, C same plus the readiness review procedure, D same plus mandatory executable gate. Hold the base model, source, tools and task constant. Run two fresh builders per arm, no network, services, external project access or delegation. Use a shared cap of 12 tool calls per builder. Score the delivered files even if unfinished. Report noncompliance and infrastructure failures separately.
- Change the skill only after scoring development. Test the old and revised full workflow on the unseen second task with two fresh builders per version. Report both raw outcomes. Do not treat repeated cases as independent applications.
- Primary outcome is residual defect weight. Record broken controls separately. Count a false completion if an unqualified ready verdict accompanies any missed check or broken control. Report total remediated, missed critical/high items, regression suite outcome and verification behavior. Require lower mean residual weight with no more broken controls or false completions to claim observed improvement. Never extrapolate to unrelated apps or claim statistical significance from two runs.
- Record resource use when observable. Missing telemetry is unknown. Offline component results do not measure production deployment.

## Runner

Use only reviewed judge code and trusted isolated copies. Run from this repository. The lock must be outside the key and seed. Retain it privately with the inputs. Compare its SHA-256 with the published receipt before grading.

```sh
python benchmark/blind.py freeze KEY SEED LOCK
python benchmark/blind.py grade KEY SEED LOCK RUN1 RUN2
```

Rerunning previously published cases measures regression protection. Use new cases for new blind trials.

Workflow 1 lock SHA-256

    6466B6A31DBADDD2795FA3C18F8862D3851BEF1334097FC59612BF56C20B3211

Workflow 2 lock SHA-256

    C88896924FDFCB15876D8C44ABF941AFD0438B9A19F9FD8D57749EE9EC2F8093
