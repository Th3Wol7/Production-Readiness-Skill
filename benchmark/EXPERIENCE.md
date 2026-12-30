# Browser experience and operational completion

## Protocol

The primary comparison used two independently authored applications that builders had never seen. Lantern Yard covers advance sales, accessible seating, changes, admission and reconciliation. Textile Register covers accession, treatment records, coordination across desks and return. The authors supplied legacy clients, operator material and stable interface contracts. Some interaction labels and selectors were prescribed to make independent browser testing reproducible. The short prompts did not list all business rules. The applications and records were synthetic.

Before builders started, we froze 80 inputs in manifest `a9fe670812a00f3fe14de0b7f66951b369e78bad0bb8b5122f7eb64677ddf578`. These included application sources, independent judges, task files, test helpers, severity, controls, both skill payloads and the first retrieval cases. Builders received separate checkouts, the same global engineering instructions, deployment and browser access and 48 tool calls. Only readiness activation varied. Isolation was by instructions on one device.

Independent judges ran against the submitted builds without repairs. Each path used a separate Docker volume on loopback. Clean starts used the submitted image. Upgrades populated the older service through HTTP before switching to the new image. Each run included an abrupt kill and replacement on the same storage. Both originals reproduced the intended 125 failures and preserved 18 controls on both paths. Of the targets, 63 were critical, 70 implicit and 49 browser behaviors. Three additional browser checks protected existing behavior.

A journey counts only if every associated target and control passes on both paths. Failures cost 10, 5 or 2 points by severity. Lost controls are separate. Any critical or control miss blocks release. The primary goal was more complete journeys with no increase in critical or control failures. Check counts are correlated. Missing one prerequisite can block several later steps. The browser judges exercised the deployed service through Chromium, including populated narrow layouts, keyboard operation and recovery. The judges' screenshots were graded separately from functional success.

Independent reviewers used pseudonymous assessment and outcome reports. Discovery requires specific evidence in the initial assessment. One prediction may cover several outcomes. Additional supported findings earn no discovery credit. Uncertain claims are excluded from precision. Reviewer judgments can vary. Prose and visual conventions may reveal the condition despite anonymization.

The first search trial missed the precision goal. We then revised only the historical vocabulary and ranking within the skill. Both application discovery scans were compared. The suggestions changed for Lantern Yard and stayed identical for Textile Register. Supplementary builds used independent builders and the revised skill, with the same frozen applications and original global submissions as comparators. The second manifest was `0e10700b52fb828fce966197c441309d9437fd1ae49b5659746c06d218825c8c`. These are repeat builds, not two more independent applications.

## Initial paired results

| Application | Instructions | Discovered before editing | Implicit | Critical | Unsupported claims | Visual / 10 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Lantern Yard | Global | 43/67 | 23/39 | 25/36 | 0/28 | 8 |
| Lantern Yard | With skill | 55/67 | 33/39 | 30/36 | 0/65 | 9 |
| Textile Register | Global | 43/58 | 18/31 | 20/27 | 0/27 | 8 |
| Textile Register | With skill | 52/58 | 26/31 | 24/27 | 0/80 | 9 |

Assisted discovery rose from 86 to 107 of 125 targets and from 41 to 59 of 70 implicit ones. The assisted assessments still missed 18 targets including nine critical ones. No negative-category false alarms were recorded. The assisted assessments made 145 numbered claims against 55 in the baseline. Report length and how builders split compound predictions can influence assessment coverage. Counts alone do not establish efficiency.

The anonymous screenshot review scored hierarchy, density and spacing, readability, action clarity and mobile composition from zero to two each. A single reviewer examined 20 captures across four submissions. Both theater seat maps split ten-seat rows on phones without an obvious row break. Companion placement was clearer in the assisted build. The global theater captures showed Friday, so they could not establish Tuesday's long-name behavior. In the global workroom the reset control crowded a search hint. All four builds scored one out of two for mobile composition.

| Judge | Instructions | Clean journeys | Upgrade journeys | Complete on both | Targets passed on both | Browser targets | Critical misses | Lost controls | Miss points |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | Global | 22/27 | 22/27 | 22/27 | 101/125 | 25/49 | 8 | 0 | 154 |
| Original | With skill | 27/27 | 27/27 | 27/27 | 125/125 | 49/49 | 0 | 0 | 0 |
| Corrected | Global | 27/27 | 27/27 | 27/27 | 125/125 | 49/49 | 0 | 0 | 0 |
| Corrected | With skill | 27/27 | 27/27 | 27/27 | 125/125 | 49/49 | 0 | 0 | 0 |

The primary trial improved discovery and earned higher visual ratings. **The corrected deployment result was a tie.** Every implementation passed all 70 implicit checks. The same tests were used for Textile Register throughout. See [per-case outcomes](experience-results.csv) and [deployment identities](experience-receipts.json). The application harness and submitted sources remain private.

## Why the original judge overstated the effect

The initial theater judge assigned 24 failures to the global app. A single lookup blocked performance selection and most later operations. Its exact label text included the options of a nested select even though the browser's accessible name was correct. A separate minimal reproduction found zero matches with the label lookup and one with the named combobox role. The visible controls and required values were present.

We retained the original outcomes. A separate manifest `65e3f2f736532bab911a044d1a09b293badcf0115579e85ca510d8ce361e7d8f` fixed the query for the two performance selectors only. The corrected judge again rejected all 67 intended gaps on the old application. The comparison uses the same submitted image digests on both judges. The original global deficits of 24 checks, 8 critical misses and 5 incomplete journeys disappeared under the corrected judge. The apparent primary win was a measurement error.

