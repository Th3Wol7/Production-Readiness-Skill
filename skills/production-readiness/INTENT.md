# Discover intent when the contract is incomplete

Use this when different reasonable implementations would return different business results. Work from public behavior promises before reading implementation, running the target or looking up historical defects. Help text and worked examples are useful. A requirement can also follow from what a customer must be able to recover or consume.

1. Identify what the user is trying to preserve, such as the final balance, original identities, literal content or elapsed time. Read both ends of a workflow. Trace a real example by hand using only the supplied data. Save short independent excerpts in reviewed files. Where documentation is silent, derive a constraint from a downstream consumer, independent standard or simple arithmetic. Write the derivation and its assumptions. Do not manufacture a requirement from a preference.
2. Write at least two plausible interpretations. Ask which inputs would make them disagree. For example, does a threshold apply per transaction or per account? Is representation significant? Which information must survive export and reimport? What changes if the same work is split, reordered, duplicated or undone? Check that the transformation is allowed and the proposed invariant survives rounding, empty values, ties, units, locale and scope. Include combined cases. Use real public surfaces throughout.
3. Supply independently justified examples as anchors. For equivalent operations, predict a normalized relation and check both legs against meaningful known values. Avoid vacuous equality of empty outputs. An anchor can be an example derived from a quoted rule. The quote must support the derivation. A matching excerpt proves provenance only. If the evidence supports several answers, retain those alternatives. A target's output cannot resolve the ambiguity.
4. Freeze the proposed models before calling the target. Look at the remaining interpretations and gaps. When several interpretations remain, evidence_needed shows the candidate that distinguishes the most pairs. Seek an independent ruling on that input. Resolve gaps only with additional independent evidence, preserving earlier locks. Run on disposable resources and report which conclusions depend on inference. Replay each apparent defect twice with a nearby passing example and reconcile against a separate authority. Keep missing evidence, adapter errors and confirmed defects separate.

## Generate interpretations and scenarios automatically

Start with independent input and expected output pairs. Use an example from a customer, a downstream requirement or a hand calculation from an exact quote. Save its provenance. With the command example below, replace the entire RULES assignment with this shorter version. Adjust observe as shown below.

    RULES = {"price": {"anchors": [
        (3, 30, "terms.txt", "three seats costs 30 credits")
    ], "budget": 12}}

In this version observe receives an integer directly, so replace str(case["seats"]) with str(case). The generator infers both a proportional charge and one charge per booking. It creates fresh quantities and selects cases where prices diverge. Confirm the quantity domain includes zero before running. If empty bookings are forbidden, supply manual rules for the actual domain.

Use one rule per business decision with up to 32 representative anchors. Generation supports up to 64 candidate interpretations. Narrow the scope or use manual rules if the inferred set exceeds this limit. No models or cases are needed for these input and output types.

| Independent example | Generated alternatives and tests |
| --- | --- |
| Integer to integer | Whole-unit rates, fees inferred from pairs and one charge per booking. Tests neighbors, zero, repetition and scale. |
| Integer to boolean | Inclusive thresholds around observed boundaries. Include adjacent allowed and refused examples. |
| Text to integer | Character count, byte count or trimmed length. Includes whitespace and multibyte combinations. |
| Text to text | Preserve, trim, collapse spaces, normalize newlines or infer scalar types. Include examples such as quoted numbers, significant spaces and line endings. |
| List to list or integer | Ordering, duplicates, missing values, counts and integer totals. Include reversals, repeated elements and ordering ties in the evidence. |
| {"text": "aba", "needle": "a"} to list of zero-based offsets, count or presence boolean | Literal search with character or byte offsets, overlap, first match, line or occurrence count and case handling. Try repeated, adjacent and multibyte matches. |

Generate and inspect the lock before any target execution. Use the public task and help as anchors, keep adapters thin and invoke real operations. For example, to test a formatter give it each generated value and read back the consumer's parsed value. For a query, insert the generated records and observe the real aggregate. Supply literal needles as data. Never interpolate generated strings into shell commands, query syntax or code.

The generated count in each decision is the number of fresh candidates before selection. The default budget is 24 per rule. Selection retains available controls, challenges and unresolved cases, then prioritizes fresh disagreements between pairs of models. The budget limits selected probes. Coverage remains conditional on the examples, supported domain and selected probes. Do not execute inputs outside the business domain. Use manual rules for unsupported shapes, nonintegral rates, complex lifecycles or custom constraints. Keep old seals and distinguish later probes from blind discoveries.

### Combine inputs with operating modes

Look for options that change the path to a result. If a customer can retrieve the same decision through a batch job, a summary and an interactive view, test the same generated data on each. For a rule with anchors only, add a modes field such as `"modes": {"summary": [False, True], "batch": [False, True]}`. Use `observe(rule, case, mode=None)`. It receives a dictionary for every mode combination. Explicitly normalize the result to the same unit and meaning on each path. Use separate rules if the correct answer changes.

Each axis needs at least two distinct values. Budget at least three probes per combination and up to 256 total per decision. Selection divides the budget evenly and repeats the highest ranked cases across all combinations. Reports preserve the mode for each observation and error. Confirm all combinations are valid before launch.

For subprocesses use absolute executable paths resolved before changing the working directory, especially on Windows. Read back missing fields explicitly when presence matters. An unexpected exception identifies a broken observation, not a confirmed violation.

## Minimal working example

Suppose terms.txt contains "A booking of three seats costs 30 credits." The operator wants to know whether a second seat incurs another charge. Compare proportional and fixed booking prices. Save as decision.py next to terms.txt and the real quote.py command, which prints an integer for a seat count.

```python
import subprocess
import sys

RULES = {
    "price": {
        "models": {
            "per seat": lambda x: 10 * x["seats"],
            "per booking": lambda x: 10,
        },
        "anchors": [
            ({"seats": 3}, 30, "terms.txt", "three seats costs 30 credits")
        ],
        "cases": grid(seats=[1, 2, 3, 4]),
    }
}

def observe(rule, case):
    output = subprocess.check_output(
        [sys.executable, "-B", "quote.py", str(case["seats"])], timeout=5
    )
    return int(output)
```

Run from the project root. Replace READY with the installed scripts/ready.py path.

    python -B READY intent decision.py --freeze decisions.lock.json
    python -B READY intent decision.py --seal decisions.lock.json

For recurring checks add `"intent": ["decision.py", "--seal", "decisions.lock.json"]` to readiness.json. Use --run and --verify as usual. Review all Python before use. Freezing executes the module and pure prediction functions. Only observe may invoke the application. Use trusted adapters, local sources and synthetic data. Keep launch commands time bounded. Use one adapter with several rules if necessary.

The runner supplies grid for Cartesian combinations. Cases may instead be an explicit list of JSON values. Each function receives one case. Each anchor consists of the case, expected JSON value, source path and literal excerpt. Use stable units and JSON types. Distinguish missing fields from zero. A changed source, adapter or prediction invalidates the lock.

A control is a new case where all models agree. A challenge is a new case where evidence eliminates a competing answer. The engine tests consensus cases only and blocks on disagreement among survivors, contradictory evidence, missing control or challenge, observation errors or mismatches. Limits are 32 decisions, 2 to 12 manually supplied models per decision, 256 candidates per decision and 512 fresh probes overall. Results apply only to the alternatives and inputs supplied. Explore other potential failures independently. A successful run cannot prove that the set of interpretations is complete.
