# Test the interface as a user

Can a new user find the right action, complete it, and tell what changed after reloading? Test that question on the running build. Keep the builder's visual review separate from the independent operator's first attempt.

| Stage | What to do |
| --- | --- |
| Plan | [Map visible actions](#discover-what-people-cannot-do) and define [independent tasks](USABILITY.md#prepare-and-run) before freezing the plan. |
| Design | [Pick the right surface](#design-from-the-task), [compare two layouts](#choose-between-real-alternatives-before-building), and [budget keyboard actions](#budget-keyboard-work-before-adding-controls). |
| Exercise | [Run browser checks](#run-browser-evidence) and [capture the hardest choice](#rehearse-a-constrained-choice) on desktop and phone. |
| Review | [Check where users land after saving](#judge-the-return-path). Compare the operator's experience with your prediction and repeat after fixes. |

Launch the candidate yourself in an isolated environment. Use synthetic data, the shipped entry point and the actual service. Exercise the product before asking anyone to annotate it. Work within authorization and preserve read-only requests. Use the project's browser tooling. When unavailable use an approved isolated runner. If no real browser can run, report the browser work as unverified.

## Write for the person making the decision

Read the page from the user's starting point. For each sentence identify the decision it supports, the fact it explains or the next action. Remove generic praise, promotional claims, chat replies and filler. Keep one name for each object and one verb for each action across the list, dialog, keyboard hint, accessible name and notification. Prefer sentence case, short active sentences and concrete units. Rewrite interruptions as sentences. Preserve names, customer text, legal wording, ranges, technical identifiers, translations and the product's voice. Never apply a bulk replacement to customer content.

Before activating a control, predict whether it navigates, stages a draft or writes data. Compare that prediction with the observer and saved state. If the operator expected a save and nothing persisted, investigate the label and feedback even if a later action succeeded.

| Situation | Wording and behavior |
| --- | --- |
| Review without saving | "Preview booking" opens a draft. Keep the proposed change and "Save booking" together. |
| Confirmed change | "Booked the Gallery edition for collection." Show this only after a successful write. |
| Rejected change | "Only 30 sheets remain. Choose a smaller run or another lot." Preserve the draft and offer the named recovery. |
| No match | Name the active filter and offer to remove it. Distinguish unavailable inventory from a loading failure. |
| Comparison | "Ridge 23 costs $84. Ridge 22 costs $96. You save $12." Use the actual names, totals and units. Explain a tie with the deciding value. |

The browser helper records rule names in each captured state's copy list. Review filler, chat language, dash interruptions, decorative symbols, vague actions and uninformative feedback. English phrase checks cannot establish meaning or translation quality. Check each supported locale. Explain retained signals under copy_review in visual-review.json. Under findings.wording record a specific label, predicted effect and observed result. Fix misleading copy and retest it.

## Rehearse the decision before committing

Give people a reversible way to exclude an otherwise eligible item. Apply exclusions and draft constraints before sorting. Derive the list, summary, keyboard targets and commit validation from the same candidates. Show exclusions and offer restoration. Remove excluded selections from drafts. When only one option remains, clear stale comparisons. Exercise exclusion of the leader, restoration, changed priority and a tie. Verify the actual summary after each transition.

Start with the hardest pair. Compare two actually eligible options against the same starting state. Show the runner-up, the absolute difference with units, and why the first wins. Calculate the user's actual total, remaining resource or effective rate across linked records. Identify ties and display the second criterion. Support a different priority, direction and threshold when users can reasonably change them. Do not silently select an option. Keep excluded options inspectable with reasons. Recompute when filters, quantities, dates or provisional choices change. Treat a user's exclusions and narrower constraints separately from global validity.

At phone width, bring the two leading rows and their values into one viewport. Move long biographies, notes and configuration below the comparison. Collapse irrelevant filters after use with a clear edit path. Keep only essential context above the results. Use short aligned rows with stable identifiers and a shared unit heading. If the shortlist changes, update the visible difference and announce it. A pinned selection must not hide another option, keyboard focus or an error. Test the actual screenshot before saving. A full accessibility tree can hide the cost of scrolling.

Separate exploration from commitment. Form a draft for linked changes. Show old and proposed values and all effects on other records. Switching candidates, changing preferences, sorting, navigating, cancelling and reloading must leave the original business state intact unless an explicit autosave contract applies. Avoid implicit form submissions. Consume handled activation keys before moving focus. Keep focus away from newly enabled writes. Test rapid repeat, a late response, failure and cancellation as well as a clean commit. Check every saved field against the intended change, including adjacent records. A restored end state cannot excuse an unintended intermediate write.

## Compare without memorizing

Before committing to the screen, derive a small comparison table on paper. Put one candidate per row, with the identity, disqualifier, decision variables, units and resulting state. Include linked records and a convincing near miss. If choosing across parents, compare all matching children across that set. A detail inspector for each parent forces the user to remember the previous value. Use a joined result list or compact shortlist, with the parent named on each row. If choosing for a particular item, keep that item's constraints and current selection visible while comparing replacements.

Show the derived facts people need to decide, such as total including fees, headroom after reservations, per-person load or availability across the entire interval. Use one shared computation for eligibility, sorting and commit validation. Identify blocked options and explain why. Show relevant tie breakers and support changing priority. Preserve raw inputs for inspection. Distinguish unknown from zero. Use consistent units, real chronology and precise ordering even when displayed values round to a tie. Preview the effects of a swap before releasing anything.

At 360 pixels replace secondary columns with details. Keep identity, the key differences and the next action aligned in a compact repeating structure. A phone user should be able to compare at least two alternatives by scrolling one view, without opening each one. Keep visible labels and accessible names unambiguous. Test a different target with a changed priority and verify the saved winner independently.

## Budget keyboard work before adding controls

Record a path from search to an inconvenient option, inspect it, return and select a different one. Offer a visible direct jump to results without requiring a tour of filters. Support Home and End inside long result lists where appropriate. On return restore the actual item by stable identity, even after sorting. Test both the first and the last match. Count all inputs, including detours and repeat navigation.

Sketch the exact key sequence from entry through committing a change and making a related edit. Try the last matching item, not just the first. Rehearse the following behavior in the rendered product.

* Make the primary search or entry action one Tab away when possible. Search across discriminating fields including related names. Support multiword partial queries in any order. Keep visible filters and reset available without forcing traversal before the results. Show a short keyboard hint for any nonstandard route.
* Aim for one key from a narrowed search to the first result. Enter can open a highlighted match without committing. Use ordinary links or buttons for short results. For dense choices prefer a labeled native radio group or select with arrow movement, or a correctly managed composite widget with a single Tab stop. Provide an efficient way to narrow long lists. Never trap Tab or remove reachable alternatives. Preserve native text editing and standard browser shortcuts.
* Put the meaningful action first at a transition. After toggling an option retain focus on it or advance predictably if it disappears. Never redraw a list and silently return focus to the document. Keep linked edits together. Maintain stable order during editing, restore the originating control after dismissal, and offer a logical successor if it disappears. A dangerous action must still require deliberate confirmation.
* Compare Tab, Shift+Tab and total actions for early and late targets. Move repeated row controls behind a single purposeful entry. Fix avoidable steps even if the current test fits its budget. Never substitute long arrow-key runs for long Tab runs. Record the actual counts, the worst detour and the comparison evidence under friction in the visual review.

### Prove navigation has no business effects

Test each non-mutating shortcut in isolation before performing any requested change. A search handler can open a record, focus an edit button and let the same Enter key activate it. Consume the default event only when handling that shortcut. Do not bind the same activation twice. Verify unchanged business data after each transition, even when an accidental change would help the final task. Test opposite initial states and a different record. Confirm focus and verify persisted state after reload.

Use the browser helper's navigation check in the live probe. Supply a stable snapshot of affected records and their neighbors. Wait for the destination and pending writes in the second callback. This example assumes the search field is focused, data is already loaded and the app persists synchronously.

```js
const read = () => page.evaluate(() => JSON.parse(localStorage.getItem('roster')));
await inspect.navigation(read, async () => {
  await page.keyboard.press('Enter');
  await page.getByRole('heading', {name: 'Tutor details'}).waitFor();
});
```

Adapt the reader to the authoritative store. For asynchronous writes, also observe attempted mutations and wait for completion. A snapshot alone can miss a transient write followed by a reversal. Report the tested shortcut and unchanged data under navigation in the visual review.

## Choose between real alternatives before building

Identify the decision that costs the user the most effort. Write the starting clue, what can be confused, facts that would change the choice, what must stay safe, and how the user will know it worked. Work from the actual data distribution. A short demo with a unique name hides the cost of a long list of similar options.

Sketch two materially different paths with the same difficult records. For example, compare browsing objects then opening each detail with starting at a need and comparing eligible alternatives in context. Prototype the uncertain interaction at phone and desktop sizes. For a repair use the current experience as one candidate. Do this before committing to navigation or component structure.

1. Walk both paths from a cold entry. Count decisions that require remembering another screen, wrong choices that look valid, repeated entry, row-by-row traversal, hidden commits and dead ends. Count keyboard stops and taps, including switching targets and recovery. Reject paths that conceal identity, remove deliberate consent, strand focus or make a correct result impossible to verify. Prefer the path with fewer costly decisions and less work. Preserve meaningful safeguards even when they add a step.
2. Build the decision into the interface. When users choose by several conditions, compute eligibility and useful differences from the same domain rules as saving. Show the current state beside viable options, in natural units. Sort by the user's actual priority when known. Make trade-offs and exclusions visible, including why a tempting choice is unavailable. Keep alternatives reachable. Do not silently choose on behalf of a user.
3. Start from clues people know. A single search should match relevant names, descriptions and distinguishing attributes together. Handle case, whitespace and punctuation. Show near matches with enough context to tell them apart. Let a keyboard user go from search to the first result without traversing filters or every row. Keep a visible way to clear and recover. For low item counts skip search when direct choice is faster.
4. Put the next decision within reach. On narrow screens keep identity, difference and action together. Avoid scrolling past a full record or all candidates to submit. When using a fixed action area, reserve space for it, the virtual keyboard and safe insets. In a picker, focus the current choice or first meaningful input. Provide Escape and restore the originating focus and scroll position. Keep high-risk confirmation conservative. For linked edits show the resulting combined change before committing.
5. Close the loop at the point of work. Keep the changed item and a readable before/after or durable new state available even if it leaves a filter. Show effects on connected items and provide a recovery path. On reload, can the user tell what changed without remembering the old screen or trusting a disappearing message?

## Challenge the chosen design

Use the independent study for the hard decisions. Include a realistic near match, an inconveniently placed target, conflicting conditions or a change of mind. Derive each action budget from a rehearsal of the shorter safe path plus explicit room for recovery. Freeze before testing. Never extend it to pass. Check the rendered first viewport without search automation or offscreen locators. Ask what is selectable, which option fits and what will happen next. Compare the evaluator's first choice with your prediction.

After the session, replay the longest detour. For each extra step identify the missing cue, unnecessary choice or hidden consequence that caused it. Repair the earliest cause. Retest with fresh eyes and the original goals. Avoid shortcuts tied to fixture names, one goal, or a single default record. Check a different target and a rejected choice too. Record both alternatives, observed costs and the reason for the decision under **alternatives** in the visual review. Under **friction** record the hardest task, measured actions versus budget, ease, mismatched expectations, the change and retest result, or direct evidence that no change was warranted. Retain failed runs outside the build. A passing number never excuses a misleading interface.

## Design from the task

Start with who is working, what they already know, the next decision and what they need to compare. Give each screen one clear purpose and a visible next step. Sketch the entry, active state, result and way back. Use realistic content from the beginning. Keep the existing visual language when it works.

| Need | Surface and behavior |
| --- | --- |
| Long or multi-step work, navigation destination, shareable or resumable detail | A page with a stable address, readable title, Back behavior and preserved draft or explicit discard |
| Inspect or edit while comparing the current list | A side panel with the selected row still clear. At narrow widths use a full view with a return path |
| A short blocking choice or irreversible confirmation | A focused dialog with a specific action, safe initial focus, keyboard containment, Escape and focus returned to the opener |
| One field, local validation or reversible edit | Inline feedback beside the control. Keep the user's entry and explain recovery |
| Transient success | A polite live status near the result or an unobtrusive toast. Keep important details available after it disappears |
| Long jobs or events users must revisit | Persistent activity history with status, timestamps and links back to affected work |

Prefer semantic headings, a working canvas and aligned lists or tables for comparison. Use cards only for independent objects. Avoid repeated containers, nested borders, grey rules around everything, redundant labels and equal prominence for every button. Group related controls. Move secondary actions into a discoverable menu with keyboard support. Keep critical actions visible. Use whitespace, type scale and restrained elevation to distinguish surfaces. Start with light or system-aware colors unless a product constraint calls for dark. Check contrast in supported themes.

Use plain sentences. Rewrite long dash interruptions. Use consistent vector icons with accessible names. Avoid emoji icons, text arrows and native alert, prompt or confirm dialogs. Preserve meaningful user content, punctuation and technical notation. Give controls breathing room on all sides. Test intrinsic sizing, min-width, box sizing, wrapping, padding, touch targets and focus rings with long names and translations. Avoid clipped messages and arbitrary ellipses. Expose complete values when truncation is necessary. Keep one obvious scrolling owner where possible. Style internal scrollbars to fit the surface without hiding them. Keep native behavior in forced colors and respect platform preferences. Test wheel, keyboard and touch scrolling, sticky layers, scroll locking and restoration.

## Discover what people cannot do

Build one row per role and task. Record entry point, visible control name, expected result, alternate path, rejection, recovery and next reader. Compare against service operations, permissions, support docs, clients and persisted states in both directions. Identify orphaned API capabilities and dead UI controls. Classify intentional automation, infrastructure and privileged operations explicitly. Never add public access to make coverage easier. For each route verify reachability starting at the real entry page. A deep link alone does not count.

Use a fresh profile. Find the action without relying on internal selectors. Complete the main task with pointer, keyboard and narrow touch input. Reopen after reload, Back and process replacement. Repeat with an empty account, populated account, wrong role, slow response, failure and retry, double submission, long uninterrupted text and a missing optional value. Inspect intermediate menus, sheets, validation messages and scrolled content. Resize through 320, 360, tablet and desktop widths, increase text size, check reduced motion and verify visible focus, logical order, accessible names, announced status, escape and return focus. Check browser console and failed requests. Use the project's accessibility scanner when available. Record assistive technology and devices actually used.

## Run browser evidence

For a new web plan use `python -B READY --init --web --task-file request.txt`. Replace `READY` with the installed path to `scripts/ready.py`. Skip initialization for an existing web plan. For a genuinely first release add `--fresh-only`. Use [the delivery launcher protocol](ENGINE.md#delivery-mode). Write the launcher and driver when absent. Start the real application on a disposable port, wait for readiness, provide the URL to the driver, replace the process on persistent test storage and clean up. Keep screenshots and reports out of the artifact. Use the same release for visual review and independent tests.

Add a unique `"screen":"reserve"` slug to each user-facing journey in the plan. For an internal journey use `"service":"Explain why this operation has no user surface"`. Map every surface anchor to a screen. Link the journey's five roles to actual observations as usual. The Python driver calls `subprocess.run(["node","test_flow.cjs",sys.argv[1]],check=True)` against the running app. The engine sets READINESS_BROWSER to the installed helper and READINESS_EVIDENCE to the phase folder. Call the helper once with all screen slugs. Use isolated data per mode. This example assumes the reservation control is first in the tab order.

```js
const inspect = require(process.env.READINESS_BROWSER);
async function check(browser, url) {
  await inspect(browser, url, {
    reserve: async (page, mode, capture) => {
      const action = page.getByRole('button', {name:'Reserve seat'});
      if (mode === 'phone') await action.tap();
      else {
        await page.keyboard.press('Tab');
        if (!await action.evaluate(el => el === document.activeElement))
          throw Error('Expected the reservation action first');
        await page.keyboard.press('Enter');
      }
      await capture();
      return page.getByText('Seat 14 reserved', {exact:true});
    }
  });
}
(async () => {
  const browser = await require('playwright').chromium.launch();
  try { await check(browser, process.argv[2]); }
  finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
```

Adapt the focus sequence to the actual screen. Assert the semantic result and persisted effect. Return a locator for a small, visible outcome. The helper opens fresh desktop and touch pages, checks entry and outcome layout, requires Tab and Enter or Space on desktop and touch on phone, records warning counts, rejects dialogs, page errors, obscured results and page overflow, rechecks the phone result at 320 pixels, and saves viewport screenshots. Use capture at important intermediate states. Take additional screenshots for alternate states. This helper tests a browser viewport. It cannot establish comprehension, screen reader output or physical device behavior.

After run, inspect the screenshots listed under browser in .readiness/observations.json with an image viewer. Compare desktop and mobile. Resolve warning counts against the rendered UI. Fix issues and rerun. Complete the generated .readiness/visual-review.json yourself, keeping the report digest. Write specific observations under navigation, layout, keyboard, feedback, exposure, alternatives, friction and wording. Record the disposition of each flagged phrase in copy_review. Include the actual screen names, role paths, observed warnings and why any remaining warning is acceptable. Set pass to true only with evidence. Run verify. A stale review, missing screenshot or unresolved failure blocks sign-off. A reviewer can misjudge an interface. Never claim real-user validation from automated interactions alone.

## Judge the return path

Review four moments at desktop and phone sizes. At entry identify the action a newcomer would pick first. At the decision compare the options and consequences together. After saving locate focus and the next useful control. At reload read back the named record, actual decision and current status before interacting. Inspect the worst case with a long title and an item that leaves the current filter. Record the specific competing element you demoted or removed under hierarchy. Under continuity record the active element after each change, follow-up input count and visible return evidence. Compare the rejected alternative on these same criteria. Fix awkward re-entry, hidden actions, clipped content and unnecessary scrolling before approval.

## Rehearse a constrained choice

Use two plausible alternatives and one near miss. Test both a side-by-side list and a focused detail view with the same content before committing. Compare the number of actions to reach a non-default decision and how much the user must remember. Check the entry hierarchy, alignment of units, discoverability of limits, effect of the next action and visibility of the return state. Judge the least successful view. A strong desktop result cannot excuse a weak phone view.

In the live flow record the first decision, the furthest option and the return to a revised choice before committing. For example, after navigating by key, use

```js
await capture({focus:'#offer-9 button.choose', facts:['#offer-9 .name','#offer-9 .total']});
```

Use unique selectors for the focused control and small, readable fact elements. For touch omit focus. Reuse the same assertions outside the flow with `await inspect.frame(page, {focus, facts})`. These checks never scroll. Use a small visible result locator. The helper no longer scrolls to the outcome. Keep the real check in the journey probe and include an unfavorable control.

The browser proof lists frames in order for each screen and mode. Entry and outcome are automatic, along with a final 320 pixel phone check. Call capture at each intermediate decision. In frame_review record each view's first action, what changed between frames, what was hardest to scan and how you verified improvement. Use concrete labels and distances. Compare alternatives on the same dimensions. The verifier checks evidence presence and integrity. Judgment still requires inspecting the images.
