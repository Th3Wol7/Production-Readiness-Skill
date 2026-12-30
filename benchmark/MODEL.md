# Automatic behavioral model discovery

The question was whether inferring actions and state transitions from a public API leads to confirmed business defects that people and prior examples missed. A separate developer built each service without deliberate faults. These are small synthetic services with real HTTP, persistent SQLite, independent readers and linked workflows. They do not represent a sample of customer deployments.

## Blind review

Both arms used the same global instructions, which require a readiness workflow. The control used version 1.4. The candidate used the new tool. Independent reviewers received identical source snapshots, wrote predictions before execution and worked in separate folders on the same host. One reviewer per arm covered the first two services. A new reviewer per arm covered the third. The evaluator froze expectations and graded anonymous reports independently. This is instruction-based isolation. No statistical claim follows from this sample.

One point represents a confirmed business defect with a distinct cause. The evaluator required a supported public operation, an independent expectation, two fresh reproductions and a nearby passing control. Ambiguous claims were excluded. A previously unforeseen discovery also had to be absent from the developer's risk record, both initial reviewer predictions, the evaluator's frozen cases and the shipped knowledge at the specific trigger-and-effect level. These records cannot establish what someone privately thought.

| Service | Frozen defects | Control hits | Candidate hits | False reports, control / candidate |
| --- | ---: | ---: | ---: | ---: |
| [Enamel exchange](model/coral/brief.md) | 0 | 0 | 0 | 0 / 0 |
| [Mosaic ledger](model/delta/brief.md) | 1 | 1 | 1 | 0 / 0 |
| [Reel room](model/birch/brief.md) | 0 | 0 | 0 | 0 / 0 |

Both reviewers found the mosaic issue manually. A closed panel retained a historical line pointing to a bin that had supplied spares only. The stock reader showed the bin fully free. Placing it on hold, splitting it or merging it returned 503. The evaluator counted one medium defect. The product developer and reviewers had considered spares generally. The evaluator specifically predicted reuse of a spare-only source. This fails the stricter novelty test.

## What the runner actually did

The first automatic pass tried 192 sequences per app with process replacement. It saw 68 distinct states on the enamel exchange and 14 on the mosaic ledger. It tried 1,652 edits across those services with no confirmed automatic discoveries. The mosaic examples included a repeated reservation that belonged before close. Grouping examples by route put it too late. Close and reopen never succeeded.

After seeing this gap, we used shared numeric counters to order examples and retargeted commands at records whose state changed. The runner now blocks a check when a supported POST route has no successful execution. This revision was frozen before the third service was inspected. The first two rows below are replays. Only the last row tests transfer of that revision.

| Service | Sequences | Distinct states | Distinct transitions | Accepted / rejected edits | Blockers |
| --- | ---: | ---: | ---: | ---: | --- |
| Enamel exchange | 192 | 68 | 285 | 530 / 270 | None |
| Mosaic ledger | 192 | 14 | 201 | 1,247 / 319 | One server error |
| Reel room | 192 | 32 | 242 | 1,749 / 315 | None |

The reel room was a new business domain with the same service conventions, including an explicit workspace revision. Three advisory correlations failed because summing fields of a report combined totals with overlapping categories. They were not independently supported defects. These are three noisy leads even though no false defect was reported.

The automatic replay of the mosaic service found the 503 using only public examples and observed state. Two independent fresh replays of the 12-action trace returned 503. Changing the revised design from three to two ink tiles per copy made the same action pass twice. All four outcomes persisted through process replacement. This demonstrates regression detection after a known failure informed the algorithm. It earns no blind discovery credit. When an evaluator has no qualifying defect, recall is undefined.

## Reproduce the exploration

The fixtures below intentionally preserve their evaluated behavior. Use them only for local testing. Review the launch command and [safety and coverage limits](../skills/production-readiness/MODEL.md). From the repository root, change into benchmark/model/delta or the corresponding coral or birch folder, then run:

    python -B ../../../skills/production-readiness/scripts/ready.py model openapi.json --budget 192 --restart -- python -B "{root}/app.py" "{port}"

The runner starts each sequence with a new working directory and a loopback port. It terminates the service and starts it against the same store before checking the final state. A nonzero exit is expected on the mosaic fixture. Look at violations, inputs and unreached. A trace is actionable evidence to replay. A numerical hypothesis is a question to investigate.
