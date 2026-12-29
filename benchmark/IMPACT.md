# Dependency tracing and deployment trials

## What the scores measure

We compared two different things.

* **Selection** compares version 4 and its successor on identical initial checkouts and change requests. Each application author independently classified all 38 rule IDs before seeing either output. Precision counts relevant suggestions divided by all suggestions. Recall counts relevant suggestions divided by all relevant rules. A loss means a previously selected relevant rule disappeared for that same task. The target was a pooled precision gain of at least 15 percentage points with no lower recall and zero losses.
* **Delivery** compares fresh builders using personal global engineering instructions alone or the same instructions with readiness enabled. Both arms received identical source, task, deployment helper and a 28-call ceiling. Version 4 was not a third builder arm. Each pair represents one implementation per arm. A second deployment checks repeatability of the resulting code.

Task authors supplied upstream-based applications with synthetic first-party integrations, hidden HTTP judges, working controls, implicit requirements, severity and eight potential false alarms per task. Scores use the original frozen submissions without repairs. Each run built a Linux image and started a loopback HTTP service on a fresh volume. Each judge replaced the container and exercised the service with the same volume. This tests local deployment and persistence. It does not establish public hosting, live provider reliability, operational security or sustained capacity.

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
