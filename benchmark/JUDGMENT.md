# Design judgment after deployment

The skill met the frozen per-application criterion. Each product gained one easy completion in six attempts. The first round tied and the repeat supplied the difference. The result is sensitive to a single rating per product. It does not show that every interface improved.

| Outcome | Standing instructions | With skill |
| --- | ---: | ---: |
| Easy successes, theatre | 3/6 | 4/6 |
| Easy successes, workshop | 3/6 | 4/6 |
| Easy successes, first round | 4/6 | 4/6 |
| Easy successes, repeat | 2/6 | 4/6 |
| Correct after reload | 12/12 | 12/12 |
| State assertions | 100/100 | 100/100 |
| Keyboard successes | 4/4 | 4/4 |
| False completions | 0 | 0 |
| Failed runner actions | 0 | 0 |
| Automated accessibility scans with findings | 0/36 | 0/36 |
| Mean operator ease out of seven | 5.50 | 5.83 |
| Actions, theatre | 53 | 65 |
| Actions, workshop | 68 | 58 |
| Total actions | 121 | 123 |

The assisted theatre made the mobile comparison easier but imposed more keyboard work. One operator accidentally reset filters and another had to tab back through a previous control after a change. The assisted workshop saved ten actions overall. Both workshop builds earned only 5/7 on every mobile attempt. Every goal passed at the release floor of 5. At a more demanding threshold of 7, the assisted group had two easy successes and the control group had none. These supplementary cutoffs illustrate sensitivity and do not replace the primary endpoint.

## Independent visual review

Two additional reviewers saw only the entry screenshots at 1280 and 320 pixels with the comparison order reversed for the second reviewer. Their assessments were supplementary and could not change the score. Both preferred the assisted theatre at both sizes. Aligned comparisons and the identity of the blocking booking were visible together. Both found its details link easy to overlook.

Both preferred the control workshop on desktop because repair limits, eligible parts and exchange buttons were visible together. Both preferred the assisted workshop on mobile for its readable rows, distinguishing details and clear next step. They also noticed a minimum-capacity label wrapping poorly. Across both builds, operators still had to open individual repairs to compare reserved battery capacities.

The [entry probe](judgment-reflow.json) found no horizontal document overflow or obscured focus centers at either width. One control in the desktop workshop control build measured under 24 pixels on one axis. This size heuristic alone cannot determine conformance.

## Design and measurement

Two independent authors made new assignments. A theatre planner had 36 offers with overlapping locations, services and capacity limits. A refurbishment workshop had 12 jobs and 30 batteries with compatibility, availability, price, condition and urgency constraints. The authors withheld three distinct tasks per application and ran 27 oracle tests including near misses and unintended changes. See [the frozen rules](judgment-protocol.md).

Each of four independent builders received a brief, data contract, local browser launcher, the same standing engineering instructions and up to 42 builder calls. We explicitly disabled readiness activation for controls. Assisted builders used the packaged skill. The trial measured this whole workflow, including additional independent practice, rather than isolating a single instruction. Implementation choices and builder variation could also explain differences.

We froze the comparison before implementing the revision (SHA-256 `257f258fd827bff2d0fda6f942d751b250f795eff52d12331879deb256dc1893`). The subsequent 56-file manifest covering the assignments, judges, browser host, study materials, scoring inputs and packaged treatment was `5f45113144cc37462a868d8f1646491fd6da660142f4aa846c2134292b614f3f`. Source hashes, deployment identities, session nonces and task bindings were checked before aggregation. Scoring excluded practice. No edits or manual corrections were made to submitted applications.

Each submitted build ran in two fresh Docker containers on private loopback ports. Each of eight independent operators saw one build, received a goal without instructions about the route and used rendered Chromium screenshots and an accessibility tree. The pointer, keyboard and emulated touch tasks used fresh browser contexts in fixed order. An operator could learn across tasks. Action ceilings were 16, 38 and 16 respectively, down from 24, 55 and 24 in the [previous trial](USABILITY.md). A typed field counts as one action. Targeting by name can scroll a control into view. Interaction errors count failed runner actions. A wrong but accepted click or a detour may appear only in the notes and action count.

A successful attempt required a completion claim and all hidden checks on reloaded browser storage, including preservation of nearby records. An easy success also required zero interaction errors and ease of at least 6 out of 7. We chose that threshold to distinguish a straightforward path from a completed but difficult one. The web release gate separately uses a floor of 5. These are operational cutoffs, not validated human thresholds.

## What happened before submission

The workshop's first practice operator tried to complete work before confirming a part exchange. The release check blocked that interaction error. The builder clarified the exchange wording. A fresh operator repeated the three goals without an error. The theatre operator noticed a mobile accessible name that joined two numbers. The builder separated the values and clarified keyboard guidance, then repeated the study with a new operator. The first theatre practice host disconnected before any user action. The replacement used the same artifact. Assisted builders reported 34 and 31 calls for workshop and theatre respectively. Four additional practice operators made 12 attempts. Their tasks were builder-selected and sometimes involved similar records to the hidden goals.

## Limits

A local single-user deployment with browser storage cannot measure distributed operation or real production traffic. The study used independent agents with instruction-based isolation on shared equipment. It did not recruit customers or test physical phones or screen readers. A clean automated scan cannot establish accessibility. Two operators per build provide repeat observations on the same six goals. They do not replicate the build process. The sample is too small to establish general superiority or a causal estimate.

Inspect [each attempt](judgment-results.csv) and [operator observations, decisions and checks](judgment-sessions.json). Run `python -B benchmark/judgment.py` to replay the comparison from those records. Private test applications, station configuration and raw captures are outside this repository. The replay checks the recorded results and does not rerun the browser sessions.
