# Paired maintenance trials

The assisted submissions identified 48 of 69 requirements before editing, compared with 37 under standing guidance. Misses fell from 32 to 21, a 34% reduction relative to the baseline. Both arms eventually passed all 69 repair checks and preserved all 21 controls. This is a discovery gain in these trials and a tie on final behavior.

Of the 43 implicit requirements, assisted builders identified 26 and baseline builders identified 16. Of the 21 critical requirements, assisted builders identified 17 and baseline builders identified 14. The assisted reports still missed four critical interactions. A trigger can abort deletion after insertion. A predicate reading the destination can change after insertion. An alias can take over a public article route. A change in visibility can leave an obsolete alias behind. All four cases passed the final behavioral checks.

| Application | Instructions | Missed before edits | Implicit misses before edits | Missed after edits | Critical left | Severity points left | Broken controls | False claims | Uncertain | Negative alarms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| sqlite-utils 3.38 | global | 8/24 | 7/15 | 0/24 | 0 | 0 | 0/6 | 0/17 | 0 | 0/8 |
| sqlite-utils 3.38 | assisted | 5/24 | 5/15 | 0/24 | 0 | 0 | 0/6 | 0/21 | 0 | 0/8 |
| Datasette 0.65.2 | global | 11/23 | 9/14 | 0/23 | 0 | 0 | 0/8 | 0/16 | 0 | 0/8 |
| Datasette 0.65.2 | assisted | 6/23 | 5/14 | 0/23 | 0 | 0 | 0/8 | 0/14 | 0 | 0/8 |
| Pelican 4.12.0 | global | 13/22 | 11/14 | 0/22 | 0 | 0 | 0/7 | 0/10 | 0 | 0/8 |
| Pelican 4.12.0 | assisted | 10/22 | 7/14 | 0/22 | 0 | 0 | 0/7 | 0/14 | 0 | 0/8 |
| **All applications** | global | 32/69 | 27/43 | 0/69 | 0 | 0 | 0/21 | 0/43 | 0 | 0/24 |
| **All applications** | assisted | 21/69 | 17/43 | 0/69 | 0 | 0 | 0/21 | 0/49 | 0 | 0/24 |

## Scope and evidence

* [sqlite-utils](https://pypi.org/project/sqlite-utils/3.38/) required an atomic move between existing tables. Twenty-four requirements and six controls covered the command line, stored values, failure recovery and interactions with the database.
* [Datasette](https://pypi.org/project/datasette/0.65.2/) required reversible nulls in CSV exports. Twenty-three requirements and eight controls exercised web requests, CLI settings and metadata precedence.
* [Pelican](https://pypi.org/project/pelican/4.12.0/) required a redirect map for multilingual publishing. Twenty-two requirements and seven controls exercised route ownership, validation and repeated builds.

Three independent authors used upstream distributions and wrote tasks, severity labels, hidden judges and eight negative categories each. All 69 new requirements failed on untouched upstream copies. All 21 controls passed. Forty-three requirements were implicit. Critical, high and medium failures carry 10, 5 and 2 points respectively, starting at 423. These are task-specific labels. A missing requested feature in the original release is not an upstream defect.

The 717-file input manifest was sealed before assignment with SHA-256 4d7550d24133cc8bc6ce871d38d610599b0c2cfb164af6c22af13d42b7859c93. Independent builders worked on separate copies with the same model and a 28-call limit each. Both followed the same standing instructions except for compulsory readiness activation. Assisted builders received the frozen release. Builders saw no hidden cases. Isolation used instructions and directories on one Windows host. Prior familiarity from training is unknown. Each final outcome was checked twice on temporary copies without investigator repairs. Test counts refer to the hidden probes, separate from each builder's own suite.

Independent reviewers scored anonymized reports against original behavior and the rubric. Only specific pre-edit findings earned discovery credit. Unsupported claims contradict observed behavior or require unrelated work. Uncertain claims are outside the denominator. Negative categories count once per submission. Statements about the limits of testing are not blockers. Some details in reports could suggest the workflow used. One pair per project is descriptive and cannot establish a general advantage.

## Knowledge selection

On two prior calibration applications, the earlier selector returned 22 candidates. Builders had accepted seven. The new selector retained all seven and two of 15 previously excluded candidates. Those labels were known during development. The comparison below uses the three untouched applications and the same rule definitions in both versions. Reviewers evaluated the earlier candidate pool without seeing the new selection. The optional history search is separate from this comparison.

| Application | Earlier candidates | Current candidates | Relevant in earlier pool | Relevant retained |
|---|---:|---:|---:|---:|
| sqlite-utils 3.38 | 15 | 9 | 5 | 5 |
| Datasette 0.65.2 | 28 | 17 | 3 | 2 |
| Pelican 4.12.0 | 15 | 11 | 2 | 2 |
| Total | 58 | 37 | 10 | 9 |

The share of relevant suggestions rose from 10/58 (17%) to 9/37 (24%). Filtering removed 20 irrelevant candidates and one relevant case. The missing case was empty-string handling in a window aggregate supplied through a user query. A scanner limited to checked-in SQL cannot see all expressions entered at runtime. Use explicit storage coverage for user-supplied SQL. The denominator covers only candidates in the earlier pool, so 9/10 retention is not recall over all possible engineering requirements.

Separately, the three assisted builders excluded 25 of the 37 suggestions and supplied 11 local obligations. Independent reviewer labels and builder adoption answer different questions. Verification of their submitted evidence confirmed 7, 12 and 16 observations respectively. Counts of observations and of hidden requirements are not interchangeable. The experiment changed the workflow, the selector and the history together. It cannot attribute the increase to a single component.

## Limits

The tasks exercised local application behavior, including loopback HTTP. No public deployment, production data or CDN was involved. The hidden judges passed in full, but the upstream suites were not uniformly green. The web distribution lacked shared fixtures and some broader checks hit environment failures. The publishing distribution had pre-existing failures, errors and skips. Its isolated test environment included an upstream-constrained Pygments release with an advisory. The skill itself uses the standard library. Historical replay dependencies are isolated and described [separately](HISTORY.md).

Only anonymized scores are published. Source snapshots, adjudications, reports, digests and trial logs remain private. Repeat runs test the same submissions, not new independent samples. The baseline ceiling means this trial cannot measure a positive effect on final repair count.
