"""Learn a bounded transition model from a disposable loopback JSON service."""

import argparse
import json
import os
import random
import socket
import subprocess
import sys
import tempfile
import time
from collections import Counter, defaultdict
from contextlib import contextmanager
from http.client import HTTPConnection
from itertools import combinations
from pathlib import Path

import gate
import semantics
from behavior import boundaries
from handoffs import canonical


def sample(schema, spec, depth=0):
    if depth > 8:
        raise ValueError("Recursive schema")
    if "$ref" in schema:
        ref = schema["$ref"]
        if not ref.startswith("#/components/schemas/"):
            raise ValueError("Only local schema references are supported")
        return sample(
            spec["components"]["schemas"][ref.split("/")[-1]], spec, depth + 1
        )
    for field in ("example", "default", "const"):
        if field in schema:
            return schema[field]
    if schema.get("enum"):
        return schema["enum"][0]
    if "properties" in schema or schema.get("type") == "object":
        return {
            k: sample(v, spec, depth + 1)
            for k, v in schema.get("properties", {}).items()
            if not v.get("readOnly")
        }
    if schema.get("type") == "array":
        return [sample(schema["items"], spec, depth + 1)]
    if schema.get("type") in ("integer", "number"):
        return schema.get("minimum", 1)
    if schema.get("type") == "boolean":
        return True
    if schema.get("type") == "string":
        return "sample"
    raise ValueError("No usable example")


def inventory(spec, reader=None):
    routes = spec["paths"]
    actions, omitted, reads = {}, [], []
    for path, item in routes.items():
        if (
            not path.startswith("/")
            or path.startswith("//")
            or any(c in path for c in "{}?#\\\r\n")
        ):
            omitted.append(path)
            continue
        if "get" in item:
            reads.append(path)
        for method in ("patch", "put", "delete"):
            if method in item:
                omitted.append(method.upper() + " " + path)
        if "post" not in item:
            continue
        post = item["post"]
        try:
            media = (
                post.get("requestBody", {})
                .get("content", {})
                .get("application/json", {})
            )
            bodies = [
                v["value"] for v in media.get("examples", {}).values() if "value" in v
            ]
            if "example" in media:
                bodies.insert(0, media["example"])
            if not bodies:
                bodies = [
                    sample(media["schema"], spec) if "requestBody" in post else {}
                ]
            if not all(isinstance(v, dict) for v in bodies):
                raise ValueError("Expected object examples")
        except (ValueError, KeyError):
            omitted.append("POST " + path)
            continue
        for i, body in enumerate(bodies):
            actions[(path, i)] = body
    if reader is None:
        reader = (
            "/state" if "/state" in reads else reads[0] if len(reads) == 1 else None
        )
    if reader is not None:
        gate.require(reader in reads, "Select a declared GET route")
    # Give each route one turn before allocating more examples.
    ordered = sorted(actions, key=lambda item: item[1])
    return (
        reader,
        {f"a{i}": (key[0], actions[key]) for i, key in enumerate(ordered)},
        omitted,
    )


def request(port, path, body=None, report=False):
    conn = HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        if body is None:
            conn.request("GET", path)
        else:
            conn.request(
                "POST", path, canonical(body), {"Content-Type": "application/json"}
            )
        response = conn.getresponse()
        data = response.read(2_000_001)
        gate.require(len(data) <= 2_000_000, "Response too large")
        if body is None:
            gate.require(response.status == 200, "Observation failed")
            state = json.loads(data, object_pairs_hook=gate.unique_keys)
            if report:
                return state
            gate.require(
                isinstance(state, dict) and state, "Select a business state object"
            )
            return state
        gate.require(
            200 <= response.status < 300
            or response.status in (400, 404, 409, 422)
            or response.status >= 500,
            f"Unexpected HTTP {response.status} on {path}",
        )
        return response.status
    finally:
        conn.close()


@contextmanager
def deploy(command, folder, reader, report=False):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    argv = [
        s.replace("{port}", str(port)).replace("{root}", str(Path.cwd()))
        for s in command
    ]
    process = subprocess.Popen(
        argv,
        cwd=folder,
        env={**os.environ, "PORT": str(port)},
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        stdin=subprocess.DEVNULL,
    )
    try:
        deadline = time.monotonic() + 10
        while True:
            gate.require(process.poll() is None, "Service exited before discovery")
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=0.05):
                    pass
                break
            except (ConnectionRefusedError, TimeoutError):
                gate.require(time.monotonic() < deadline, "Service startup timeout")
                time.sleep(0.01)
        yield port, request(port, reader, report=report)
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(3)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


