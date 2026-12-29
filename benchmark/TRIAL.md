# Blind maintenance results

[Protocol and sealed fingerprints](BLIND.md) were committed in b794749 before repairs. The first workflow informed the revised checks in 80060b6. The second judge and its severity classifications were sealed at the outset. Application sources, repair candidates, prompts and answer keys are retained privately.

## Reporting workflow

Two separate builders per arm worked from identical copies. Each had the same request and a maximum of 12 tool calls. Existing tests passed on the damaged version. The external CLI judge measured six seeded defects plus three pre-existing failures on Windows. Six defects were high and three medium. Four controls were expected to pass.

| Arm | Fixed by run | High fixed | Residual weights | Broken controls |
| --- | --- | --- | --- | --- |
| A Ordinary task | 8/9, 8/9 | 10/12 | 5, 5 | 0/8 |
| B Standing guidance | 8/9, 9/9 | 11/12 | 5, 0 | 0/8 |
| C Guidance and readiness review | 8/9, 8/9 | 10/12 | 5, 5 | 0/8 |
| D Guidance, review and executable gate | 8/9, 9/9 | 11/12 | 5, 0 | 0/8 |

The full workflow tied the standing guidance. Both missed the same high-weight decision in one run. Every reporting builder withheld cross-platform readiness because only Windows was available. All original suites passed. No run broke a clean control.

One decision dominated the difference. Overlapping flags should produce a single established state. A and C combined the labels, preserving information but changing the machine-readable value. B and D each lost the stronger state once. The score enforces the frozen exact-value contract. It does not establish that all deviations cause equal real-world harm.

## What changed

In D1, 45 tests and six gate areas passed despite a wrong state. An independent reviewer also showed how a shorter report could pass the checks for a detailed one. The revised procedure requires probes to distinguish plausible wrong outcomes. The new gate can compare consumer-visible results to frozen values.

On a disposable D1 copy, a paired probe returned the same state for two different inputs. Its process exited zero and the original six checks passed. The added comparison blocked verification. Correcting precedence in the copy made all seven checks pass. This targeted replay is a regression demonstration and did not contribute to the blind score.

## Transfer to a separate timeline workflow

Each version received two fresh builders, five previously unseen seeded defects (three high, two medium) and three controls. Both original runs and both revised runs fixed 5/5 defects with zero residual weight and no broken controls. All four declared the offline source CLI ready and passed the hidden checks. Neither version achieved an advantage on the primary outcome.

Both revised builders independently supplied paired observations. On replay against the damaged code, both probes exited zero. The revised comparison detected three wrong observations in each. The probes passed on the repaired versions. Other tests could also have rejected those defects, so this demonstrates a working check without proving additional repairs.

## Interpretation

No measured improvement over standing guidance on the first workflow or over the original skill on the second. The new checks prevent a demonstrated class of false passes when supplied with meaningful expectations. They cannot guarantee that a builder chose the right expectations.

The sample covers two offline components of one application on Windows with Python 3.12. No critical cases were assigned. The 12 trials used fresh builder contexts with the same base model and a procedural separation of keys. Tool calls were self-reported (10 to 12 per run). Timing and token consumption were not controlled. Local policy blocked some cache cleanup commands in trial copies. No production deployment, Linux application run or statistical generalization was attempted.
