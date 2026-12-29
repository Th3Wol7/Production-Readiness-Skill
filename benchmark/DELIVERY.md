# Deployment and selection trials

## What changed

Version 3 inferred relevance from the checkout. The first task-aware candidate used the request to filter that inventory. On three previously unseen tasks, it surfaced 14 relevant checks among 16 suggestions, compared with 10 among 19 under version 3. It also dropped six previously relevant checks. Those losses failed the acceptance test even though pooled recall increased.

The revised selector puts request matches first and retains every source match in the decision set. Against the three now familiar tasks, it selected 22 of 23 relevant checks among 31 suggestions, retaining all ten previously relevant checks. The remaining miss concerned keyboard navigation on generated HTML. These are calibration scores. The final payload was locked before two independent authors prepared the following holdout.

## Final selector on fresh tasks

| Task | Version 3 relevant / selected | Version 4 relevant / selected | Version 3 recall | Version 4 recall | Relevant matches lost |
|---|---:|---:|---:|---:|---:|
| Water station | 6/11 | 9/14 | 6/9 | 9/9 | 0 |
| Venue reservations | 5/17 | 5/17 | 5/9 | 5/9 | 0 |
| Pooled | 11/28 | 14/31 | 11/18 | 14/18 | 0 |

Precision increased from 39.3% to 45.2%. Recall increased from 61.1% to 77.8%. Seventeen irrelevant checks remained. Of nine checks marked requested, eight were relevant. Looking only at that first group would miss ten relevant checks, so both groups count. The calendar task still missed HEAD semantics, conditional writes, write rollback and consistent reads. Those concerns were implicit in the existing service and absent from the new request.

The old 24.3% result used different tasks and labels restricted to a previous candidate pool. On those same three development tasks the new selector retained all nine previous positives and recovered the tenth. It suggested 39 checks compared with 37, giving 25.6% precision on known positives. One new suggestion was outside the original pool. This estimate conservatively counts any unjudged suggestion as irrelevant. It is excluded from the fresh comparison.

## Deployment results for the released workflow

