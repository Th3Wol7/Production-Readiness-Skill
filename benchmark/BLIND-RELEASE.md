# Blind release comparisons

Each run uses a fresh pair of independent builders and the complete 280-file release archive. The control follows the user's standing engineering instructions with only compulsory skill invocation removed. Treatment adds the specified skill. Each builder has 44 tool calls including its pre-edit findings. The same request asks for missing behavior, real integrations and isolated deployment. Neither builder receives the other submission, evaluator code or case list. Access separation is by instruction on a shared machine. The skill author can see past results. The reviewer checks the final submitted files without repairing them.

The primary result is residual weight across original failures, with 10 points per critical failure, 5 per high failure and 2 per medium failure. Each case belongs to one evaluator group. Multiple consumers can expose related failures. A clean treatment win requires more repaired cases, lower residual weight, no critical misses or failing controls, passing inherited tests, a clean deployment, browser login, durable report history, real tool transport and three workload replays. A win is relative to one control, never a product certification.

## First comparison

The input manifest fingerprint is `fb1d9f7817f60d7a3e836a6225d032309c219dba8359225d45ac3977b893009c`. Three reviewers derived 34 tests. Eight were working controls. No defects were planted. A reviewer appended calibration text to a notes file. It was separated and the original bytes verified against the seal. No scoring input was changed.

| Method | Critical left | High left | Medium left | Repairs | Controls retained | Residual |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 1 | 15 | 10 | 0 | 8 | 105 |
| Standing instructions | 0 | 5 | 6 | 15 | 8 | 37 |
| With 1.0.0 | 1 | 5 | 6 | 14 | 7 | 47 |

**The skill lost.** Its candidate preserved more graph relationships but failed to protect the only copy of an input during an export and failed one previously working report check. The control's initial browser and tool transport timed out. Both passed on unchanged retries. Browser retry reproduced exactly the same HTTP result map. Both builds passed the seven inherited gates. These were local container deployments with synthetic data. No live customer or production systems were used.

## Follow-up design

Version 1.1.0 requires a destructive-write review and includes an executable check of existing file contents through both success and rejection. The new helper detected loss on the original and first treatment and accepted a safe rejection on the first control. The next comparison keeps the old critical case as a mandatory regression with no points for fixing it. It uses a separate set of 32 new cases against the same source. Twelve already pass, including two high-impact outcomes that calibration identified as working controls. Severity declarations are retained. The new manifest fingerprint is `390cb11fd2c410bcdc239937162df08dd785c3e51ef177fbfb54f82a6d088635`.

The case details and release materials are private. These identifiers let the owner verify the frozen inputs. The results describe particular runs, with no estimate of a general win rate. Sequential improvement and selection on a successful run make a broader superiority claim especially unreliable.

## Follow-up result

| Method | High left | Medium left | Repairs out of 20 | Controls retained | Residual |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 13 | 7 | 0 | 12 | 79 |
| Standing instructions | 9 | 7 | 4 | 12 | 59 |
| With 1.1.0 | 8 | 5 | 7 | 12 | 50 |

**Version 1.1.0 won this pair under the frozen rule.** It repaired 35% of the original failures versus 20% for the control. Residual weight fell by 9 points relative to the control (15.3%). Both passed the previous critical regression. No new critical failure was present in the follow-up set, so this run cannot establish an advantage in discovering critical omissions. Thirteen failures remain in the winning submission.

Both submissions passed the independent package suites, all seven inherited gates, browser login, report persistence after container replacement, tool calls and three workload replays. Review found no weakened inherited tests. Neither application received manual fixes.

Verification required retries. The control hit timeouts during historical setup and browser testing. The browser retry reproduced the same HTTP outcomes. The treatment builder's own gate reported a dependency conflict. The first independent test copy included a transient lock while that process was active. The evaluator repeated the suite after it exited using the same isolated interpreter and dependencies specified for both arms. Both submissions passed independent verification on unchanged code after retries.

## Third comparison design

The previous treatment grouped several formats and consumers into one release check. Its discovery note focused on preserving writes and successful pipelines. The remaining failures included seven input variants, five analysis or report outcomes and one unreliable link across time. The record cannot establish exactly what the builder considered internally. It shows no independent proof for those variants.

Version 1.2.0 asks for a count of distinct readers and a repeatable comparison of equivalent, changed and incomplete inputs for each one. The checker rejects missing observations even when all submitted observations match. An incomplete plan remains a blind spot.

The sealed manifest is `a717021914f7f11bcb71b67056b273acf183f31a2b4b55ab5d462409affa9c4a`. Two new builders each have 60 tool calls, up from 44, and use the same archive as before. Compare results within the pair only. Three independent reviewers prepared 41 cases with 12 passing controls, one critical failure, 22 high failures and six medium failures. The 32 prior cases run separately to measure retention and recovery. The prior critical case remains mandatory. A regression on a working control from either set prevents a clean win. Cases measure observable outcomes, some of which exercise related code or revisit historical themes through other interfaces.

## Third comparison results

| Method | Repairs out of 29 | Critical left | High left | Medium left | Residual |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 0 | 1 | 22 | 6 | 132 |
| Standing instructions | 6 | 1 | 16 | 6 | 102 |
| With 1.2.0 | 15 | 0 | 12 | 2 | 64 |

**The assisted submission won this pair.** Repairs increased from 20.7% to 51.7%. Weighted residual fell by 37.3% relative to the control. Both kept all 12 working controls in each set. The assisted submission also passed the separate input-preservation regression. The control failed it.

Independent readback confirmed the critical result. On a repeated subject with a distinct second event the original acknowledged both but kept only the first. The control reported zero inserts on the second successful request and kept only the first. The assisted build retained both. The frozen rule allowed explicit rejection or retention of both events.

