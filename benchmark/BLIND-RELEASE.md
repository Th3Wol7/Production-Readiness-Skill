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
