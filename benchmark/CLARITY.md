# Version 13 usability checks

Regenerate browser evidence and visual reviews. Inspect flagged wording in context and explain exceptions. The English wording rules sample rendered interface text and never rewrite it. For comparison tasks, provide the [display judge](../skills/production-readiness/USABILITY.md) before freezing the study. Include every fact needed to decide between the alternatives. Check the visible difference as well as the saved selection. Define a consecutive navigation limit alongside the total input budget.

## Two scripted regressions

We changed isolated copies of two earlier applications and replayed known workflows in a browser against local HTTP deployments. Both changed copies saved the expected records.

* Printing. A direct jump from search to results reduced the River Songs route from 16 inputs to 12, counting the query as one input. Forward Tab presses fell from eight to three. The route visited the last result, returned to the first and completed the action.
* Camping. Rejecting an $80 pitch left an $84 option and a $96 alternative. The earlier summary included the rejected pitch and showed a $4 difference. A reversible exclusion updated the visible pair and difference to $12 at widths of 1280 and 360 pixels. Restoring the pitch caused the display check for the reduced set to fail as expected.

These examples exercise the checks on known cases with deliberate application changes. They cannot establish independent build quality, time savings or preference among real users. Run the public regression tests in test_operator.cjs, test_usability.py, test_browser.cjs and test_experience.py for verifier behavior. The earlier applications are separate fixtures.
