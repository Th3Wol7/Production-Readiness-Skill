"""Eliminate incompatible interpretations before consulting a target."""

import argparse
import json
import runpy
import sys
from itertools import product
from math import prod
from pathlib import Path

import gate
import scenarios
from behavior import check_adapter, copy_json
from handoffs import canonical
from semantics import document


def grid(**axes):
    gate.require(
        axes and 0 < prod(map(len, axes.values())) <= 256, "Use 1 to 256 combinations"
    )
    return [dict(zip(axes, values, strict=True)) for values in product(*axes.values())]


def predict(models, case):
    return {name: copy_json(fn(copy_json(case))) for name, fn in models.items()}


def infer(name, rule, sources):
    automatic = "models" not in rule
    if automatic:
        gate.require(
            set(rule) <= {"anchors", "budget", "modes"},
            "Automatic rules accept anchors, modes and budget only",
        )
        models, cases = scenarios.generate(rule["anchors"])
    else:
        gate.require("modes" not in rule, "Use grid for manual model axes")
        models, cases = rule["models"], rule["cases"]
    gate.require(
        isinstance(models, dict)
        and 2 <= len(models) <= (64 if automatic else 12)
        and all(
            isinstance(k, str) and k.strip() and callable(v) for k, v in models.items()
        ),
        "Supply distinct supported alternatives or use explicit manual rules",
    )
    survivors = list(models)
    evidence = []
    seen = set()
    for case, expected, source, quote in rule["anchors"]:
        data = document(Path(source))
        sources[source] = gate.digest(data)
        gate.require(
            len(quote.strip()) >= 10 and quote in data.decode("utf-8-sig"),
            "Missing independent evidence excerpt",
        )
        guesses = predict(models, case)
        survivors = [
            k for k in survivors if canonical(guesses[k]) == canonical(expected)
        ]
        evidence.append([case, expected, source, quote, guesses])
        seen.add(canonical(case))
    gate.require(evidence, "Cite at least one independent example")
    gate.require(
        isinstance(cases, list) and 1 <= len(cases) <= 256,
        "Supply a bounded challenge list",
    )
    rows = []
    for case in cases:
        key = canonical(case)
        if key in seen:
            continue
        seen.add(key)
        guesses = predict(models, case)
        remaining = {canonical(guesses[k]) for k in survivors}
        kind = (
            "unknown"
            if len(remaining) != 1
            else "challenge"
            if len(set(map(canonical, guesses.values()))) > 1
            else "control"
        )
        rows.append({"case": case, "predictions": guesses, "kind": kind})
    candidates = len(rows)
    if automatic:
        budget = rule.get("budget", 24)
        if "modes" in rule:
            axes = rule["modes"]
            gate.require(
                isinstance(axes, dict)
                and axes
                and all(
                    isinstance(key, str)
                    and key.strip()
                    and isinstance(values, list)
                    and len(values) >= 2
                    and len(scenarios.unique(values)) == len(values)
                    for key, values in axes.items()
                ),
                "Supply distinct mode choices",
            )
            modes = grid(**axes)
            gate.require(
                type(budget) is int and 3 * len(modes) <= budget <= 256,
                "Allow at least three probes per mode combination, up to 256 total",
            )
            selected = scenarios.select(rows, survivors, budget // len(modes))
            candidates *= len(modes)
            rows = [{**r, "mode": mode} for r in selected for mode in modes]
        else:
            rows = scenarios.select(rows, survivors, budget)
    gaps = []
    if not survivors:
        gaps.append("No interpretation fits the evidence")
    for kind in ("control", "challenge"):
        if not any(r["kind"] == kind for r in rows):
            gaps.append("Missing fresh " + kind)
    if any(r["kind"] == "unknown" for r in rows):
        gaps.append("Need independent evidence for competing predictions")
    # Ask for the independent example that splits the most remaining pairs.
    unresolved = [r for r in rows if r["kind"] == "unknown" and survivors]

    def splits(row):
        values = [canonical(row["predictions"][k]) for k in survivors]
        return sum(a != b for i, a in enumerate(values) for b in values[:i])

    question = max(unresolved, key=splits)["case"] if unresolved else None
    return {
        **({"generated": candidates} if automatic else {}),
        "evidence_needed": question,
        "rule": name,
        "anchors": evidence,
        "survivors": survivors,
        "probes": rows,
        "gaps": gaps,
    }


def plan(path):
    sources = {str(path): gate.digest(document(path))}
    module = runpy.run_path(str(path), init_globals={"grid": grid})
    rules = module["RULES"]
    gate.require(
        isinstance(rules, dict)
        and 1 <= len(rules) <= 32
        and all(isinstance(k, str) and k.strip() for k in rules),
        "Name 1 to 32 decisions",
    )
    decisions = [infer(k, v, sources) for k, v in rules.items()]
    gate.require(
        sum(len(r["probes"]) for r in decisions) <= 512, "Limit the total to 512 probes"
    )
    return {"sources": sources, "decisions": decisions}, module["observe"]


def run(frozen, observe):
    violations = []
    errors = []
    observations = []
    pending = []
    for decision in frozen["decisions"]:
        name = decision["rule"]
        if decision["gaps"]:
            pending.append(name)
        for row in decision["probes"]:
            if row["kind"] == "unknown":
                continue
            expected = row["predictions"][decision["survivors"][0]]
            context = {"mode": row["mode"]} if "mode" in row else {}
            try:
                extra = [copy_json(row["mode"])] if "mode" in row else []
                actual = copy_json(observe(name, copy_json(row["case"]), *extra))
            except Exception as error:  # noqa: BLE001 - record adapter failures separately
                errors.append(
                    {
                        "rule": name,
                        "case": row["case"],
                        **context,
                        "error": type(error).__name__,
                    }
                )
                continue
            record = {
                **context,
                "rule": name,
                "case": row["case"],
                "kind": row["kind"],
                "expected": expected,
                "actual": actual,
            }
            observations.append(record)
            if canonical(expected) != canonical(actual):
                violations.append(record)
    blocked = violations or errors or pending or not observations
    return {
        "status": "BLOCKED" if blocked else "PASSED",
        "runs": len(observations),
        "violations": violations,
        "errors": errors,
        "pending": pending,
        "observations": observations,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("adapter")
    lock = parser.add_mutually_exclusive_group(required=True)
    lock.add_argument("--freeze", type=Path)
    lock.add_argument("--seal", type=Path)
    args = parser.parse_args()
    path = check_adapter(args.adapter)
    if args.freeze:
        frozen, _ = plan(path)
        gate.create(args.freeze, frozen)
        print(json.dumps({"status": "FROZEN", **frozen}))
        return 0
    raw = document(args.seal)
    frozen = json.loads(raw, object_pairs_hook=gate.unique_keys)
    for source, digest in frozen["sources"].items():
        gate.require(
            gate.digest(document(Path(source))) == digest, "Changed intent input"
        )
    gate.require(str(path) in frozen["sources"], "Unknown adapter")
    current, observe = plan(path)
    gate.require(canonical(current) == canonical(frozen), "Predictions changed")
    result = run(frozen, observe)
    gate.require(
        document(args.seal) == raw
        and all(
            gate.digest(document(Path(s))) == h for s, h in frozen["sources"].items()
        ),
        "Intent inputs changed during checks",
    )
    print(json.dumps(result))
    return int(result["status"] != "PASSED")


if __name__ == "__main__":
    sys.exit(main())
