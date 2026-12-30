"""Explore a reviewed disposable adapter without reading the history index."""

import argparse
import json
import random
import runpy
import sys
from contextlib import ExitStack
from itertools import chain, combinations, product
from pathlib import Path

import gate
from handoffs import canonical


def check_adapter(name):
    path = Path(name)
    gate.require(
        path.suffix == ".py" and not path.is_absolute(), "Use a project Python adapter"
    )
    gate.require(".." not in path.parts and path.is_file(), "Missing project adapter")
    for part in (path, *path.parents):
        gate.check_path(part)
    gate.require(
        gate.STATE not in path.parents and not gate.IGNORED.intersection(path.parts),
        "Keep the adapter in reviewed source",
    )
    return path


def copy_json(value):
    return json.loads(canonical(value))


def traces(actions, depth, budget):
    # Cover each ordered pair before sampling longer continuations.
    pairs = list(product(actions, repeat=2))
    if depth == 2:
        yield from pairs
        return
    size = len(actions) ** depth
    if size <= budget:
        yield from product(actions, repeat=depth)
        return
    rng = random.Random(0)
    seen = set()
    for pair in pairs:
        trace = pair + tuple(rng.choices(actions, k=depth - 2))
        seen.add(trace)
        yield trace
    while len(seen) < budget:
        trace = tuple(rng.choices(actions, k=depth))
        if trace not in seen:
            seen.add(trace)
            yield trace


def observe(client):
    state = client(None)
    gate.require(
        isinstance(state, dict) and state and all(isinstance(k, str) for k in state),
        "Observe a nonempty JSON object of stable business state",
    )
    return copy_json(state)


def balances(first, samples):
    """Learn candidate integer balances on baseline transitions only."""
    fields = [k for k, v in first.items() if type(v) is int]
    for a, b in combinations(sorted(fields), 2):
        if not all(type(s.get(k)) is int for s in samples for k in (a, b)):
            continue
        if len({first[a], *(s[a] for s in samples)}) < 3:
            continue
        for sign in (1, -1):
            total = first[a] + sign * first[b]
            if all(s[a] + sign * s[b] == total for s in samples):
                yield a, b, sign, total


def reversals(prefixes):
    """Find successful undo pairs that leave residue in a different context."""
    baseline = canonical(prefixes[()])
    pairs = set()
    for path, result in prefixes.items():
        if len(path) != 2 or not result[0] or not prefixes[path[:1]][0]:
            continue
        if canonical(result[1]) == baseline != canonical(prefixes[path[:1]][1]):
            pairs.add(path)
    seen = set()
    for path in sorted(prefixes, key=len):
        pair = path[-2:]
        if len(path) < 3 or pair not in pairs or pair in seen:
            continue
        before = prefixes[path[:-2]][1]
        ok, intermediate = prefixes[path[:-1]]
        done, after = prefixes[path]
        if (
            ok
            and done
            and canonical(before) != canonical(intermediate)
            and canonical(before) != canonical(after)
        ):
            seen.add(pair)
            yield {
                "kind": "conditional reversal",
                "baseline_pair": pair,
                "trace": path,
                "before": before,
                "observed": after,
            }


def boundaries(examples, actions):
    """Vary one supplied integer at a time, preserving the rest of the request."""
    gate.require(
        isinstance(examples, dict) and examples.keys() <= set(actions),
        "EXAMPLES must map action names to JSON objects",
    )
    probes = {}
    for name, data in examples.items():
        gate.require(
            isinstance(data, dict) and all(isinstance(k, str) for k in data),
            "Examples need named fields",
        )
        values = {k: v for k, v in data.items() if type(v) is int}
        for key, n in values.items():
            candidates = {0, n - 1, n + 1, *values.values()} - {n}
            for value in sorted(candidates):
                label = f"{name} [{canonical(key)}={value}]"
                gate.require(
                    label not in actions and label not in probes,
                    "Conflicting probe name",
                )
                probes[label] = (name, {**data, key: value})
                gate.require(
                    len(probes) <= 256, "Split boundary examples into smaller groups"
                )
    return probes


