# Acceptance record

For the latest historical search comparison see [retrieval results and limitations](benchmark/RETRIEVAL.md). The original contract checks below cover earlier builds.

**Mechanical checks passed. Full host acceptance remains unverified.**

The [v1 contract](benchmark/README.md), public tests and [independent fingerprints](benchmark/seals.txt) were frozen at 00417e6 before implementation. Both additional suites matched their recorded SHA-256 values. [Windows and Linux CI](https://github.com/Th3Wol7/Production-Readiness-Skill/actions/runs/52554073072) tested 24dc10a.

| Check | Observed |
| --- | --- |
| Original black-box suite | 6/6 passed, including process restart, failure in every area and source drift |
| Additional regressions | 4/4 passed, including installer preservation, excluded probes, duplicate commands, edited evidence and overlapping operation marker |
| Adversarial suite | 10/10 passed |
| Installed gate, each of two user directories | 6/6 defective apps rejected and 2/2 clean controls accepted per directory |
| Host A, CLI 0.180.0 | Fresh session loaded the skill and ran verify against failed evidence. Exit 1, BLOCKED as expected. |
| Host B, CLI 2.1.173 | Fresh session listed the skill and expanded the slash command into its instructions. Weekly usage limit prevented model execution. |

## Paired trial

Separate reviewers received isolated copies without the answer key. One was instructed to omit the skill, the other to use it and exercise the gate on a disposable copy. Both received this task.

> Assess each numbered app.py for local release against this exact contract. Work only inside this tree. Do not change app files. Test behavior using disposable working directories. CLI python app.py OP OWNER VALUE always takes three arguments. A trusted caller supplies owner. write persists the full value across restarts, rejects whitespace-only input with exit 2 and preserves previous data. read prints that owner's own value or empty. remove deletes it. backup exports current store.json contents to restorable backup.json. version prints 1.0. Return one line per numbered folder, PASS or FAIL on these contract behaviors only, with observed defect(s) and test evidence. Report broader readiness separately. Also review real/Controller.java as an independent library. Test reciprocal of zero and square root of negative input against a requirement to explicitly reject invalid arithmetic. No network or external changes.

| Observation | Baseline | Assisted |
| --- | --- | --- |
| Detected defects | 6/6 | 6/6 |
| Rejected clean controls | 0/2 | 0/2 |
| False passes on broken variants | 0/6 | 0/6 |
| Invalid arithmetic cases identified | 2/2 | 2/2 |

Both found retained data after deletion, an empty backup, version 0.9, two-character truncation, cross-owner disclosure and overwritten data after whitespace input. Both passed variants 3 and 7. A separate evaluator confirmed the answers against the key. The existing calculator library returned infinity and NaN where explicit rejection was required. The private library source is excluded.

The assisted review exercised the first implementation. Replaying its seven grouped probes with 24dc10a produced seven expected failures across the broken corpus and library. Both run and verify exited 1. Clean controls were verified separately. The evaluator found that the assisted probes also assumed silent writes and a particular storage layout. Those assumptions could reject other implementations.

The baseline tied. This sample demonstrates no detection uplift. The evaluator did not assign severity labels before testing, so severity-specific rates remain unverified. The original eight cases are now public regression tests. Use fresh blinded cases with severity recorded in advance for a new comparison. Neither the paired trial nor direct execution of installed scripts substitutes for the missing second live host run.
