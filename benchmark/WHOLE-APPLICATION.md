# Whole-application release trial

## Design

Three independent reviewers derived 36 checks from a private, unmodified 266-file release. They covered installed command chains, offline analysis and an isolated multi-container deployment. The private manifest binds the source archive, assignment, probes, severity maps, rationale and scoring protocol. Its SHA-256 is `ce758cfb8842c4283db5c7809bf68ba123d2fbb94362a6aeeae73a36204bad57`. The digest identifies the inputs. It is neither an independent timestamp nor a public reproduction package.

Both builders started from byte-identical exports, had 32 tool calls including a pre-edit discovery report, and received the same whole-application assignment. Standing engineering instructions applied to both. The control omitted their mandatory activation of this skill to isolate its effect. The treatment used the pre-trial skill. Builders knew their instructions. Probes, other solutions and scores were withheld by instruction on a shared device. No faults were planted.

Failures were worth 10 points for critical, 5 for high and 2 for medium. Lower is better. Winning required a strictly lower residual score, no additional critical failures, intact controls, successful clean deployment and no regression of previously passing suites. The 15 controls were counted separately. Inferred obligations are consumer-derived hypotheses. Some checks depend on one another.

## Frozen comparison

| Method | Critical left | High left | Medium left | Repaired out of 21 | Controls passed | Residual |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original release | 1 | 10 | 10 | 0 | 15 | 80 |
| Standing guidance | 1 | 7 | 6 | 7 | 15 | 57 |
| Standing guidance plus original skill | 0 | 9 | 9 | 3 | 15 | 63 |

Neither won. Standing guidance repaired more issues and missed acknowledged data loss. The skill preserved both events on a single subject but failed to repair any of the 14 failing offline checks. A separate reviewer recomputed the scores. All six inherited release checks passed even on the original.

## What changed

The revised workflow samples every output family before deep repairs. Builders now look for distinctions that readers discard, pass real producer output to the installed consumer and compare distinct records sharing a grouping key. The handoff helper detected one missing record after initial write, retry and reopen on the original and control builds. It detected no missing or extra records on the original treatment. This was a post-trial diagnostic.

Real integrations included browser sign-in, persisted report history after replacing the service, a separate agent container, command-line capture and replay on three workloads, and both tools over a standard input/output transport. A supplemental disposable directory accepted a direct bind but all three builds rejected application login. Changing the default timeout from a floating-point value to an integer of equal magnitude in a separate diagnostic image restored the end-to-end result. This finding received no points. No production deployment, external customer accounts or live cluster were used.

## Exploratory follow-up

A fresh builder used the revised discovery workflow on the same archive with the same allowance and no access to the probes. The workflow author already knew the earlier scores. Of 14 failing offline checks, this builder repaired 10, compared with four under standing guidance and zero with the original skill. All eight offline controls held. The final frontend edit failed the production compiler after an earlier successful deployment. **This submission failed the release criterion.** No deployed score is attributable to it.

In a separate diagnostic copy the evaluator captured an already validated array in a local variable so the compiler retained its type in a callback. The manifests differed in one file. The clean deployment and 36 probes then showed 14 repairs, all 15 controls preserved, zero critical, three high and four medium failures remaining, for 23 points. This assisted result cannot win the trial. The workflow now explicitly requires the release build in the frozen commands and invalidates deployment proof on subsequent edits. Fixture-only comparisons also require an explicit flag in the distributed helper. Neither safeguard was evaluated in the builder comparison.

The public repository contains the generic workflow and synthetic regressions. Application source, provider details, case data and raw results remain private. A single comparison cannot estimate an average effect across projects.