def explore(adapter):
    actions = adapter["ACTIONS"]
    depth, budget = adapter.get("DEPTH", 3), adapter.get("BUDGET", 128)
    gate.require(
        isinstance(actions, (list, tuple))
        and 2 <= len(actions) <= 32
        and all(isinstance(a, str) and a.strip() for a in actions)
        and len(set(actions)) == len(actions),
        "Supply 2 to 32 unique action names",
    )
    gate.require(
        type(depth) is int
        and 2 <= depth <= 12
        and type(budget) is int
        and len(actions) ** 2 <= budget <= 4096,
        "Use depth 2..12 and a budget covering every pair up to 4096",
    )
    predict = adapter.get("predict")
    reference = adapter.get("reference")
    gate.require(
        predict is None or reference is None, "Use one independent oracle per run"
    )
    issues, histories, prefixes, singles = {}, {}, {}, {}
    transitions = []
    accepted = rejected = runs = 0

    def record(kind, trace, **details):
        key = (kind, trace[-1])
        if key not in issues or len(trace) < len(issues[key]["trace"]):
            issues[key] = {"kind": kind, "trace": trace, **details}

    probes = boundaries(adapter.get("EXAMPLES", {}), actions)
    cycles = adapter.get("CYCLES", {})
    gate.require(
        isinstance(cycles, dict)
        and cycles.keys() <= set(actions)
        and all(type(n) is int and depth < n <= 256 for n in cycles.values()),
        "Use a named action and a cycle count above depth through 256",
    )
    long_runs = ((action,) * n for action, n in cycles.items())
    checkpoints = []
    for trace in chain(
        traces(actions, depth, budget), ((label,) for label in probes), long_runs
    ):
        runs += 1
        with ExitStack() as stack:
            client = stack.enter_context(adapter["fresh"]())
            before = observe(client)
            peer = None
            if reference is not None:
                peer = stack.enter_context(reference())
                gate.require(
                    peer is not client
                    and canonical(observe(peer)) == canonical(before),
                    "Reference requires an independent, equivalent baseline",
                )
            gate.require(
                canonical(prefixes.setdefault((), before)) == canonical(before),
                "Reset drift. Use isolated fixtures and normalize volatile values",
            )
            for pos, action in enumerate(trace, 1):
                path = trace[:pos]
                args = probes.get(action, (action,))
                if predict is not None:
                    expected, state = predict(copy_json(before), *copy_json(args))
                    gate.require(
                        type(expected) is bool and isinstance(state, dict) and state,
                        "Predict acceptance and a complete independent observation",
                    )
                    forecast = copy_json([expected, state])
                if peer is not None:
                    decision = peer(*copy_json(args))
                    gate.require(
                        type(decision) is bool, "Invalid reference action response"
                    )
                    forecast = [decision, observe(peer)]
                ok = client(*copy_json(args))
                gate.require(type(ok) is bool, "Actions must return True or False")
                after = observe(client)
                accepted += int(ok)
                rejected += int(not ok)
                outcome = [ok, after]
                if len(trace) > depth and (
                    pos == len(trace) or not (pos & (pos - 1)) or not (pos & (pos + 1))
                ):
                    recovered = copy_json(client.recover())
                    gate.require(
                        isinstance(recovered, dict) and recovered,
                        "Missing consumer observation",
                    )
                    same = canonical(after) == canonical(recovered)
                    checkpoints.append(
                        {"action": action, "count": pos, "matched": same}
                    )
                    if not same:
                        record(
                            "consumer divergence",
                            path,
                            expected=after,
                            observed=recovered,
                        )
                    gate.require(
                        canonical(observe(client)) == canonical(after),
                        "Consumer probe changed the original state",
                    )
                if (predict is not None or peer is not None) and canonical(
                    forecast
                ) != canonical(outcome):
                    record(
                        "model mismatch" if predict else "reference divergence",
                        path,
                        before=before,
                        expected=forecast,
                        observed=outcome,
                    )
                    # After divergence the reference starts from another state.
                    peer = None
                if not ok and canonical(before) != canonical(after):
                    record(
                        "rejection changed state", path, before=before, observed=after
                    )
                previous = prefixes.setdefault(path, outcome)
                if canonical(previous) != canonical(outcome):
                    record("unstable replay", path, previous=previous, observed=outcome)
                key = (canonical(before), action)
                prior, result = histories.setdefault(key, (path, outcome))
                if prior != path and canonical(result) != canonical(outcome):
                    record(
                        "history dependent",
                        path,
                        before=before,
                        compare=prior,
                        previous=result,
                        observed=outcome,
                    )
                if pos == 1 and ok:
                    singles[action] = after
                elif pos > 1 and ok:
                    transitions.append((path, after))
                before = after

    first = prefixes[()]
    gate.require(
        accepted and any(canonical(s) != canonical(first) for s in singles.values()),
        "No successful observable change from the baseline",
    )
    # Learned correlations are leads, never requirements on their own.
    leads = list(reversals(prefixes))
    for a, b, sign, total in balances(first, list(singles.values())):
        for path, state in transitions:
            if (
                type(state.get(a)) is int
                and type(state.get(b)) is int
                and state[a] + sign * state[b] != total
            ):
                leads.append(
                    {
                        "kind": "integer relation",
                        "fields": [a, b],
                        "sign": sign,
                        "baseline": total,
                        "trace": path,
                        "observed": [state[a], state[b]],
                    }
                )
                break
    return {
        "status": "BLOCKED" if issues else "PASSED",
        "runs": runs,
        "boundary_runs": len(probes),
        "space": len(actions) ** depth + len(probes) + len(cycles),
        "cycles": cycles,
        "checkpoints": checkpoints,
        "depth": depth,
        "accepted": accepted,
        "rejected": rejected,
        "model": predict is not None,
        "reference": reference is not None,
        "distinct_transitions": len(histories),
        "violations": list(issues.values()),
        "hypotheses": leads,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("adapter")
    args = parser.parse_args()
    path = check_adapter(args.adapter)
    sys.path.insert(0, str(Path.cwd()))
    report = explore(runpy.run_path(str(path)))
    print(json.dumps(report, allow_nan=False))
    return int(bool(report["violations"]))


if __name__ == "__main__":
    sys.exit(main())
