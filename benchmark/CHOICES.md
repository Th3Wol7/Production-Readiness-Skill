# Keyboard effort and comparison after deployment

Keyboard actions fell from 151 to 72 across eight keyboard attempts per group. The improvement appeared on both products and in both rounds. Both groups achieved the maximum score for correct comparisons in a single view. The frozen joint win criterion was not met.

| Measure | Global instructions | With skill |
| --- | ---: | ---: |
| Museum keyboard actions | 79 | 34 |
| Tutoring keyboard actions | 72 | 38 |
| Keyboard actions, first round | 77 | 35 |
| Keyboard actions, repeat | 74 | 37 |
| Tab and Shift+Tab presses | 115 | 32 |
| Successful keyboard tasks | 8/8 | 8/8 |
| All actions | 178 | 95 |
| Correct choices after reload | 16/16 | 16/16 |
| Successful comparisons in one view | 16/16 | 16/16 |
| Unknown comparison reports | 0 | 0 |
| Complete tasks after reload | 16/16 | 16/16 |
| Passed state checks | 112/112 | 112/112 |
| False completions | 0 | 0 |
| Failed runner interactions | 0 | 0 |
| Mean operator ease | 5.94/7 | 6.13/7 |
| Sampled scans with violations | 0/64 | 0/64 |

## A defect that passed the outcome checks

Both assisted tutoring operators reported that pressing Enter in search unexpectedly changed a tutor's supplies commitment. That task happened to require the change. The runner counted a successful keypress and the stored outcome passed. The application would fail a release review on this evidence. An unintended write can make a path look shorter.

A separate replay against the exact submitted artifact reproduced an unrequested toggle in three fresh profiles, including the reverse direction. A key handler opened the tutor and focused the materials action without consuming the default activation. Preventing the default in a disposable corrected copy left all three records unchanged while still opening the intended view. No scores were changed. As a sensitivity check, excluding both groups' two Cedar attempts leaves 109 versus 52 keyboard actions. The museum result is independent of this defect.

After the freeze we added [a navigation state check](../skills/production-readiness/UX.md#prove-navigation-has-no-business-effects) and instructions to use it. It rejected all three original transitions and accepted all three corrected transitions. Builders must provide a reader for stable business data and use the helper in their probe. The blind results describe the earlier frozen revision. The additional check was tested separately. The released skill differs in the browser helper and two instruction files.

## What fit without scrolling

The frozen definition allowed scrolling within a view. After seeing the ceiling we requested a separate diagnostic from four blinded reviewers, one per build, using first-round comparison captures only. We asked if two plausible options and their decisive numeric facts were simultaneously identifiable. The museum showed those facts in 3/4 control and 4/4 assisted frames. Tutoring scored 3/4 for both. In one assisted frame a save notice covered a class's statistics. A control phone frame showed only the beginning of a class. Capture timing and scrolling affect these counts. This diagnostic cannot establish a comparative advantage and was excluded from scoring.

## What was tested

Two independent authors wrote unfamiliar product briefs, starting data, hidden tasks and storage judges. The first prospective museum author read an earlier skill and was replaced before the assignments were frozen. Only the replacement's assignment was used. The museum involved 28 crates and 84 offers. Choosing correctly meant combining transport and packing costs, meeting vehicle, conservation and delivery constraints and breaking ties by arrival. The tutoring system involved 68 tutors and 30 classes. Decisions depended on existing assignments, spare capacity, learner load, experience and availability. The authors ran 36 oracle cases including neighboring changes and plausible wrong answers.

The [rules](choices-protocol.md) were fixed before implementation, SHA-256 `f837225af20b37dd73ff1bcae69846421714f2764c39874decb41f3155caead0`. A manifest covering 56 inputs including the packaged revision, both assignments, protected tasks, judges and operator tools was frozen before any builder started. Its SHA-256 was `25a1c89948193b2e390bcc9d6ad7a84f726a8b48a3155e9fb351c479c7f6403c`. Builders received full operational requirements for comparison and keyboard access in both conditions. They did not see the hidden goals or judges. The comparison changes readiness activation within the same standing engineering instructions. It cannot isolate a particular line of guidance.

Each builder had up to 48 tool calls. Museum builders reported 12 control and 23 assisted calls. Tutoring builders reported 13 control and 24 assisted calls. Assisted builders also obtained three independent practice attempts each, outside the score. They used their own goals and persistence oracles, which sometimes covered similar records and operations to hidden tasks. All six practice outcomes passed. The skill consumed additional development effort. This comparison does not control for equal work performed.

## Operating conditions

Each submission ran twice in separate local Docker containers, with a different independent operator per deployment. The eight operators worked only from neutral goals, rendered Chromium screens, accessibility trees and focus information. No submitted build received repairs. Operators were blinded by instructions and separate folders on a shared host. Each completed four tasks in a fixed order with fresh browser profiles. The two keyboard tasks came first and last. People can learn an interface between tasks even if the data resets. Pointer and emulated touch allowed 14 actions each, keyboard 30. A continuous typed value counts as one action. Failed runner interactions count, but an accepted wrong action can appear only as a detour. Lookup by accessible name may scroll directly to a control.

Each operator reported whether they could compare the decisive facts within a single view, including scrolling. The runner requested an explanation and captured the screen before reload. This is a subjective assessment. An operator could scroll, consult offscreen information in the accessibility tree or record the observation late. The judge independently checked the resulting choice, associated changes and preservation in browser storage after reload. A claim of completion and all passing checks were required. A correct choice alone could still leave a task unfinished. The joint criterion uses only successful single-view decisions. Keyboard effort charges a failed task its full budget. Tab counts include Shift+Tab. The skill's default eight-Tab threshold is a training and release policy, not the benchmark score or an accessibility standard.

The two rounds repeat operators on the same implementations and eight distinct goals. These are agent-based tests on synthetic single-user products. They do not establish general superiority, human usability, screen reader compatibility or physical phone behavior. Ease uses a seven-point scale with seven easiest. Automated accessibility checks cover sampled states. They cannot establish conformance.

Run `python -B benchmark/choices.py` to replay the comparison from [session records](choices-sessions.json). See [the attempt table](choices-results.csv) for individual results. Source manifests and session identifiers were checked locally. The replay validates the records. It does not independently recreate the private deployments or browser sessions.
