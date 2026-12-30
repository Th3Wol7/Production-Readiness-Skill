# Discover intent when the contract is incomplete

Use this when different reasonable implementations would return different business results. Work from public behavior promises before reading implementation, running the target or looking up historical defects. Help text and worked examples are useful. A requirement can also follow from what a customer must be able to recover or consume.

1. Identify what the user is trying to preserve, such as the final balance, original identities, literal content or elapsed time. Read both ends of a workflow. Trace a real example by hand using only the supplied data. Save short independent excerpts in reviewed files. Where documentation is silent, derive a constraint from a downstream consumer, independent standard or simple arithmetic. Write the derivation and its assumptions. Do not manufacture a requirement from a preference.
2. Write at least two plausible interpretations. Ask which inputs would make them disagree. For example, does a threshold apply per transaction or per account? Is representation significant? Which information must survive export and reimport? What changes if the same work is split, reordered, duplicated or undone? Check that the transformation is allowed and the proposed invariant survives rounding, empty values, ties, units, locale and scope. Include combined cases. Use real public surfaces throughout.
3. Supply independently justified examples as anchors. For equivalent operations, predict a normalized relation and check both legs against meaningful known values. Avoid vacuous equality of empty outputs. An anchor can be an example derived from a quoted rule. The quote must support the derivation. A matching excerpt proves provenance only. If the evidence supports several answers, retain those alternatives. A target's output cannot resolve the ambiguity.
4. Freeze the proposed models before calling the target. Look at the remaining interpretations and gaps. When several interpretations remain, evidence_needed shows the candidate that distinguishes the most pairs. Seek an independent ruling on that input. Resolve gaps only with additional independent evidence, preserving earlier locks. Run on disposable resources and report which conclusions depend on inference. Replay each apparent defect twice with a nearby passing example and reconcile against a separate authority. Keep missing evidence, adapter errors and confirmed defects separate.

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

A control is a new case where all models agree. A challenge is a new case where evidence eliminates a competing answer. The engine tests consensus cases only and blocks on disagreement among survivors, contradictory evidence, missing control or challenge, observation errors or mismatches. Limits are 32 decisions, 2 to 12 models per decision, 256 candidates per decision and 512 fresh probes overall. Results apply only to the alternatives and inputs supplied. Explore other potential failures independently. A successful run cannot prove that the set of interpretations is complete.
