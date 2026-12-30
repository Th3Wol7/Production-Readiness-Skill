# Independent usability evaluation

The skill did not outperform the standing instructions. Both groups completed every hidden task, with identical mean ease and no detected accessibility violations. The assisted builds took four more actions overall. A ceiling on completion limited what this trial could distinguish.

| Observed result | Standing instructions | With skill |
| --- | ---: | ---: |
| Primary completion | 6/6 | 6/6 |
| Repeat completion | 6/6 | 6/6 |
| Persisted state assertions | 100/100 | 100/100 |
| Keyboard completion | 4/4 | 4/4 |
| Narrow touch mode completion | 4/4 | 4/4 |
| Pointer completion | 4/4 | 4/4 |
| Actions, primary + repeat | 49 + 54 | 53 + 54 |
| Failed interactions | 0 | 1 |
| False completions | 0 | 0 |
| Mean operator ease out of 7 | 6.08 | 6.08 |
| Automated scans with findings | 0/36 | 0/36 |

## What completion concealed

Both operators reversed a rental extra in 19 keyboard actions with the skill. The other build took 21 and 26. Pickup changes went the other way, taking 16 actions with the skill and 13 without it in both rounds. Inspect where focus lands when a choice opens, especially when the first control is Close.

The narrow rental extension took four actions twice under the standing instructions and six and seven with the skill. One operator had to recover from a failed tap. A below-fold save action and the date control made this flow harder to discover. Some operators could not confirm all bag contents after reload even though the saved data passed every check. Visible confirmation deserves separate evaluation from storage accuracy.

A [supplemental entry-screen probe](usability-reflow.json) at 320 and 1280 pixels found no document overflow, controls smaller than 24 pixels in either dimension among measured targets, or obstructed focus centers. We corrected the probe to keep traversing native date subfields that share a focus target. These checks cover entry screens only and were outside the frozen score.

## What the operators did

Two independent authors designed previously unseen products and held back the tasks and outcome tests. A rental desk had 22 bookings and 14 units. Operators had to select an alternative that was available for the entire booking, reverse one of two extras on the correct rental and extend the taller of two screens. A community packing station had 24 orders. Operators had to honor dietary exclusions, move a pickup to the earliest eligible slot and correct a sealed order without disturbing other bags.

The authors supplied operational briefs, data and storage contracts. They did not supply navigation labels or selectors. Four independent builders worked in separate directories with the same standing instructions and a ceiling of 42 builder calls. We varied readiness activation. The study targeted usability of newly built client-side applications served locally. There was no previous version or migration. Docker served each submitted public directory on a random loopback port. State lived in the browser. Submitted apps received no post-submission corrections.

The primary endpoint was observed unassisted task completion. The protocol digest was `dce7ec63aee147f28677fa0d0e029ccd7d9f445818022847b51f2f7b03fcd29f`. A manifest covering 55 inputs including task oracles, deployment helpers, operating instructions and skill was frozen before builders started, with digest `64c5deeb473e56133c1cd0b6e2f682a2efb5317841cabcaad2684bd53ffba74c`. We added a separately reported repeat with a different operator per build before observing results. Its record was `df3da9004c9ba75cf846e5af7b7de9df2bd55db9a5e5a70afe4dd5f30b284447`.

Each operator received a blinded invitation, a neutral goal, the accessibility tree, current focus and a browser screenshot. The operator worked one goal at a time in pointer, keyboard and narrow touch modes. New browser contexts prevented carryover of application state. Within each build the operator could learn from earlier tasks. Each task allowed 24, 55 or 24 actions respectively. A continuous typed value counted once, as did a click, key press, selection or scroll. Failed interactions counted toward the budget. Named targeting can scroll a matching control into view. The action count is not elapsed time or the number of physical gestures. A targeting error can reflect the automation interface.

The evaluator stated their first choice before acting and rated ease from one to seven after reload. The independent judge examined persisted records, including adjacent data that had to remain unchanged. We counted success only when the operator claimed completion within budget and every assertion passed. A claim with the wrong state counted as false completion. An operator could also fail to recognize a correct saved result. Assertion counts include preservation checks and correlated outcomes. A high share of passing assertions alone can mask a failed task.

The accessibility check ran axe-core in Chromium at entry, before reload and after reload, plus any operator-requested intermediate states. Findings count distinct rules per attempt, not affected nodes or users. The runner also observed page overflow and native dialogs. A clean scan does not establish conformance. The comparison required more completed tasks without additional serious or critical rules or fewer successful keyboard tasks.

## Scope and limits

The operators were independent agents, not recruited customers. They used the rendered Chromium interface and accessibility snapshots through a constrained runner. Each operator saw only one build. Shared equipment and instruction-based isolation do not establish adversarial separation. The same operator tried all three tasks on a build, so later choices may reflect earlier learning. The two rounds used the same four submissions. This is a comparison of four implementations and six distinct task goals. It cannot establish general superiority or rule out usability problems outside the observed paths.

The assisted builders also received separate formative sessions during development. They ran three tasks each with other operators on isolated profiles and reviewed the results. Both builders obtained six or seven out of seven on all their own goals, with no reported interaction errors. Their self-selected goals were different from the withheld tasks. This additional work was part of the treatment and does not earn benchmark points. The final gate binds sessions to the tested build and checks the reviewer name. A trusted coordinator must enforce actual independence. A local writer could forge a receipt.

The first cooperative baseline launch blocked inline scanner injection under its content security policy. No participant had started. We retained that failed setup and changed the harness to initialize the same axe-core bundle at browser startup. A dedicated restrictive-policy regression passed. The candidate site, browser security settings, outcome checks and budgets stayed unchanged. The first rental baseline and its assisted builder's practice used the original scanner loader. The other scored sessions used the startup loader. The manifest for that compatibility change is `13b726bacdc44b90ae6758b1685739325cd7051304b700c831bbb7bbeeda0e08`. The two skill builds differed only in the loader. Malformed runner requests that do not reach a browser action are outside the interaction count.

The test used desktop Chromium with touch emulation at 360 pixels. Mobile tasks permitted key entry after tapping, including adjusting a native date field with ArrowUp. A successful result does not prove touch-only operation on a physical phone. We did not test screen readers, switch access, low-vision users or physical devices. The browser could scroll a named control into view and therefore underestimate discovery cost. Serious and critical findings are counted per rule per task across the sampled states. Intermediate states were not exhaustively audited.

The evidence includes the [attempt table](usability-results.csv) and [session records](usability-sessions.json) with first-choice explanations, reported friction, checks, action types and deployment identities. The synthetic apps and private trial harness are not in this repository. To test the checker itself, run `python -B benchmark/test_usability.py` and `node benchmark/test_operator.cjs LAUNCHER.cjs AXE.min.js` with a local browser launcher and axe-core bundle. See [independent first use](../skills/production-readiness/USABILITY.md) for the complete workflow.