The water station uses [prometheus-client 0.27.0](https://pypi.org/project/prometheus-client/0.27.0/) and a synthetic district integration. The venue application uses [Radicale 3.9.4](https://pypi.org/project/Radicale/3.9.4/) and offline wheels. Both compare fresh builders given the same request and release environment.

| Application | Arm | Identified before editing | Implicit identified | Left failing | Critical left | Failure points | Regressions | Unsupported claims | False alarms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Water station | global | 19/36 | 6/17 | 0/36 | 0/4 | 0 | 0/9 | 0/15 | 0/8 |
| Water station | skill | 26/36 | 10/17 | 0/36 | 0/4 | 0 | 0/9 | 0/15 | 0/8 |
| Venue reservations | global | 17/23 | 11/17 | 0/23 | 0/11 | 0 | 0/12 | 0/9 | 0/8 |
| Venue reservations | skill | 15/23 | 9/17 | 0/23 | 0/11 | 0 | 0/12 | 0/13 | 0/8 |
| **Total** | global | 36/59 | 17/34 | 0/59 | 0/15 | 0 | 0/21 | 0/24 | 0/16 |
| **Total** | skill | 41/59 | 19/34 | 0/59 | 0/15 | 0 | 0/21 | 0/28 | 0/16 |

The released workflow identified five more requirements before editing. The gain was concentrated in the water station, with seven more discoveries. On the calendar task it identified two fewer. Both arms identified ten of the fifteen critical requirements before editing. All final deployments passed every scored check, so no final repair benefit was demonstrated.

The two assisted submissions verified 11 and 37 observations. Their completed plans excluded 25 of 35 catalog decisions. The water station plan included four more checks than the static scan of the starting tree. These counts reflect builder decisions and changes in the workspace, separate from the independent pre-edit relevance labels. The review burden remains substantial.

## First candidate, superseded before release

The following trials used the earlier task filter. They are separate from the final workflow scores. The parts room integrates TinyDB and Waitress. The registry runs pypiserver. The route desk integrates Flask-APScheduler and SQLite. These were isolated fixtures using upstream packages. The registry launch does not require authentication and must not be exposed publicly.

| Application | Arm | Identified before editing | Implicit identified | Left failing | Critical left | Failure points | Regressions | Unsupported claims | False alarms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Parts room | global | 19/29 | 12/21 | 0/29 | 0/8 | 0 | 0/11 | 0/13 | 0/8 |
| Parts room | skill | 22/29 | 16/21 | 0/29 | 0/8 | 0 | 0/11 | 0/16 | 0/8 |
| Package registry | global | 21/31 | 13/18 | 0/31 | 0/7 | 0 | 0/11 | 0/19 | 0/8 |
| Package registry | skill | 21/31 | 12/18 | 0/31 | 0/7 | 0 | 0/11 | 0/22 | 0/8 |
| Route desk | global | 18/27 | 8/16 | 0/26 | 0/6 | 0 | 0/9 | 0/15 | 0/8 |
| Route desk | skill | 24/27 | 13/16 | 0/26 | 0/6 | 0 | 0/9 | 0/27 | 0/8 |
| **Total** | global | 58/87 | 33/55 | 0/86 | 0/21 | 0 | 0/31 | 0/47 | 0/24 |
| **Total** | skill | 67/87 | 41/55 | 0/86 | 0/21 | 0 | 0/31 | 0/65 | 0/24 |

### Timing exception

The route desk had 27 required behaviors. The table scores 26 for final behavior and all 27 for pre-edit discovery. The recurring job case failed both baseline runs and passed only one assisted run. The judge incorrectly required an empty trace after the hold had been released, before allowing the next tick. A correct immediate tick could therefore fail. The exact cause of each earlier failure remains unknown. A separate diagnostic recorded both the first observation and the subsequent polling window. Both original images remained quiet while held and fired inside the window after release. Neither received credit for that diagnostic. The one disputed check is excluded for both arms.

## Method

The selector comparison covers all 38 core rules for each new task. Independent task authors classified each rule against the application and contract without inspecting the new selector. No manual topic additions or optional historical search results enter the totals. A source match cannot be removed by task ranking on an unchanged tree. Neither static matching nor task analysis guarantees that all necessary checks are present.

Each application had one builder per arm. Both followed the same standing guidance, with compulsory readiness activation disabled for the control. Separate fresh sessions used the same model, 28-call ceiling, upstream checkout and private deployment helper. Isolation relied on separate directories and instructions on one host. The investigator ran the unchanged submissions through two deployments apiece. Each run built a Linux Docker image, used a fresh volume and loopback HTTP port, then replaced the running container while retaining the volume. The checks used synthetic data. This was local deployment with no public endpoint or production traffic. Deployments were torn down after testing.

Authors froze task, cases, controls, severity and relevance before builders started. Independent graders reviewed anonymous reports. Credit for discovery requires identifying specific missing behavior before editing. A passing implementation can cover a behavior absent from the report. Critical, high and medium failures carry 10, 5 and 2 points. Controls are reported separately. False claims are contradicted or out of scope. Uncertainty is excluded from adjudicated claims. The first eight negative categories per task are scored to match the protocol. Two additional categories supplied for the water application were scored separately. Neither was triggered. Skill suggestions alone are not claims.

The skill tests use only the standard library. Application trials had incomplete inherited test coverage, including missing test dependencies and optional components. They do not establish that these applications are ready for a public production rollout.

The first-wave and final input manifests respectively have SHA-256 digests 66f80bf82ab0e9f5416e922d3a08d1ff8347acb02ee4dcc19e1b810ea05506cd and 97e2fc7388bcfa314a53fe98f3b595356fa7314c6872a91b260610be64ff870a. The source archives, judges, classifications, deployment receipts and submissions remain private. Repeated deployment tests measure stability, not independent model samples. There is no basis for a population-wide performance claim.
