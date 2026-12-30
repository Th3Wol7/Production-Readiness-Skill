# Test the interface as a user

For web delivery, include the [independent first-use study](USABILITY.md) before freeze. Verification needs both the visual review and an independent session on the same candidate.

Launch the candidate yourself in an isolated environment. Use synthetic data, the shipped entry point and the actual service. Exercise the product before asking anyone to annotate it. Work within authorization and preserve read-only requests. Use the project's browser tooling. When unavailable use an approved isolated runner. If no real browser can run, report the browser work as unverified.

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

For a web delivery use `python -B ENGINE init --delivery --web --task-file request.txt`. For a genuinely first release add `--fresh-only`. Use [the delivery launcher protocol](ENGINE.md#delivery-mode). Write the launcher and driver when absent. Start the real application on a disposable port, wait for readiness, provide the URL to the driver, replace the process on persistent test storage and clean up. Keep screenshots and reports out of the artifact. Use the same release for visual review and independent tests.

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

After run, inspect the screenshots listed under browser in .readiness/observations.json with an image viewer. Compare desktop and mobile. Resolve warning counts against the rendered UI. Fix issues and rerun. Complete the generated .readiness/visual-review.json yourself, keeping the report digest. Write specific observations under navigation, layout, keyboard, feedback and exposure. Include the actual screen names, role paths, observed warnings and why any remaining warning is acceptable. Set pass to true only with evidence. Run verify. A stale review, missing screenshot or unresolved failure blocks sign-off. A reviewer can misjudge an interface. Never claim real-user validation from automated interactions alone.