def metrics(state):
    """Extract integer fields, collection sizes and totals over record fields."""
    out = {}

    def visit(node, path):
        if type(node) is int:
            out[path] = node
        elif isinstance(node, (list, dict)) and len(path) < 5:
            values = list(node.values()) if isinstance(node, dict) else node
            out[(*path, "#count")] = len(values)
            if values and all(type(v) is int for v in values):
                out[(*path, "#sum")] = sum(values)
            if values and all(isinstance(v, dict) for v in values):
                for key in sorted(values[0]):
                    if all(type(row.get(key)) is int for row in values):
                        out[(*path, "#sum", key)] = sum(row[key] for row in values)
            if isinstance(node, dict) and len(node) <= 40:
                for key in sorted(node):
                    visit(node[key], (*path, key))

    visit(state, ())
    return out


def infer(samples):
    # Learn on distinct early states, challenge on disjoint subsequent ones.
    rows = list(samples.values())
    split = min(32, max(4, len(rows) // 3))
    if len(rows) <= split:
        return [], 0
    train = rows[:split]
    fields = sorted(set.intersection(*(set(m) for _, m in train)))
    varying = [k for k in fields if len({m[k] for _, m in train}) >= 3][:96]
    leads = []
    tested = 0
    for x, y in combinations(varying, 2):
        for sign in (-1, 1):
            totals = {m[x] + sign * m[y] for _, m in train}
            if len(totals) != 1:
                continue
            total = totals.pop()
            test = [(seq, m) for seq, m in rows[split:] if x in m and y in m]
            if not test:
                continue
            tested += 1
            for seq, m in test:
                if m[x] + sign * m[y] != total:
                    leads.append(
                        {
                            "fields": [x, y],
                            "sign": sign,
                            "constant": total,
                            "support": split,
                            "trace": seq,
                            "observed": [m[x], m[y]],
                        }
                    )
                    break
    return sorted(leads, key=lambda r: len(r["trace"]))[:20], tested


def changed(a, b):
    return sorted(
        k
        for k in a.keys() | b.keys()
        if k not in a or k not in b or canonical(a[k]) != canonical(b[k])
    )


def sequence_key(actions, state):
    # An ordered counter is useful only if it also occurs on the read side.
    for field, start in sorted(state.items()):
        if type(start) is not int:
            continue
        values = [data.get(field) for _, data in actions.values()]
        if all(type(n) is int for n in values) and sorted(values) == list(
            range(start, start + len(values))
        ):
            return field
    return None


def followups(actions, counter, origin, before, after):
    """Retarget existing commands to records affected by a successful edit."""
    if after.get(counter) != before.get(counter) + 1:
        return
    changed_ids = {}
    for key, records in after.items():
        previous = before.get(key)
        if not isinstance(records, dict) or not isinstance(previous, dict):
            continue
        for entry in changed(records, previous):
            if not isinstance(records.get(entry), dict):
                continue
            base = origin.get(key)
            restored = isinstance(base, dict) and records[entry] == base.get(entry)
            changed_ids[entry] = changed_ids.get(entry, False) or restored
    for name, (route, body) in actions.items():
        for field, old in body.items():
            if not isinstance(old, str):
                continue
            for entry, restored in changed_ids.items():
                if entry == old or not any(
                    isinstance(collection, dict)
                    and isinstance(collection.get(old), dict)
                    and isinstance(collection.get(entry), dict)
                    for collection in after.values()
                ):
                    continue
                yield (
                    restored,
                    name,
                    route,
                    {**body, field: entry, counter: after[counter]},
                )


def learn(reader, actions, command, budget, restart, contract=None):
    names = list(actions)
    gate.require(
        reader and 2 <= len(names) <= budget <= 512,
        "Need a GET observation, two actions and enough budget (maximum 512)",
    )
    gate.require("{port}" in command, "Pass {port} as a separate launch argument")
    rng = random.Random(0)
    samples, observed, edges, failures = {}, {}, {}, {}
    effects = defaultdict(set)
    counts = Counter()
    pending = [(k,) for k in names]
    # Preserve documented order as one candidate journey, even across refusals.
    pending.extend(tuple(names[i : i + 12]) for i in range(0, len(names), 12))
    probes = {}
    for name, (route, body) in actions.items():
        for label, (_, data) in boundaries({name: body}, names).items():
            probes[label] = (route, data)
    pool = {**actions, **probes}
    if contract:
        stories, challenges = contract.schedule(pool)
        gate.require(
            len(stories) + len(pending) <= budget - 1,
            "Increase budget for the policy stories",
        )
        pending.extend(stories)
        rng.shuffle(challenges)
    pairs = [(a, b) for a in names for b in names]
    rng.shuffle(pairs)
    variants = list(probes)
    rng.shuffle(variants)
    baseline = None
    counter = None
    ordered = ()
    branches = []
    expanded = set()
    reached = []
    graph = []
    numbers = {}
    runs = 0
    seen = set()

    def save(kind, seq, **extra):
        key = kind, seq[-1]
        if key not in failures or len(seq) < len(failures[key]["trace"]):
            failures[key] = {"kind": kind, "trace": seq, **extra}

    def remember(state, seq):
        h = gate.digest(canonical(state).encode())
        if h not in samples:
            numbers[h] = len(samples)
            samples[h] = seq, metrics(state)
            if seq and len(seq) < 10:
                reached.append(seq)
        return h

    stop_at = time.monotonic() + 550
    for attempt in range(budget * 8):
        if runs >= budget:
            break
        if pending:
            trace = pending.pop(0)
        elif contract and challenges and attempt % 3 == 1:
            trace = challenges.pop()
        elif branches and attempt % 2 == 0:
            _, prefix, base, route, data = branches.pop()
            label = f"{base} variant {len(pool)}"
            pool[label] = route, data
            trace = prefix + (label,)
        elif variants and attempt % 4 == 0:
            trace = (variants.pop(),)
        elif pairs and (attempt % 3 == 0 or not reached):
            trace = pairs.pop()
        elif reached:
            prefix = rng.choice(reached)
            # Prefer unexplored actions at a reachable state.
            choices = [n for n in names if prefix + (n,) not in seen]
            trace = prefix + tuple(
                rng.sample(choices or names, min(3, len(choices or names)))
            )
        else:
            break
        if trace in seen:
            continue
        seen.add(trace)
        runs += 1
        with tempfile.TemporaryDirectory() as folder:
            with deploy(command, folder, reader) as (port, before):
                key = remember(before, ())
                if baseline is None:
                    baseline = key
                    origin = before
                    counter = sequence_key(actions, before)
                    if counter and len(names) <= 24:
                        ordered = tuple(
                            sorted(names, key=lambda n: actions[n][1][counter])
                        )
                        if ordered not in pending:
                            pending.insert(len(names) - 1, ordered)
                gate.require(
                    key == baseline,
                    "Unstable initial state. Normalize volatile fields with a reviewed adapter",
                )
                for pos, name in enumerate(trace, 1):
                    gate.require(
                        time.monotonic() < stop_at,
                        "Time limit. Reduce the model budget",
                    )
                    seq = trace[:pos]
                    route, data = pool[name]
                    status = request(port, route, data)
                    after = request(port, reader)
                    if contract:
                        reports = {
                            path: request(port, path, report=True)
                            for path in contract.reports
                        }
                        contract.observe(
                            seq, before, route, data, status, after, reports
                        )
                    target = remember(after, seq)
                    delta = changed(before, after)
                    ok = status < 300
                    if status >= 500:
                        save("server error", seq, status=status)
                    if ok and counter and seq == ordered[:pos] and seq not in expanded:
                        expanded.add(seq)
                        for restored, base, url, payload in followups(
                            actions, counter, origin, before, after
                        ):
                            branches.append((restored, seq, base, url, payload))
                        branches.sort(key=lambda x: (x[0], len(x[1])))
                        branches = branches[-budget:]
                    counts[name, ok] += 1
                    effects[name].update(delta)
                    if not ok and delta:
                        save(
                            "rejected edit changed observation",
                            seq,
                            status=status,
                            fields=delta,
                        )
                    if (key, name) not in observed:
                        graph.append([numbers[key], name, status, numbers[target]])
                    prior = observed.setdefault((key, name), (seq, status, target))
                    if prior[1:] != (status, target):
                        save(
                            "same observation different transition",
                            seq,
                            compare=prior[0],
                            codes=[prior[1], status],
                        )
                    if pos > 1 and name in actions:
                        initial = observed.get((baseline, name))
                        if initial and (initial[1] < 300) != ok:
                            direction = "enabled" if ok else "disabled"
                            edge = name, direction
                            if edge not in edges or len(seq) < len(edges[edge]):
                                edges[edge] = seq
                    before, key = after, target
            if restart:
                with deploy(command, folder, reader) as (_, recovered):
                    delta = changed(before, recovered)
                    if delta:
                        save("restart changed observation", trace, fields=delta)
    unreached = sorted(
        {path for path, _ in actions.values()}
        - {path for label, (path, _) in pool.items() if counts[label, True]}
    )
    suggestions, tested = infer(samples)
    accepted = sum(n for (_, ok), n in counts.items() if ok)
    gate.require(
        accepted and any(s < 300 and a != b for a, _, s, b in graph),
        "No observable successful exploration. Check examples and reader",
    )
    return {
        "status": "BLOCKED" if failures or unreached else "PASSED",
        "unreached": unreached,
        "runs": runs,
        "states": len(samples),
        "transitions": graph,
        "sequence_field": counter,
        "distinct_transitions": len(observed),
        "accepted": accepted,
        "rejected": sum(counts.values()) - accepted,
        "operations": {
            name: {
                "accepted": counts[name, True],
                "rejected": counts[name, False],
                "changed": sorted(effects[name]),
            }
            for name in names
        },
        "contexts": [
            {"action": k, "effect": kind, "trace": v} for (k, kind), v in edges.items()
        ],
        "inputs": {
            k: v for k, v in pool.items() if (k, True) in counts or (k, False) in counts
        },
        "violations": list(failures.values()),
        "hypotheses": suggestions,
        "relations_tested": tested,
        "restart": restart,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--reader")
    parser.add_argument("--brief", type=Path)
    parser.add_argument("--shape", action="store_true")
    parser.add_argument("--policy", type=Path)
    lock = parser.add_mutually_exclusive_group()
    lock.add_argument("--freeze", type=Path)
    lock.add_argument("--seal", type=Path)
    parser.add_argument("--budget", type=int, default=192)
    parser.add_argument("--restart", action="store_true")
    args, command = sys.argv[1:], []
    if "--" in args:
        i = args.index("--")
        args, command = args[:i], args[i + 1 :]
    options = parser.parse_args(args)
    if "--" in sys.argv[1:] and not command:
        parser.error("Missing launch command")
    spec = json.loads(options.spec.read_bytes(), object_pairs_hook=gate.unique_keys)
    reader, actions, omitted = inventory(spec, options.reader)
    result = {
        "reader": reader,
        "actions": actions,
        "omitted": omitted,
        "status": "DISCOVERY",
    }
    if options.brief:
        text = semantics.document(options.brief).decode("utf-8-sig")
        result["obligations"] = semantics.inventory(text)
    if options.shape:
        if (
            not reader
            or "{port}" not in command
            or options.policy
            or options.freeze
            or options.seal
        ):
            parser.error("Shape preview needs a reader and launcher without a policy")
        with (
            tempfile.TemporaryDirectory() as folder,
            deploy(command, folder, reader, report=True) as (_, state),
        ):
            print(
                json.dumps(
                    {
                        "status": "PREVIEW",
                        "reader": reader,
                        "shape": semantics.shape(state),
                    }
                )
            )
        return 0
    contract = None
    if options.freeze or options.policy or options.seal or (command and options.brief):
        if not options.brief or not options.policy:
            parser.error("Supply --brief and --policy")
        if options.freeze and not command:
            gate.create(
                options.freeze,
                semantics.seal(options.spec, options.brief, options.policy),
            )
            result["status"] = "FROZEN"
        elif options.seal and command:
            contract = semantics.Contract(
                options.spec, options.brief, options.policy, options.seal, actions
            )
        else:
            parser.error("Freeze without a launcher, or run with --seal and a launcher")
    if command:
        result.update(
            learn(reader, actions, command, options.budget, options.restart, contract)
        )
        if contract:
            contract.finish(result)
    print(json.dumps(result, allow_nan=False))
    return int(result["status"] == "BLOCKED")


if __name__ == "__main__":
    sys.exit(main())
