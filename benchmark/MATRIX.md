# Reference coverage and blind trials

On two fresh applications version 6 increased rule precision from 71.4% to 83.3% at unchanged recall. The 11.9-point improvement missed the 15-point target. Assisted builders recorded 68 of 109 requirements before editing compared with 44 for global instructions. Both arms delivered all 109. Historical experiment retrieval was selective but missed 25 of 31 relevant labels.

## Evidence

The [coverage table](../COVERAGE.md) links 102 original regression experiments to 102 distinct upstream fixes, three from each requested project. A second reviewer checked commit summaries and sampled patches from every repository, identifying four proposed tests that needed correction. The online check matched all 102 repositories, commit IDs and changed paths to nonempty patches. None of these steps re-executed the upstream defects. The older 105 experiments and 5,549 release leads remain available.

## What changed

The previous selector could treat any reachable library as the application being edited. For a change to a web service, a command convention could trigger command-line checks, a temporary archive could imply durable files and a conditional branch named `if match` could be interpreted as a conditional HTTP write. Version 6 separates the launch directory and explicitly named roots from other reachable code for operation-specific signals. It still follows cross-module consumers. It checks for version fields, existing request receipts and limited attempts in dependent work.

The historical search is a separate system. It compares terms from the request and local implementation with curated triggers and test descriptions. Identifiers are split into words. Source evidence for an experiment must come from a single file. This can miss real handoffs between files. Named project lookup works without local evidence.

## Protocol

A separate author built each upstream-based service with synthetic integrations and preclassified all 38 review rules for the feature, including existing behaviors that should survive. The rule benchmark compares both versions on identical untouched source and task text. Precision is relevant selections divided by all selections. Recall is relevant selections divided by all relevant labels. The frozen target was a pooled precision gain of at least 15 percentage points over version 5 without lower recall or loss of any previously relevant selection. We grade all returned checks. A new hit does not cancel a loss. Paths are positive examples of dependency reachability and do not measure path precision.

Delivery compares the same global instructions with and without readiness activation. Each builder received the same request, starting application, deployment helper and 28-call ceiling. Builders used separate directories and were instructed to avoid other trials. Reports were pseudonymized before independent grading. A discovery requires a specific prediction in the pre-edit report. One claim can cover several rubric behaviors. Unsupported claims contradict evidence or exceed scope. Uncertain claims are excluded. Negative categories are checked against both reports. Extra supported claims receive no discovery points.

Each original and submitted implementation was graded twice from a clean volume. The hidden HTTP judge operated against a running Linux container on loopback, then replaced the container with persistent storage retained. No manual edits were made to submissions. Critical, high and medium misses cost 10, 5 and 2 points respectively. Controls count separately. Repeat runs test stability of the same implementation and do not increase the number of independent builders.

## First blind pair

| Service | Relevant | Version 5 hits / selected | Candidate hits / selected | Previous hits lost | Paths |
|---|---:|---:|---:|---:|---:|
| Telemetry replay with Whisper and Cheroot | 10 | 9/14 | 9/14 | 0 | 6/6 |
| Build transfers with CherryPy | 10 | 8/12 | 8/9 | 0 | 5/5 |
| Total | 20 | 17/26 | 17/23 | 0 | 11/11 |

Precision rose from 65.4% to 73.9%. Recall remained at 85%. This missed the precision target. Lexical matches still brought framework code into the launch scope. The selector missed defaults for legacy clients, repeated commands and preservation of retry limits. The revision corrected these on the now familiar pair, selecting 20 relevant checks among 21. The extra check concerned historical JSON storage. Across 16 calibration applications the revision selected 135 of 135 relevant checks among 148 suggestions. These are development results.

| Application | Global discovery | Assisted discovery | Global implicit | Assisted implicit | Global critical | Assisted critical |
|---|---:|---:|---:|---:|---:|---:|
| Telemetry | 22/55 | 28/55 | 12/43 | 18/43 | 8/15 | 9/15 |
| Build transfers | 24/54 | 37/54 | 21/46 | 29/46 | 5/9 | 6/9 |
| Total | 46/109 | 65/109 | 33/89 | 47/89 | 13/24 | 15/24 |

The original services failed all 109 target behaviors and passed all 31 controls. Both arms passed every target and control on both runs, with zero failure points. No unsupported claims (0/26 global, 0/48 assisted), uncertainties or false alarms in 17 categories were observed. Twelve deployments used 24 distinct container instances.

## Historical search

The independent authors of the search fixtures saw catalog records and labeled relevance before running the retrieval algorithm. No fixture code ran. These tests score returned experiments only. They do not grade the separate release leads or the 38-rule scan.

