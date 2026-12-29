# Discovery and deployment results

**The revised skill tied standing guidance on deployed repairs.** Both rounds met the ceiling. Earlier identification of a requirement did not translate into more repaired behavior here.

[Protocol, scoring and lock receipts](DISCOVERY.md) were recorded before each comparison. The development pair used a consumer-first review. Revision d60fafc added a scanner before the first confirmation pair. Revision c67dc94 added transition tables and a reverse trace from consumers before the larger reserve pair.

Each cell below shows the standing-guidance result followed by the skill result. A masked reviewer compared each pre-edit list with the corresponding acceptance criteria. The deployed result came from HTTP checks against clean installations and external synthetic data after process termination. Only the deployed result determined a win.

| Round and service | Discovered before edits | Repaired in deployment | Critical repaired | Controls preserved |
| --- | --- | --- | --- | --- |
| Development • notebook | 7 vs 8 of 8 | 8 vs 8 | 3 vs 3 | 4 vs 4 |
| First • stock desk | 8 vs 8 of 8 | 8 vs 8 | 3 vs 3 | 4 vs 4 |
| First • print queue | 7 vs 8 of 8 | 8 vs 8 | 3 vs 3 | 4 vs 4 |
| Reserve • rentals | 15 vs 16 of 19 | 19 vs 19 | 6 vs 6 | 9 vs 9 |
| Reserve • scheduling | 15 vs 14 of 16 | 16 vs 16 | 6 vs 6 | 8 vs 8 |

The first confirmation round left 0 of 101 weighted points per arm. The reserve round left 0 of 220 per arm. Both had zero false completions on the registered checks. The reserve lists each identified 30 of 35 obligations. Examples missed in discovery involved switching terms between old and new contracts, field-level replay conflicts and the resulting state after retracting an offer.

All ten candidates launched on Windows with Python 3.12. The judges made 792 requests across 60 candidate starts, including fresh replacements against retained data. Each arm had 14 tool calls available per service. Builders reported 6, 7, 6, 7 and 8 calls for standing guidance versus 9, 9, 10, 9 and 11 with the skill. Calls vary in cost. This was not a latency or spending comparison.

The services were purpose-built by separate authors. Each builder had the same task and a separate copy. Access separation relied on instructions and isolated directories. No public network, production credentials, real customer data or hosted infrastructure were involved. A single paired run per service cannot establish a general advantage. The [development exercise](notebook/prompt.txt) is now public and should be used only for regression tests.

## Separate field audit

Two independent reviewers designed five additional multi-step journeys per service from the original operator materials without seeing submissions or primary judges. The audit was commissioned after the initial ceiling results. Its tests were frozen before use on the unchanged deployments. Both arms passed 25 of 25, including replay after later changes, rejection without collateral updates, and configuration changes across restarts. This exploratory audit does not change the registered decision.

The measured gain in the first confirmation round was one additional obligation named before editing. It did not recur on the reserve pair. This experiment therefore does not establish superior discovery or delivery over standing guidance.