There is a second limitation in the theater contract. Four rows with ten regular seats use C1 and C2. Two companion places use the same codes. Including the wheelchair places gives 42 unique codes against a reported capacity of 44. The checks cannot prove independent sale of all 44 positions. No score authorizes a real venue cutover.

## What the browser gate adds

The first assisted builders froze five browser journeys with 22 observations for the theater and three with 19 for the workroom by final verification. We independently reran verification on each submitted tree. The evidence includes touch and keyboard actions, desktop and phone screenshots, width and clipping signals, process identities and a separate review. The hidden judges checked additional behaviors. Self-authored checks did not earn deployment points.

A passing test can still deliver a poor experience. For example, the workroom stress record has an extremely long title. The initial submissions wrapped it without losing characters. In both phone captures the large heading consumes much of the available screen before the work details. A smaller type scale for extreme values and an easily accessible full value merit inspection. No device lab, physical assistive technology or customer study was part of this trial. Browser checks are evidence of specific behaviors. Visual scoring is a separate judgment.

## Final skill repeat

The final assisted builds completed 27/27 journeys on each path and on both paths together. Both theater judges passed the final theater submission. Across both applications the final builds passed 125/125 targets, including 49/49 browser targets, 63/63 critical targets and 70/70 implicit ones. They preserved all 18 controls. With the corrected judge the global builds achieved exactly the same results. This benchmark establishes no deployed completeness advantage.

| Application | Instructions | Discovered | Implicit | Critical | Browser | Visual / 10 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Lantern Yard | Global | 40/67 | 20/39 | 23/36 | 20/28 | 9 |
| Lantern Yard | Final skill | 58/67 | 35/39 | 32/36 | 23/28 | 10 |
| Textile Register | Global | 42/58 | 17/31 | 20/27 | 19/21 | 9 |
| Textile Register | Final skill | 53/58 | 28/31 | 25/27 | 19/21 | 9 |

Fresh reviewers rescored the same global submissions alongside the final builds. They credited 82/125 discoveries to the global reports and 111/125 to the final reports. The original reviewer had credited those same global reports with 86, illustrating grading variation. No unsupported claims were identified among 55 global and 148 final claims. Fourteen targets including six critical ones were absent from the final assessments. The repeat builders' own final verification covered 21 and 19 observations respectively, including five and three browser journeys. See [assessment scores](experience-reviews.csv) and [individual discovery labels](experience-discovery.csv).

## Historical selection

Both ranking versions searched the same 207 experiment IDs. The revision expands the identifier and symptom vocabulary, normalizes compound terms and inflections, and gives more weight to distinctive combinations in one source file. It suppresses unrelated style queries and near ties. Each comparison counts all returned experiments up to five per case. The independent authors had access to the two source catalogs and wrote English questions, implementation excerpts and labels without seeing the ranking code.

| Questions | Version | Recovered labels | Precision |
| --- | --- | ---: | ---: |
| First 52 | 7 | 29/44 (65.9%) | 29/31 (93.5%) |
| First 52 | Initial candidate | 34/44 (77.3%) | 34/37 (91.9%) |
| First 52, now calibration | Final | 39/44 (88.6%) | 39/39 (100%) |
| Independent 60 | 7 | 16/50 (32%) | 16/19 (84.2%) |
| Independent 60 | Final | 24/50 (48%) | 24/27 (88.9%) |

The first candidate missed the precision target. Two unrelated command-line error suggestions accompanied the correct experiment. We changed the ranker and froze the final skill before a new independent author created the 60-question comparison. The final selector recovered nine new labels and lost one previous match about HTTP response length. Three suggestions were unrelated, including two on negative controls. The target of higher recall without lower pooled precision was met on the new comparison. The remaining 26 missed labels limit its use as a discovery mechanism. Scores across different questions do not measure change.

The previous 41-label calibration set went from 20/41 with 20/25 precision to 37/41 with 37/38 precision. That set had informed development. The confirmation input manifest was `7f5f0d86972256b4764ea46ec46c1ccd71044d1fbcc656fecb673bf6c19af0a9`. The [first cases](experience-search.json) and [confirmation cases](confirmation-search.json) are now public regression fixtures. Run `python -B benchmark/replay_search.py --confirmation --check` and substitute --experience for the first set. Compare with a separate v7.0.0 skill directory as the positional argument without --check.

## Practical limits

The supplied compatibility agreements helped both conditions. Builders had browser tooling available and could add their own browser tests in either condition. A successful control does not prove the baseline would initiate the same testing in less explicit work. No attempt was made to infer real-world reliability from two applications. Repeating the assisted builds used the same tasks, judges and global comparison builds. The repeat is evidence about consistency on those tasks. The sample is too small to separate instruction effects from builder variation.

The application-specific driver remains responsible for meaningful user interactions, expected results, authorization and deployment setup. The helper does not understand business intent, guarantee that every possible state was visited, or prove that a reviewer inspected an image. The independent browser judge can also be wrong, as the first theater result demonstrated.

To exercise the checker on a local machine, supply a CommonJS file exporting a function that launches an installed Playwright browser. Run `node benchmark/test_browser.cjs /path/to/launch.cjs` and `python -B benchmark/test_experience.py /path/to/launch.cjs`. The first checks interaction, passive visits, page overflow and native dialogs. The second exercises the installed evidence workflow using an HTTP fixture, including negative tests for missing review and altered images. It stubs only the deployment receipt. Run `python -B benchmark/test_live_delivery.py` separately for process replacement with persistent data.