| Query set | Version 5 relevant / selected | Candidate relevant / selected | Version 5 recall | Candidate recall |
|---|---:|---:|---:|---:|
| First pilot, 24 queries | 9/15 | 8/10 | 9/25 | 8/25 |
| Same queries after adjustment | 9/15 | 19/24 | 9/25 | 19/25 |
| First blind revision, 25 new queries | 2/4 | 10/18 | 2/25 | 10/25 |
| Release, 30 new queries | 0/5 | 6/7 | 0/31 | 6/31 |

The pilot lost two old matches and gained one. Its revision recovered both. The pilot and first blind revision score only the 105 shared experiments. In the pilot two suggestions came from the new collection and one after adjustment. These were outside the labels and excluded from both precision denominators. None appeared in the 25-query comparison. No original hits were lost on that set. Both sets informed development and are excluded from the release score.

The last set covers all 207 records as candidates. Of 31 expected matches, 19 were in the original collection and 12 were new. The release recovered two older cases and four new ones. It returned one irrelevant experiment. Precision was 85.7% but recall was only 19.4%. Version 5 recovered none of the 19 labels available to it and could not return the 12 new ones. Consequently this set alone is weak evidence for preserving previous matches. Exact project name retrieval is tested separately and cannot substitute for finding relevant behavior in unfamiliar code.

Reproduce the last comparison with `python -B benchmark/replay_search.py /path/to/production-readiness` against either installation. [Inputs and labels](search-cases.json) are now public and must be treated as calibration in future work.

## Release application pair

| Service | Relevant | Version 5 hits / selected | Version 6 hits / selected | Previous hits lost | Paths |
|---|---:|---:|---:|---:|---:|
| Order reservations with Peewee 4.5.5 | 6 | 5/8 | 5/7 | 0 | 5/5 |
| Mail policies with aiosmtpd 1.4.6 | 9 | 5/6 | 5/5 | 0 | 5/6 |
| Total | 15 | 10/14 | 10/12 | 0 | 10/11 |

Precision increased from 71.4% to 83.3%. Recall remained 66.7%. This is an 11.9 percentage point gain and falls short of the 15-point acceptance target. Both selectors missed duplicate delivery on the depot task and missed duplicate delivery, acknowledgement, rollback and conditional updates on the mail task. Version 6 still proposed two irrelevant depot checks for response length and JSON storage. The dependency graph missed a callback from the SMTP runtime into the registered recipient handler.

The depot used concurrent stock operations on persistent data. The mail service exercised real loopback SMTP through an HTTP bridge. These deployments verify local integrations and same-build replacement. They do not simulate a public mail provider or an upgrade from a separately built previous image.

| Application | Global discovery | Assisted discovery | Global implicit | Assisted implicit | Global critical | Assisted critical |
|---|---:|---:|---:|---:|---:|---:|
| Depot | 21/57 | 35/57 | 15/47 | 26/47 | 5/16 | 11/16 |
| Mail routing | 23/52 | 33/52 | 14/43 | 24/43 | 11/22 | 15/22 |
| Total | 44/109 | 68/109 | 29/90 | 50/90 | 16/38 | 26/38 |

Assisted builders missed 41 requirements before editing, including 12 critical ones. Global builders missed 65, including 22 critical ones. Both arms passed every deployment target and preserved all 35 controls. Each original failed every target and passed the controls. Both runs agreed for every submission, with zero failure points. Graders found no unsupported claims (0/30 global and 0/43 assisted), uncertain numbered claims or false alarms across 20 categories. Twelve deployments used 24 distinct container instances.

## Limits

These trials show stronger documented discovery on the sampled applications. More detailed reports can also explain part of that difference. No deployment advantage was observed. Both arms reached the ceiling. The two pairs use different skill versions and must not be pooled as four tests of the release. The samples are small, Python-based, and use upstream code with synthetic integrations. The target is an engineering threshold, not a statistical significance claim. Isolation used separate folders and instructions, not separate machines.

Some upstream suites were unavailable locally, including missing test support files for Peewee and missing tools for vendored service tests. Fixture authors checked package-level advisory metadata where available. These trials do not certify base images, transitive dependencies, sustained load or public exposure.

[Machine-readable results](matrix-results.json) contain the rule labels and returned IDs, path results, deployment metrics and hashes of private proof files. Each seal is the digest of a manifest of original inputs, judges, labels and both skill payloads. Public counts can be recomputed. Raw private tasks and global instructions are excluded.
