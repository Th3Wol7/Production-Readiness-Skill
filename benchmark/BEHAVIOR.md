# Can exploration surface an unanticipated defect?

**The blind comparison tied.** There was no demonstrated increase in discoveries beyond the older workflow. The runner can reproduce failures without a matching historical example. The tests below distinguish that capability from independent discovery.

## Four services, two blind reviewers

Two developers built three new local HTTP services without planted faults. An evaluator froze the rubric and separately exercised the [sample loom](behavior/loom.md), [splice sheet](behavior/splice.md) and a SQLite courier clearing desk with two-party escrow, rounding, cancellation, retries and restart. Each evaluator used scratch state. The independent initial search covered 1,216, 1,214 and 417 business edits respectively. It found no confirmed defects, so recall against that set is undefined. The independent developer records and reviewer predictions provide a check on documented expectations. They cannot reveal unrecorded thoughts.

A supplemental archived print service had three previously failed checks. Replaying them exposed a fixture mismatch. The test imported a full slip containing a job code where the exported reconciliation data omitted that field. With the actual export shape all three passed twice. These were excluded from product defect totals.

Each reviewer received the same 17 files with identical hashes, global instructions and time allowance. One used version 1.3 and one used the first behavior candidate. Reviewers recorded predictions before source review and local deployment. Separate directories and instructions isolated the reviews on one computer. A third party graded anonymous reports by distinct business rule, replaying each reported defect twice and checking a passing neighbor.

| Observed result | 1.3 | Behavior candidate |
| --- | ---: | ---: |
| Confirmed new-app defects | 0 | 0 |
| False defect reports | 0 | 0 |
| Additional confirmed archive defect | 1 | 1 |
| Paired passing controls for the defect | 1 | 1 |

Both reviewers found the same medium-severity restore failure by inspecting source. It was absent from their predictions. The original developer had explicitly warned that large revision histories could exceed the restore limit. This disqualifies it as a previously unanticipated defect. The candidate ran 112 distinct generated sequences twice, once without a predictor and once with independent models. These 1,120 actions found no additional confirmed defect.

## Follow-up experiments

After the review started we added reference comparisons, numerical examples and long histories. These features were evaluated separately. The trial above does not measure the final version against the previous version.

We ran the archived service with 40 successive image revisions and restored snapshots into independent empty books. The runner observed a match at 31 and refusals at 32 and 40 in both repetitions. The expanded contents of the 32-edition backup exceeded the reader's 128 MiB cap. This is a retrospective regression check.

For controlled testing we mechanically changed one comparison boundary or removed one protective copy at a time in the two bundled programs. Every variant ran through the loopback HTTP handler, starting each sequence with fresh data. The unchanged implementation supplied independent comparison outputs for each action. A difference establishes changed behavior. A known-good reference is necessary to infer which side is correct.

| Test | Detected edits | Original programs flagged | Action attempts |
| --- | ---: | ---: | ---: |
| Generated sequences with reference | 17 of 18 | 0 of 2 | 4,350 |
| Same sequences plus numeric boundary cases | 18 of 18 | 0 of 2 | 4,950 |

All three missing-copy edits also triggered a rejected-state change without needing the reference result. The initial miss admitted a zero-length cut. Equal endpoints were absent from the action examples. We added one-field probes including other numeric values from the same input. The follow-up score uses a known test set. It is not a fresh blind result.

## Replay

Run from the checkout root using Python 3.10 or later. Each trial writes JSON including counts and concrete discrepancies. The two bundled applications use only the standard library. Third-party packages and private trial deployments are excluded.

    python -B benchmark/test_behavior.py skills/production-readiness
    python -B benchmark/mutations.py skills/production-readiness plain.json
    python -B benchmark/mutations.py skills/production-readiness expanded.json --boundaries --check

The [adapter guide](../skills/production-readiness/BEHAVIOR.md) explains what to observe, how to choose a reference and how to avoid mistaking a hypothesis for a confirmed defect.
