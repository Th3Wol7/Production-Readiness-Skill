# Can an independent checker catch a wrong business decision?

**Blind result: tie.** Neither reviewer established an unforeseen defect. We have no evidence of improved discovery on unmodified applications in this trial. Both reviewers correctly withheld unsupported findings. The raw checker was noisy.

## What ran

Two developers independently built fresh synthetic applications without planted faults. Flint schedules ice core spectroscopy with cooling constraints, displaced reservations, weighted costs, carry and overdue publication restrictions. Jade manages kiln reservations, locked prices, partial payments, reversals and closed periods. The kiln domain appeared in earlier work. These implementations were new to the reviewers. Both expose a local HTTP API backed by SQLite. Testing used isolated working directories and replacement processes, with no external deployment.

One reviewer per arm received the same global instructions, public files and six-minute allowance. The global policy already requires the installed skill, so the comparison is version 1.5 against the candidate. Each reviewer froze predictions before inspecting source and manual findings before receiving automated results. A separate rule writer saw only the handbooks and API descriptions. That extra work increases the candidate's total cost. Both engines had a cap of 96 sequences per application. A judge froze the severity rubric and a 28-scenario ledger independently, then graded anonymized reports.

A surprise required a repeatable business violation with a passing neighbor and no matching trigger and consequence in the frozen expectations, predictions, author notes or historical material. No violation reached that screening stage. Absence from written predictions would still be limited evidence of novelty.

| First pass | Completed sequences | Distinct states | Successful write routes | Business signals |
| --- | ---: | ---: | ---: | --- |
| Previous Flint | 96 | 78 | 13/15 | No violations. Close and publish never succeeded |
| Previous Jade | 96 | 129 | 13/13 | No violations |
| Candidate Flint | Aborted | Unknown | Unknown | Unbound variable in the independent restore check |
| Candidate Jade | 96 | 181 | 13/13 | 19/25 rules ran. All six warnings were false |

The Jade checker interpreted a list of studio names as an empty set of records. It therefore predicted zero totals and refused four valid transactions. Two fresh replays confirmed the original billed amount of 2140 cents and cash of 1540 cents. The judge awarded each arm zero confirmed defects, zero false final reports and zero severity points. Precision and recall are undefined because neither the final reports nor the expanded ledger contains a defect.

## Follow-up evidence

After the failed run the engine began trapping checker exceptions as missing evidence. The unchanged Flint policy then completed 96 sequences, reached 132 states and all 15 write routes. Only 15 of 21 rules ran. Restore still failed in the checker. A suggested relationship between run count and the sum of cycle numbers broke naturally in cycle two. No application failure followed.

We then changed one calculation per disposable copy. In Jade change the two five-tile thresholds in the quote expression to six. In Flint change max(start, 16) to max(start, 17) in the peak calculation. With 48 restart sequences per copy the previous engine signaled neither calculation error. The sealed policies flagged both alongside the existing noise. For example, seven tiles now cost 1350 instead of 1300 cents. These are seeded diagnostic controls selected after inspection. They do not establish a general detection rate.

## Repeat the automated checks

From either [Flint](semantics/flint) or [Jade](semantics/jade), review app.py and policy.py before running local code. The examples preserve the faulty policies to demonstrate why a blocked result needs investigation. The repository copies use normalized line endings and terminal whitespace with fresh digests. The original trial used frozen byte copies.

    python -B ../../../skills/production-readiness/scripts/ready.py model openapi.json --brief brief.md --policy policy.py --seal business.lock.json --budget 96 --restart -- python -B "{root}/app.py" "{port}"

Expect exit 1 and a JSON report. Inspect business.policy_errors, unexercised and discrepancies. The current runner preserves partial coverage on checker errors. To reproduce the earlier baseline, point the command at the version 1.5 runner and omit --brief, --policy and --seal with their values. Use 48 for the separate mutation controls. Never use these published fixtures as fresh blind targets again.
