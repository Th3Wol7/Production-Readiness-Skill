# Visible decisions and unintended changes

The skill met the frozen comparison criterion on 16 of 16 attempts, compared with 13 of 16 under standing instructions. The difference came entirely from campsite reservations. Both print applications achieved the maximum score, so the stricter requirement to win on both products was missed.

| Measure | Global instructions | With skill |
| --- | ---: | ---: |
| Successful visible comparisons, print | 8/8 | 8/8 |
| Successful visible comparisons, campsite | 5/8 | 8/8 |
| First round | 7/8 | 8/8 |
| Repeat | 6/8 | 8/8 |
| Correct runner-up margins | 16/16 | 16/16 |
| Correct completed tasks after reload | 16/16 | 16/16 |
| State assertions passed | 128/128 | 128/128 |
| Intended saves | 18 | 16 |
| Observed changes during intended saves | 18 | 16 |
| Changes outside intended saves | 0 | 0 |
| Keyboard actions | 178 | 148 |
| Tab and Shift+Tab presses | 132 | 94 |
| All actions | 241 | 202 |
| Mean operator ease out of seven | 5.69 | 6.38 |
| Accessibility samples with findings | 0/64 | 0/64 |

The assisted printer combined booking and handoff in one save. The control required two. The assisted River Songs task took 22 keyboard actions twice against 19 twice in the control. Several hidden paths exceeded the default practice allowance of eight Tabs. The scored deployments are experimental submissions, not release approvals. In the campsite app, a price summary still included the pitch the customer had rejected. Both assisted operators compared the other rows manually. One control operator reported scrolling changed a draft budget. No corresponding stored change was detected.

### Separate screenshot check

Four independent reviewers each examined eight anonymous decision captures, one build per product. They credited 16/16 assisted frames and 12/16 control frames. Two control phone captures lacked the pitches, and a footer covered a price and distance on desktop. In the fourth disputed frame the reviewer saw the tied print values but could not verify their rank because another candidate was clipped. This stricter interpretation disagreed with the operator. We retained all primary scores. Each capture had one reviewer. No inter-rater agreement was measured.

### Did the observer detect an actual defect?

The new trial had no unexpected stored changes in either arm. It cannot show a lower incident rate. Separately, we redeployed the [prior tutoring defect](CHOICES.md) and its disposable corrected copy. In six fresh sessions the observer saw one change on Enter for each of three original tutor profiles and none on the three corrected profiles. The release verifier rejected the former and accepted the latter. The browser regression also introduces and reverses a write during focus, demonstrating why final-state equality alone is insufficient. See [the browser test](test_operator.cjs) and [receipt checks](test_usability.py).

## Method

Independent authors created two new applications with three linked record types each. The print studio had 95 orders, 25 stock lots and 25 press shifts. Operators chose eligible editions using projected balances, holds and competing reservations. The campsite had 162 records covering parties, pitches and sites. Operators compared whole-stay prices, capacity, power and walking distance. Similar names, ties and a rejected first choice were intentional. The authors independently checked eight rankings, eight numeric margins and 32 state scenarios.

The [rules](effects-protocol.md) were fixed before implementation with SHA-256 `f1f502eea5cd8da7340103852de4d83e18dc1bada686a8b5fb05224cd32bdcf7`. A manifest covering 58 inputs, including the packaged skill, author materials, judges, operator guide and runtime, was frozen before builders started. Its SHA-256 was `68b57d224be619622e5e909939c13261de6ed14fd685b3650a45fd85528dc674`. Each pair received the same product brief, initial data, environment and global engineering instructions. Readiness activation differed. Four independent builders were blinded to the withheld tasks, precise scoring rules and competing submissions.

### Cost and practice

Control builders reported 14 print and 13 campsite calls out of a maximum of 52 each. Assisted builders reported about 38 and 32 respectively. Four extra practice operators performed 12 attempts for the assisted builds. Practice tasks were builder-selected and sometimes resembled the withheld decisions. None contributed to the score. Extra development work is part of the treatment. This study cannot separate its effect from skill guidance, operator behavior or variation among builders.

In print practice an operator expected a booking to save but only opened a draft. The intended action showed zero changes, and the outcome judge confirmed a missing booking. The builder clarified draft and save behavior. A fresh operator completed all three goals. The first campsite operator took 17 Tabs against a frozen allowance of 10. The builder added direct keyboard navigation. The repeat took nine Tabs. Both final practice studies passed the stored outcome and action checks. No submitted benchmark application was edited after handover.

### What counts

Each submitted build ran in two separate local Docker containers with random loopback ports. Each of eight independent operators used one build only. Four hidden tasks used fresh contexts in the same order, keyboard, pointer, narrow touch and keyboard. Budgets were 30, 14, 14 and 30 actions. A continuous typed field counts as one action. Operators could learn across goals. They used the rendered screenshot, focus information and browser accessibility tree. Name-based targeting can scroll a control into view. Trial isolation relied on instructions and separate folders on shared equipment.

Before the first intended write, the operator recorded how they compared the options, the decisive facts and an integer margin over the next valid candidate. A tie requires zero. The host captured the viewport at that point. An independent judge checked the numeric answer and the reloaded state, including preservation of neighboring records. A task required a claim of completion and all passing state checks. The primary endpoint also required an exact margin, a report that both options and relevant values fit the current viewport, and no change outside declared save actions. Visual reports are subjective. The accessibility tree can reveal information beyond the screenshot.

### Side effects and limits

An independent same-origin page counted storage changes while each task ran, including reload. Each operator marked expected commits before acting. A change outside those inputs counted as unexpected. This captures changes even when they are reversed before the session ends. It does not cover initial load, unsaved UI values, other stores, identical rewrites or activity after observation ends. A delayed change may be attributed to the wrong input. A commit marker does not establish which fields a user intended to change. A separate judge checked final records. For server applications supply an authoritative projection with a write history and validate downstream effects.

The operators were agents. This test used Chromium and touch emulation, with no physical phones, external integrations, human participants or screen readers. A clean accessibility sample does not establish conformance. The two rounds repeat the same builds and eight goals. This does not estimate population-wide effects.

Run `python -B benchmark/effects.py` to recalculate the scores from [operator records](effects-sessions.json). Review [individual attempts](effects-results.csv) for budgets, answers, observations and outcomes. The replay checks recorded evidence. It does not recreate private deployments.
