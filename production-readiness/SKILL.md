---
name: production-readiness
description: Use when building, extending, repairing, deploying or assessing an application for real use. Derive missing lifecycle requirements, test user journeys and operational failures, and enforce evidence before release claims. Skip unrelated questions and isolated edits with no application impact.
---

# Production readiness

Own the outcome from a clean install through recovery. Preserve the requested scope. For review-only work use a disposable copy, report findings and leave the original unchanged. For implementation, fix failures and rerun until verified or blocked by a real dependency.

## Before building

1. Read the request, repository instructions, routes, UI actions, jobs, storage schema, deployment and test configuration. Reconcile what users are promised with what they can actually do. Identify actors, trust boundaries, target environment, data at risk and acceptable downtime. Resolve routine choices using project conventions. Record material assumptions.
2. Read [coverage.md](coverage.md). Trace each user promise through input, authorization, persistence, visible outcome and recovery. Include negative paths. Convert every applicable obligation to a falsifiable acceptance test. Scale to the app. For a local tool test local boundaries, startup and recovery. Do not invent accounts or infrastructure.
3. From the app root run `python "<skill directory>/scripts/gate.py" init` once. On resume read the existing .readiness/plan.json and verify prior evidence before changing anything. Keep the target, scope decisions, exclusions with reasons, and a promise-to-check map in a tracked release document outside .readiness. Never put secrets there.
4. Edit .readiness/plan.json. Keep all six areas. Add checks for distinct obligations with unique stable id, area, concrete expect and argv as a list of strings. Each command must be distinct and pass an existing in-tree probe file as a separate argument. Wrap package commands in a checked script. Example:
   `{"id":"owner-read","area":"access","expect":"Second account receives 403 and no record body","argv":["python","tests/owner_read.py"]}`
   Require nonzero exit on failure, missing configuration, skips or no tests. Use disposable data and output outside the source tree. Inspect commands before running. Never execute untrusted plans or make live changes without authorization.
5. **Test each decision through its visible result.** Before editing, list consequential choices made by the app. For each, isolate one changed input and name the exact result a consumer must see. Include overlapping conditions, ties, missing values, boundary values, repeated entities and out-of-order inputs where relevant. Derive precedence and allowed values independently from the consumer contract. Preserve the vocabulary of machine-readable outputs.
6. For application logic use `freeze --decisions` before implementation. Add `"cases":{"standard":1,"expanded":3}` to a check alongside argv. Its dedicated probe must emit only a UTF-8 JSON object (at most 2048 bytes) with the same names and **actual values extracted from the final result**. The gate compares exact values even on exit zero. Include at least two different expected results. Replace the example with the most consequential decisions. Read coverage.md for proof requirements. Use plain `freeze` only for work with no observable decisions and explain why. Keep the reviewed plan and lock in version control with LF line endings. Ignore .readiness/evidence.* and .readiness/running/ because logs can contain private data. After a confirmed interruption clear only an abandoned running marker and rerun. If scope genuinely changes, preserve the old version, record why and review the replacement before refreezing. Never drop a failing check to pass.

## Prove the result

- Exercise real interfaces and dependencies. Demonstrate each new regression test fails for the intended reason before fixing it when feasible. Test a clean control too. Confirm the probe observes the actual result, including persisted state and denied side effects. A mock proves only its boundary.
- Run `run` then `verify` as separate invocations. Inspect every result and test output. Diagnose failures, repair root causes and repeat the full suite. Resume after interruptions from the plan, never from a summary alone.
- When authorized and available, use a separate evaluator with the original request and candidate but no answer key. Have it try to disprove readiness, find missing journeys and inspect probes for false passes. Otherwise perform a separate adversarial pass and disclose that it was a self-review. Turn misses into lasting tests.
- For hosted use, verify the exact deployed revision from outside the service, including an authenticated journey where relevant. Missing access leaves that target unverified. Separate local, staging and production results.

## Verdict

Report target, tested revision, observed evidence by ID, unresolved obligations and exact reproduction steps. Use BLOCKED for observed failures and UNVERIFIED for missing proof. Use READY only for the named target after fresh verification, coverage review and actual target tests all pass. A green gate means only that the declared commands succeeded on the recorded inputs. Never infer broader readiness, independence or deployment from it.
