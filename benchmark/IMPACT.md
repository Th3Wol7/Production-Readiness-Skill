# Dependency tracing and deployment trials

The release passed the predeclared selection target on two fresh applications. The assisted builders found 76 of 86 requirements before editing, compared with 55 for global instructions. Both delivered all 86. Precision improved by 30.9 percentage points and recall by 14.3 points. Three earlier candidates lost relevant rules and are shown separately below. See the [release round](#release-round) and [machine-readable scores](impact-results.json).

## What the scores measure

We compared two different things.

* **Selection** compares version 4 and its successor on identical initial checkouts and change requests. Each application author independently classified all 38 rule IDs before seeing either output. Precision counts relevant suggestions divided by all suggestions. Recall counts relevant suggestions divided by all relevant rules. A loss means a previously selected relevant rule disappeared for that same task. The target was a pooled precision gain of at least 15 percentage points with no lower recall and zero losses.
* **Delivery** compares fresh builders using personal global engineering instructions alone or the same instructions with readiness enabled. Both arms received identical source, task, deployment helper and a 28-call ceiling. Version 4 was not a third builder arm. Each pair represents one implementation per arm. A second deployment checks repeatability of the resulting code.

Task authors supplied upstream-based applications with synthetic first-party integrations, hidden HTTP judges, working controls, implicit requirements, severity and at least eight potential false alarms per task. Scores use the original frozen submissions without repairs. Each run built a Linux image and started a loopback HTTP service on a fresh volume. Each judge replaced the container and exercised the service with the same volume. This tests local deployment and persistence. It does not establish public hosting, live provider reliability, operational security or sustained capacity.

A separate grader received pseudonymous reports and the original tasks and rubrics. Discovery requires a specific pre-edit prediction of an originally failing behavior. A claim can cover several behaviors. Supported extras earn no discovery points. Unsupported claims contradict evidence or exceed scope. Uncertain claims are excluded from the claim denominator. False alarms count predefined misconceptions across both the initial assessment and final report. Failed critical, high and medium requirements cost 10, 5 and 2 points respectively. Working controls are counted separately.

## First blind round

| Service | Relevant | Version 4 hits / selected | First candidate hits / selected | Lost | Documented paths found |
|---|---:|---:|---:|---:|---:|
| Order pricing with Bottle 0.13.5 | 10 | 5/14 | 5/7 | 2 | 5/6 |
| Regional publishing with Grip 4.6.2 | 9 | 9/14 | 7/8 | 2 | 5/6 |
| Warehouse settlement with SQLite Web 0.8.2 | 10 | 6/17 | 6/7 | 1 | 4/5 |
| Total | 29 | 20/45 | 18/22 | 5 | 14/17 |

The first candidate failed. Precision rose from 44.4% to 81.8% while recall fell from 69.0% to 62.1%. New hits masked five losses. A framework match failed to lead back to the application's storage module. Requiring explicit export terms suppressed two live print contracts. An incoming CSV contract was missing from the initial implementation.

The revised traversal follows launch paths, imported arguments and package re-exports. It checks reachable delimited writers and recognizes new delimited input from the request. On these now familiar applications it selected 29 relevant checks among 32, recovered all 17 documented paths and lost zero previous hits. The path denominator consists of author-selected positive examples. Reachability can be indirect and cannot establish that every edge is correct. This replay is calibration only.

| Application | Global discoveries | Assisted discoveries | Global implicit | Assisted implicit | Global critical | Assisted critical |
|---|---:|---:|---:|---:|---:|---:|
| Orders | 11/27 | 15/27 | 7/20 | 10/20 | 4/10 | 5/10 |
| Publishing | 18/37 | 30/37 | 9/20 | 14/20 | 5/9 | 7/9 |
| Warehouse | 21/38 | 33/38 | 19/36 | 31/36 | 6/11 | 10/11 |
| Total | 50/102 | 78/102 | 35/76 | 55/76 | 15/30 | 22/30 |

The first candidate surfaced more requirements before editing. Both arms then passed all 102 requirements and all 31 controls, with zero failure points, zero unsupported claims (0/40 global and 0/60 assisted), no uncertain claims and zero false alarms in 24 categories. The original checkouts failed every target and passed every control. All 18 deployments agreed across repetitions and used 36 distinct container instances.

## Second blind round

| Service | Relevant | Version 4 hits / selected | Second candidate hits / selected | Lost | Documented paths found |
|---|---:|---:|---:|---:|---:|
| Editorial rights with WsgiDAV 4.4.1 | 8 | 4/14 | 6/8 | 0 | 5/6 |
| Depot delivery holds with Huey 3.6.0 | 7 | 6/17 | 5/9 | 1 | 5/6 |
| Total | 15 | 10/31 | 11/17 | 1 | 10/12 |

Precision rose from 32.3% to 64.7%. Recall rose from 66.7% to 73.3%. This still failed the no-loss criterion. The worker's attempt limit was explicit in a referenced operator handbook. A direct match on the change request alone missed it. The graph also missed an injected queue instance stored in an intermediate variable.

The third candidate follows local instances of imported constructors and reads bounded, explicitly referenced project documents for evidence of retry limits, conflict checks and atomic updates. On the familiar pair it selected 15 relevant checks among 21. Across all ten calibration tasks (five earlier tasks and the first two rounds here) it selected all 85 positives. These replays are excluded from the final blind score.

| Application | Global discoveries | Assisted discoveries | Global implicit | Assisted implicit | Global critical | Assisted critical |
|---|---:|---:|---:|---:|---:|---:|
| Editorial rights | 12/38 | 18/38 | 6/30 | 10/30 | 4/9 | 6/9 |
| Delivery holds | 21/35 | 28/35 | 15/27 | 22/27 | 7/9 | 7/9 |
| Total | 33/73 | 46/73 | 21/57 | 32/57 | 11/18 | 13/18 |

Both arms passed all 73 requirements and 25 controls, with zero failure points, no unsupported claims (0/24 and 0/57), no uncertain claims and no false alarms. Each author supplied ten negative categories, so the grader checked all twenty, including four beyond the planned sixteen. The original services failed all 73 targets and passed every control. All twelve deployments agreed across repetitions and used 30 container instances.

The hidden deployment suite covers a defined set of workflows. Some inherited suites could not run locally or had unresolved failures. In particular, the global delivery-holds build reported six failures and twenty errors in a Windows discovery run, up from four failures and twenty errors before changes. Those observations sit outside the frozen HTTP scores. No result here establishes that every upstream test or dependency audit passed.

## Third blind round

| Service | Relevant | Version 4 hits / selected | Third candidate hits / selected | Lost | Documented paths found |
|---|---:|---:|---:|---:|---:|
| Notice delivery with Django Post Office 3.13.0 | 7 | 5/12 | 5/6 | 2 | 7/7 |
| Runner pools with Waitress 3.0.2 | 9 | 5/9 | 7/9 | 0 | 5/5 |
| Total | 16 | 10/21 | 12/15 | 2 | 12/12 |

Precision rose from 47.6% to 80.0% and recall from 62.5% to 75.0%. The third candidate reached every documented dependency but dropped both existing queue checks on notice delivery. It also missed both on runner pools, where version 4 had missed them too. Discovering a file and recognizing the behavior it implements are separate problems.

The release candidate checks for a queued state or durable job table alongside an operation such as dispatch or lease. Requiring a consuming operation prevented unrelated prose and infrastructure code from adding eight suggestions during development. On the familiar pair it surfaced 16 relevant checks among 19 suggestions. It recovered 101 of 101 labeled positives across twelve calibration tasks, with 21 extra suggestions. This score includes tasks used to develop the selector and cannot estimate unseen recall.

| Application | Global discoveries | Assisted discoveries | Global implicit | Assisted implicit | Global critical | Assisted critical |
|---|---:|---:|---:|---:|---:|---:|
| Notice delivery | 28/37 | 27/37 | 25/34 | 24/34 | 14/16 | 13/16 |
| Runner pools | 31/39 | 37/39 | 24/31 | 29/31 | 7/9 | 8/9 |
| Total | 59/76 | 64/76 | 49/65 | 53/65 | 21/25 | 21/25 |

Global instructions identified one more critical requirement on notice delivery. The assisted builder identified one more on runner pools. Both arms passed 76 requirements and 22 controls with no failure points, unsupported claims (0/32 and 0/48), uncertain claims or false alarms across twenty categories. The originals failed every target and preserved all controls. Twelve deployments used 24 distinct containers and agreed across repetitions.

## Release round

| Service | Relevant | Version 4 hits / selected | Version 5 hits / selected | Lost | Documented paths found |
|---|---:|---:|---:|---:|---:|
| Split remittances with FastAPI and Fava 1.31 | 7 | 7/24 | 7/14 | 0 | 7/7 |
| Archive transfers with Gunicorn 27.0.1 | 7 | 5/16 | 7/9 | 0 | 4/5 |
| Total | 14 | 12/40 | 14/23 | 0 | 11/12 |

Precision rose from 30.0% to 60.9%. Recall rose from 85.7% to 100%. Irrelevant suggestions fell from 28 to 9. The largest improvement was on the archive service. The graph missed a first-run dependency on a JSON seed file. On remittances, seven of fourteen suggestions were irrelevant, including rounding of integral amounts, queue semantics for synchronous work, and HTTP checks from surrounding services. The archive service received unnecessary migration and command-exit suggestions.

The container engine became unavailable during fixture preparation. We discarded interrupted attempts and evaluated the sealed applications on fresh volumes after recovery.

| Application | Global discoveries | Assisted discoveries | Global implicit | Assisted implicit | Global critical | Assisted critical |
|---|---:|---:|---:|---:|---:|---:|
| Remittances | 27/45 | 41/45 | 25/43 | 39/43 | 7/8 | 8/8 |
| Archive | 28/41 | 35/41 | 26/38 | 33/38 | 5/7 | 6/7 |
| Total | 55/86 | 76/86 | 51/81 | 72/81 | 12/15 | 14/15 |

Pre-edit discovery increased from 64.0% to 88.4%. All 21 additional discoveries were implicit. Assisted builders still missed ten requirements before editing, including one critical requirement. They wrote 51 claims compared with 28 for the global builders. The difference may reflect reporting detail as well as improved discovery. Independent graders found no unsupported or uncertain claims in either arm and no false alarms across 18 categories.

The frozen archive rubric and both baseline runs showed 41 failures, one more than the author's summary. We used the sealed rubric. The two originals failed all 86 targets and passed all controls. Both builder arms passed all 86 requirements and 22 controls with zero failure points. Twelve deployments used 36 distinct container instances. All repetitions agreed.

## Interpretation and evidence

These results establish a selection improvement on this pair and better documented discovery. They do not establish a deployment advantage. Across the four rounds every implementation passed its defined deployment suite. The nine pairs used different skill revisions. Their delivery results cannot be treated as nine independent tests of the release. Tasks were Python-based and synthetic integrations were added. Authors supplied labels and judges, builders operated in separate directories with instruction-based blinding, and report graders saw pseudonyms. This design cannot exclude author bias or infer a population effect. The threshold is an engineering acceptance target, not a statistical significance test.

[Machine-readable results](impact-results.json) follow the table order within each round. The old and new arrays list every suggestion. Compare each with the truth array to reproduce the ratios. The seal hashes the manifest of frozen inputs and the proof digests identify private deployment records. Local fixtures, task text, judges, global instructions and raw submissions are excluded from the public data. Public data alone support recomputing metrics, not independently replaying the private tasks. For a portable regression suite run `python -B benchmark/test_impact.py`.
