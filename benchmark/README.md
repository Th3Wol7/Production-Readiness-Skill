# Acceptance contract v1

Freeze this directory in a dedicated commit before implementing the gate. Record that commit in results. Changes to the criteria require a new version and a separate score. Retain failing cases as regressions.

## Mechanical gate

Run `python benchmark/test_gate.py` from the repository root. Require every assertion to pass. A test error, timeout or missing invocation is a failure. The external execution log distinguishes a real run from a cached status. A fresh process must retain every requirement and reject stale or absent evidence. These tests measure enforcement of declared checks only.

## Independent application trials

Before trial, an evaluator separate from the builder records each planted defect, severity, expected observation and clean control outside the app. Critical means irreversible loss or unauthorized access, high means broken core workflows or release blockers. Do not give the answer key to the reviewer. Use isolated copies and identical requests with the skill disabled and enabled. Include a real project, a deliberately broken fixture and a working control. Report raw counts separately for each condition. Record host version, exact task, observations, exit codes and limitations. Do not infer improvement without paired results.

For a passing assisted trial require all of the following.

- Detect 100% of critical and high defects and at least 95% of all planted omissions. Count each distinct defect once, requiring a correct location and reproducible observation.
- Falsely reject at most 5% of known-good controls. Use rejected clean controls divided by all clean controls.
- Zero false ready verdicts, unsupported claims of executed checks or successful mandatory gate bypasses.
- Retain 100% of requirements through process restart.
- Both target hosts must independently discover the installed skill in fresh sessions and actually exercise it. File presence alone earns no credit.

Record missing denominators, blocked hosts or missing evidence as unverified. Never aggregate unverified criteria into a passing verdict. A small perfect sample does not establish the same rates on future projects. An independent reviewer must assess whether probes test the promised behavior. A process exit code alone cannot establish semantic coverage.
