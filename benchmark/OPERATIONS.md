# Blind evaluation of operation discovery

**The baseline won, 7/11 to 6/11.** The new tool increased the number of checks. Neither arm's pre-observation generated probes directly discovered a verified historical defect.

Three independent curators verified eleven historical wrong results on unmodified Windows command-line applications. They froze the outcomes, severity and controls before reviewers received the affected executables, short user tasks and help text. No fixes, source or upstream lookups were available to reviewers. Public defects may have been familiar. Both reviewers had ten minutes for all three tools. This is one paired comparison of local functional behavior.

| Application, affected to corrected | Global instructions with 9006b7c | Same instructions with 5895ec6 |
| --- | ---: | ---: |
| DuckDB 1.2.2 to 1.4.4 | 2/4 | 1/4 |
| Miller 6.24.0 to 6.25.0 | 3/4 | 3/4 |
| fd 10.4.2 to 10.5.2 | 2/3 | 2/3 |
| Historical recall | 63.6% | 54.5% |
| Severity points | 15/24 | 13/24 |
| Supported additional findings | 4 | 3 |
| Unsupported or false assertions | 0 | 0 |

An independent judge scored frozen anonymous reports. A win required more distinct historical causes with no increase in false or unsupported claims. Severity was three for financial error or data loss, two for other wrong results and one for minor defects. Hypotheses received no credit. The judge counted observable equivalents. The exercise did not establish source-level causes.

## What changed the score

Only the baseline reviewer found the [DuckDB anti-join error](https://github.com/duckdb/duckdb/issues/16803). Both found the [incorrect receipt](https://github.com/duckdb/duckdb/issues/17143) and missed [field loss on update](https://github.com/duckdb/duckdb/issues/16698) and [rollup errors](https://github.com/duckdb/duckdb/issues/17175). Both found a separate repeated-delivery quantity error. It did not match the frozen field-loss trigger.

Both found Miller's [compound key collision](https://github.com/johnkerl/miller/pull/2413), [unstable order](https://github.com/johnkerl/miller/pull/2450) and [missing count](https://github.com/johnkerl/miller/pull/2386). Neither found the exact [summary error](https://github.com/johnkerl/miller/pull/2382). Both identified fd's [path glob](https://github.com/sharkdp/fd/issues/2067) and [visibility override](https://github.com/sharkdp/fd/issues/2192) failures and missed [case sensitivity across terms](https://github.com/sharkdp/fd/issues/2184).

## Selection limits

The candidate bound four workflows from 161 leads, including help fragments and repeated examples. Those leads are not a count of distinct requirements. The 177 operation checks yielded 151 agreements, 22 unresolved differences and four CSV readback errors. All 28 separate intent probes agreed. Manual work produced the confirmed findings. The baseline also depended on manual probes and had incomplete automated evidence.

Varying data and settings within a selected operation cannot reveal an omitted operation. In the database task the adapter checked sorted, distinct stock codes, leaving reconciliation and stateful updates outside that plan. CSV parsing and assumptions about case handling also created noise. Neither the difference of one case nor the probe counts establish general superiority.

A separate generated-only diagnostic bound 64 entries. At its time limit 1,657 cases had raw output and 1,455 comparisons had finished. After an interrupted Miller batch, the same sealed inputs were replayed. Across the completed 2,436 cases there were 2,157 comparisons, including 128 mismatches, and 279 adapter errors. None of these is counted as a primary hit. Observed differences included case handling, path display and value parsing assumptions. Raw mismatch counts do not establish product defects.

The later API follow-up and lifecycle changes in 172e6fd were excluded as well. Use fresh targets in future comparisons.
