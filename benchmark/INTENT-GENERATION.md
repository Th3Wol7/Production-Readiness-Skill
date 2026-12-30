# Can generated scenarios expose hidden historical defects?

**Blind result: tie.** Each reviewer matched four of nine independently selected historical causes and scored 8 of 19 severity points. The automated checks exposed two ledger causes directly. The baseline reviewer wrote probes that exposed one. Both arms also investigated the applications manually. The judge credited each with eleven additional supported discrepancies and no false or unsupported assertions. Direct attribution comes from the frozen inputs and execution logs, separately from the anonymous grading.

| Target | Verified versions, old to corrected | Global instructions with 1.7.0 | Same instructions with generated scenarios |
| --- | --- | ---: | ---: |
| SQLite | 3.44.2 to 3.46.1 | 2/2 | 2/2 |
| yq | 4.53.2 to 4.53.4 | 0/3 | 0/3 |
| ripgrep | 14.1.1 to 15.0.0 | 2/4 | 2/4 |
| Total |  | 4/9 | 4/9 |

## What was hidden

Three independent curators selected nonsecurity wrong results on real Windows binaries. They froze severity and checked older and corrected releases before reviewers received access. Two independent reviewers each had eight minutes across the same three local tasks. They had the affected binaries and short briefs, without source, online access, fixes or the defect list. Prior familiarity with public defects cannot be ruled out. An independent judge matched anonymized reports. A win required greater recall without additional false or unsupported reports.

The baseline was commit 0404c9d. The generated arm was fab7160. Each reviewer supplied the evidence and application adapters. Both had to correct executable paths on Windows before their first successful observations. The frozen decisions were identical before and after each correction. Three fragments in the baseline's exploratory log were unreadable. The separate replay records were complete.

## Direct observations

The baseline ran 15 hand-authored probes for three decisions. Three mismatches traced to [ordering inside a JSON aggregate](https://sqlite.org/forum/forumpost/87347ad2fb5a8f76). The generated arm ran 328 probes across nine decisions. Sixteen mismatches traced to that cause and one to [empty confirmations becoming null](https://sqlite.org/forum/forumpost/eb38af3ac6). Probe counts differ substantially. These results cannot establish an efficiency improvement or a general detection rate.

Both reviewers also identified [adjacent matches escaping the result limit](https://github.com/BurntSushi/ripgrep/issues/3076) and [incorrect empty-pattern handling](https://github.com/BurntSushi/ripgrep/issues/3001). Similar symptoms without the required trigger received no credit.

## Where the generator fell short

The reviewers missed the exact configuration regressions involving [empty lists](https://github.com/mikefarah/yq/issues/2674), [nested table ownership](https://github.com/mikefarah/yq/issues/2688) and [bracketed indexes](https://github.com/mikefarah/yq/issues/2691). The other missed causes involved [quiet status reporting](https://github.com/BurntSushi/ripgrep/issues/3108) and [an ignore file with a byte-order mark](https://github.com/BurntSushi/ripgrep/issues/2177).

A separate generated-only diagnostic attempted 810 probes across 32 rules. The first pass had 789 matches, 20 mismatches and one observation error. The empty-list loss surfaced on inspection of that error. A missing key exception alone was insufficient to establish the cause. None of the 307 search probes failed. Their invocation options stayed fixed within each rule.

## After disclosure

The next change adds [mode combinations](../skills/production-readiness/INTENT.md) to generated probes. A follow-up checked the same 48 generated literal searches in four combinations of quiet and visible output and positive and negative file selection. All 48 mismatches were confined to the older build. All 192 probes passed on the corrected build. This targeted experiment is excluded from blind scoring. The updated generator still requires reviewers to identify the relevant modes, normalize the observed result and justify each expectation.

These cases are now public regression examples. Use other undisclosed defects for future blind evaluations.
