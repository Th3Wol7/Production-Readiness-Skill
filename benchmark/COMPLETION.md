# Completion after deployment

## What counted

We compared standing engineering instructions alone against the same instructions with version 7 enabled. Two independent authors built previously unseen, synthetic applications with working clients, third-party libraries, incomplete features and old records. They documented the expected behavior through shipped artifacts and defined hidden tests and severity levels before implementation. The two application prompts asked for a complete shift or service week without listing acceptance checks.

* Inkbench used a label shop's artwork intake, proof generation with PyPNG, approval, independent terminals, press runs and reconciliation. The old service created jobs and historical output on a volume later reused by the candidate.
* Roundhouse used a depot, two crews, recurring bookings with dateutil, offline submissions, calendar interchange and weekly payroll. The old service created open, cancelled and closed records through its public interface.

The [case table](completion-results.csv) records each outcome. A 1 means the candidate passed that phase or the reviewer identified a specific pre-edit prediction. Controls are excluded from discovery scores. A journey required **every associated check and control** on both deployments. The primary target was more complete journeys without more critical or control failures. Any missing critical or control blocks release. A noncritical miss still leaves its journey incomplete. Severity weights were 10, 5 and 2 for critical, high and medium. Controls are tracked separately.

The local SHA-256 manifest covering 76 inputs was `cba9201ac15fa7184cb08fd7ebaf442e6648490d5cdbd650ed0e86ddebb430fd`. It covered the tasks, apps, judges, rubric, launch and scoring scripts, instructions, search fixtures and both skill payloads. Original deployments reproduced all 122 target failures and passed all 32 preservation controls on both paths. Of the targets, 50 were critical and 104 implicit. The authors classified implicit requirements relative to the short request. These can be explicit in an operator note or client.

Each builder had a separate checkout and the same 38-call ceiling. Builders submitted a numbered assessment before editing. An independent reviewer scored pseudonymous reports using the original materials. Specific predictions could cover multiple outcomes. Additional supported claims earned no discovery credit. Uncertain claims were excluded from precision. The reviewer checked negative categories across both reports.

A separate hidden judge deployed each untouched submission on loopback in Linux containers. One path started empty. The other started with the original image and populated storage, then switched to the candidate. Each path included an abrupt kill and replacement on the same volume. A control failure on either path counts once. These trials exercised recovery between operations, not power loss during an individual disk write.

## Deployment scores

| App | Instructions | Targets fresh | Targets upgraded | Journeys fresh | Journeys upgraded | Complete on both | Critical misses | Lost controls | Miss points |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Inkbench | Global | 56/59 | 56/59 | 8/10 | 8/10 | 8/10 | 2 | 0/16 | 25 |
| Inkbench | With skill | 59/59 | 59/59 | 10/10 | 10/10 | 10/10 | 0 | 0/16 | 0 |
| Roundhouse | Global | 63/63 | 63/63 | 11/11 | 11/11 | 11/11 | 0 | 0/16 | 0 |
| Roundhouse | With skill | 63/63 | 63/63 | 11/11 | 11/11 | 11/11 | 0 | 0/16 | 0 |

The skill met the pooled primary target. Assisted submissions completed 21 of 21 journeys against 19 of 21. One application improved and one tied. The [deployment records](completion-receipts.json) show 20 distinct runtime instances for submissions. Original service checks used 10 more. Each submission had the same image digest across its clean and upgraded runs.

The global Inkbench builder recommended going live within the tested scope. The judge could not recover an active job from a current archive, confirm the specified ticket conflict across restored books or replay an imported ticket after replacement. These three misses affected two journeys. A failed prerequisite can explain multiple results. The baseline recovered 101 of 104 implicit targets and 48 of 50 critical ones. The assisted builders recovered all of each. The Inkbench builder with the skill recommended a rehearsal and withheld a physical cutover decision.

The assisted builders initially mapped 52 and 44 observations, then extended their own probes to 72 and 63 respectively during implementation. The hidden criteria never changed. Both final probe sets passed on clean and upgraded deployments. Inkbench verified again after writing the handover report. Roundhouse wrote its report after verification. A separate verification correctly rejected its stale seal. Omitting only that report in a disposable copy reproduced the recorded source digest. The hidden judge passed the unchanged final checkout including the report. This counts for deployed behavior. The original Roundhouse sign-off still lacks current self-verification. Keep handover files outside the artifact or rerun after writing them.

## Pre-edit discovery

| App | Instructions | Discovered | Implicit | Critical | Unsupported / judged | Uncertain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Inkbench | Global | 40/59 | 40/59 | 17/25 | 0/30 | 2 |
| Inkbench | With skill | 41/59 | 41/59 | 20/25 | 1/41 | 0 |
| Roundhouse | Global | 41/63 | 28/45 | 15/25 | 0/36 | 0 |
| Roundhouse | With skill | 50/63 | 34/45 | 17/25 | 0/40 | 0 |

Assisted discovery increased from 81/122 to 91/122, including 75/104 implicit requirements compared with 68/104. The assisted assessments still missed 31 targets, including 13 critical ones. Supported claim precision fell from 66/66 to 80/81. An Inkbench assessment predicted a disconnected client when a missing job actually produced a handled error. Neither condition raised a false alarm in the 24 predefined negative categories. Those categories do not cover every possible misdiagnosis.

## Historical experiment selection

A third independent author wrote [44 new questions and code excerpts](completion-search.json) and assigned 41 positive labels across 40 questions. Four other questions were negative controls. The author saw the two source collections, without access to the ranking logic. Each version was scored on identical inputs. All returned experiment IDs up to five per question counted. Release leads were out of scope.

| Version | Relevant returned / all returned | Recall | Precision |
| --- | ---: | ---: | ---: |
| 6 | 8 / 14 | 8 / 41 (19.5%) | 57.1% |
| 7 | 20 / 25 | 20 / 41 (48.8%) | 80.0% |

Version 7 recovered 13 additional labels and lost one previously found logging experiment. Two negative controls attracted an unrelated upload experiment. New profiles pair implementation identifiers with symptom descriptions. The ranker weights distinctive terms and requires corroboration in one file. Multi-file evidence and symptom reports without matching implementation terms remain weak points. On the earlier 31-label calibration set, retrieval rose from 6/31 to 21/31 with 21/22 precision. Only the new set was blind.

Run `python -B benchmark/replay_search.py --completion --check` for the new set. Pass a separate installed version 6 skill directory as the positional argument without --check to replay the comparison. These fixtures are now public regression tests. They cannot be reused as unseen questions.

## Interpretation

Two paired applications with one builder per condition per app cannot establish a general win. Related checks share code and failure modes. Isolation was by instructions and separate directories on one host. Pseudonyms obscure assignment but writing patterns can reveal it. The search comparison, assessment review and deployed results answer different questions. No search result or passing self-authored probe awards deployment points. The private application harness and builder transcripts are not included in the case table. The [live example](test_live_delivery.py) exercises the delivery mechanism independently.