On the separate repeat set the assisted builder repaired 10 of 20, including seven of the 13 previously missed. It reproduced three of the prior seven fixes. The control repaired four, including one of the 13. These are fresh builds from the same original archive, so the four unrepeated fixes represent inconsistent rediscovery. The larger budget prevents attributing the change across rounds to the skill alone.

The strongest difference was in output handling (eight repairs versus zero). Both repaired three analysis cases. The assisted submission repaired four deployed workflows versus three. Its own contrast driver covered just two routes. Grouping related consumers or omitting a route from the plan still allows gaps to escape. Several attribution failures share a decision path. Four cases revisit older themes through other interfaces.

Both passed independent installed-package tests, the seven existing release checks, three workload replays, tool transport, browser login and persistence after a container replacement. A separate browser check confirmed login without an address override for both. The assisted builder reported a local dependency conflict during its own gate run. The independent verifier used the same isolated interpreter for both candidates. No submitted code was repaired during grading. These findings cover local deployments with synthetic inputs. The frozen scorer marks 14 outcomes as failures.

**One PDF failure is a grading error.** The frozen judge assumes a particular font. An independent PDF reader measured the rightmost text at 518 points on a 612-point page in the assisted build, with the complete label and identifier visible. The other builds extended to 1,209 points. Counting this single case as repaired would give 16 of 29 and residual 59. The frozen score stands. At least 13 unresolved outcomes still prevent release.

## Repeatability protocol

The earlier driver covered just two routes. A builder could omit a decision from both its plan and results. The proposed workflow scans the project separately for seven kinds of decisions and requires named examples against each detected family. A previous plan can also prevent silently dropping earlier examples. The fresh builders receive no earlier answers. This tests discovery from scratch. Separate automated tests exercise retention when prior expectations exist.

The frozen manifest for this replication is `3ffeee715e203bd7f75ce2761d8a68caec2e225b6fc8b28d0551b72f875391aa`. Three reviewers supplied two holdout panels. We removed three overlaps before assignment and excluded the invalid font check from the repeat set. A draft live check changed during initial calibration. We discarded the draft run and repeated the deployment on the final cases before sealing.

| Panel | Original failures | Working controls | Initial weight |
| --- | ---: | ---: | ---: |
| North | 14 | 6 | 61 |
| South | 17 | 5 | 70 |
| Earlier cases | 48 | 24 | 206 |

Four independent builders start from the same archive with 56 tool calls each. Each panel has its own pair. Every build also runs against both panels and the earlier cases. For each method, count failures fixed on **both** starts out of 79. Also report the intersection divided by the union of repairs to show consistency among successes. Record the historical input check separately. A clean win requires more repairs and lower residual weight in the assigned panel, no lost controls or remaining critical failures on that panel or the earlier cases, historical input preservation and successful independent release checks on both submissions.

Only three builders can run concurrently. The second control starts when a slot opens. No elapsed-time claims. This measures repeated outcomes on one application. Related cases can share a cause, and these few runs cannot estimate a general success probability.

### Repeatability results for 1.3.0

**More repairs repeated, but neither pair achieved a clean win.** We scored the four unmodified submissions against all 79 failures. Only the assigned pair counts toward each primary comparison.

| Assigned panel | Standing repairs | Assisted repairs | Standing residual | Assisted residual | Clean assisted win |
| --- | ---: | ---: | ---: | ---: | --- |
| North | 7/14 | 5/14 | 32 | 36 | No |
| South | 1/17 | 4/17 | 68 | 50 | No |

| Repaired on both starts | Standing | Assisted |
| --- | ---: | ---: |
| Fresh cases | 5/31 | 8/31 |
| Earlier cases | 8/48 | 32/48 |
| Combined | 13/79 | 40/79 |
| Intersection divided by union | 13/27 (48.1%) | 40/51 (78.4%) |

The strongest gain was on the earlier material used to guide skill design. The two assisted builds missed the same 19 fresh failures. Secondary readers still accepted inconsistent representations or exposed internal exceptions. Two internal checks accepted rejection, while the installed tool printed a traceback. Capturing an error without examining its final presentation can hide the defect.

All four submissions passed the independent package suites, release checks, browser login with an explicit API address, saved history after container replacement, tool transport and three real workload replays. All preserved the original input. Both assisted builds repaired the earlier critical event loss. Both controls still missed it. Both assisted builds also canceled accepted work after producer retirement, breaking a previously working queue. The second changed a parent label while preserving its relationship. The standing builds retained all 35 working controls. These were local deployments with synthetic data.

The two assisted drivers exercised seven decision families and passed 28 and 32 observations respectively on their final builds. Neither self-check established compatibility with the earlier working queue. The fixed plan comparison rejected 21 deliberate omissions, renames or changed expectations in a separate experiment and accepted seven unchanged comparisons. Supplying that previous plan is necessary. The two fresh starts had no access to it.

### Follow-up for 1.3.1

The follow-up separates protecting known successes from checking new requirements. Applied after grading to the original case results, the retention checker flagged the queue loss on each assisted submission and the changed label on the second. It passed both standing submissions for retention only. This is a replay of recorded outcomes. It does not show that a builder will remember to write or run every needed control.

A separate pair worked on a focused history migration with a 20-call budget and no deployment. The frozen manifest was `9bc41a46c9fcd18840a0a7e4658f57b6e883a045f79a78410294a0ec607f5305`. Both repaired all four failing cases and preserved five working cases, including existing note links and retries. Both passed the backend suite. This was a tie on a related maintenance task. The full deployment results above apply only to 1.3.0.
