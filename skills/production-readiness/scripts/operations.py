"""Discover business workflows and exercise reviewed combinations on a real target."""

import argparse
import json
import re
import runpy
import sys
from itertools import combinations, product
from pathlib import Path

import gate
from behavior import check_adapter, copy_json
from handoffs import canonical
from semantics import document

# Values are logical fixtures. Only a reviewed adapter decides how to encode them.
CHANGES = {
    "control": ["A", "B"],
    "empty": [],
    "blank": [""],
    "missing": [None, "", "A"],
    "ties": ["B", "A", "B", "A"],
    "reordered": ["B", "A"],
    "numeric": ["01", "10", "2", "0"],
    "boundary": ["A", "A", "B"],
    "nested": [{"items": [], "name": "A"}, {"name": "B", "items": [1]}],
    "punctuation": ["a.b", "a,b", 'a"b', "a[0]"],
    "unicode": ["é", "e\u0301", "東京", "a"],
    "whitespace": [" a ", "a\tb", " ", "a\nb"],
    "line endings": ["A\r\nB", "A\nB", "B\n"],
    "case": ["a", "A", "Aa"],
}
FAMILIES = {
    "create": (
        "create register add deliver delivery receive insert import submit book reserve purchase charge",
        "ties missing blank boundary numeric nested",
    ),
    "reverse": (
        "cancel undo refund return remove delete restore reverse rollback reopen revoke correct retry",
        "reordered ties empty missing boundary",
    ),
    "reconcile": (
        "reconcile verify compare match unmatched duplicate unique receipt transfer stock",
        "ties missing empty reordered case numeric",
    ),
    "aggregate": (
        "sum count total aggregate group average distinct window running balance rollup",
        "missing blank ties empty boundary reordered numeric",
    ),
    "order": (
        "sort order rank first last limit top page offset sequence",
        "ties numeric reordered missing case unicode boundary",
    ),
    "filter": (
        "filter select include exclude search find match pattern ignore list glob",
        "empty case unicode punctuation blank boundary line_endings whitespace",
    ),
    "convert": (
        "convert encode decode parse serialize format render export import json csv yaml xml transform",
        "nested punctuation blank missing numeric unicode whitespace line_endings",
    ),
    "edit": (
        "edit replace update merge join rename copy move map split combine",
        "nested missing ties empty reordered punctuation blank",
    ),
    "report": (
        "report summary display print output status show quiet inventory read",
        "empty blank boundary ties line_endings unicode",
    ),
}
FLAG = re.compile(r"(?<![\w-])--?[a-zA-Z][\w-]*")
WORDS = re.compile(r"[a-zA-Z]{3,}")


def words(text):
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    return {
        re.sub(r"ies$", "y", s.lower()).removesuffix("s") for s in WORDS.findall(text)
    }


def followups(operations, routes):
    """Prefer explicit response links. Also suggest same-resource readback."""
    ids = {
        spec.get("operationId"): key
        for key, (_, spec) in routes.items()
        if spec.get("operationId")
    }
    for key, (path, spec) in routes.items():
        related = {}
        if not key.startswith("GET "):
            resource = path.split("/{")[0]
            for other, (target, _) in routes.items():
                if (
                    other.startswith("GET ")
                    and target.split("/{")[0] == resource
                    and resource
                ):
                    related[other] = "resource readback"
        for status, response in spec.get("responses", {}).items():
            if not str(status).startswith("2"):
                continue
            for link in response.get("links", {}).values():
                target = ids.get(link.get("operationId"))
                if target and target != key:
                    related[target] = "response link"
        if related:
            operations[key]["followups"] = related


def discover(files):
    operations = {}
    options = {}
    routes = {}
    for filename in files:
        data = document(Path(filename)).decode("utf-8-sig")
        if filename.endswith(".json"):
            api = json.loads(data, object_pairs_hook=gate.unique_keys)
            for path, methods in api.get("paths", {}).items():
                for method, spec in methods.items():
                    if method not in ("get", "post", "put", "patch", "delete"):
                        continue
                    key = method.upper() + " " + path
                    gate.require(
                        key not in routes, "Use separate scans for duplicate API routes"
                    )
                    routes[key] = (path, spec)
                    text = " ".join(
                        [
                            {
                                "post": "create",
                                "get": "read",
                                "put": "replace",
                                "patch": "update",
                                "delete": "remove",
                            }[method],
                            path,
                            spec.get("operationId", ""),
                            spec.get("summary", ""),
                            spec.get("description", ""),
                        ]
                    )
                    operations[key] = (text, filename)
                    for param in methods.get("parameters", []) + spec.get(
                        "parameters", []
                    ):
                        if param.get("in") != "query":
                            continue
                        schema = param.get("schema", {})
                        values = schema.get("enum") or (
                            [False, True] if schema.get("type") == "boolean" else []
                        )
                        if values:
                            options[key + " " + param["name"]] = (
                                text,
                                filename,
                                values,
                                key,
                            )
            continue
        for i, raw in enumerate(data.splitlines(), 1):
            line = raw.strip()[:600]
            if not line:
                continue
            ref = f"{filename}:{i}"
            flags = FLAG.findall(line)
            definition = line.startswith("-") and flags and FLAG.match(line)
            if definition:
                head = re.split(r"\s{2,}", line)[0]
                names = FLAG.findall(head)
                flag = next((f for f in names if f.startswith("--")), names[0])
                values = re.search(r"[\{<\[]([\w-]+(?:[,|][\w-]+)+)[\}>\]]", head)
                options[flag] = (
                    line,
                    ref,
                    re.split("[,|]", values[1]) if values else [False, True],
                    None,
                )
                continue
            if (
                not any(words(line) & words(v[0]) for v in FAMILIES.values())
                and not flags
            ):
                continue
            if (
                filename.lower().endswith(".md")
                or flags
                or re.match(r"^\w[\w-]*\s{2,}", line)
            ):
                operations[ref] = (line, ref)
    result = {}
    for key, (line, ref) in operations.items():
        tokens = words(line)
        groups = [k for k, (terms, _) in FAMILIES.items() if tokens & words(terms)]
        changes = list(
            dict.fromkeys(
                ["control"]
                + [
                    c.replace("_", " ")
                    for g in groups or ["report"]
                    for c in FAMILIES[g][1].split()
                ]
            )
        )
        flags = FLAG.findall(line)
        ranked = []
        for name, (description, origin, values, scope) in options.items():
            if scope and scope != key:
                continue
            stop = {
                "the",
                "and",
                "for",
                "when",
                "with",
                "that",
                "will",
                "from",
                "use",
                "each",
                "are",
                "this",
                "only",
                "file",
                "all",
                "can",
                "output",
            }
            score = 10 * int(name in flags or scope == key) + len(
                (tokens & words(description)) - stop
            )
            if not score and any(
                words(description) & words(FAMILIES[g][0]) for g in groups
            ):
                score = 1
            if score:
                ranked.append((score, name, origin, values))
        ranked.sort(key=lambda r: (-r[0], r[1]))
        result[key] = {
            "source": ref,
            "operation": line,
            "families": groups,
            "changes": changes,
            "options": {n: {"source": o, "values": v} for _, n, o, v in ranked[:12]},
        }
    followups(result, routes)
    for work in result.values():
        work["suggested_pairs"] = list(combinations(list(work["options"])[:4], 2))
    return result


def priorities(works):
    """Prefer cross-step obligations and new families over repeated descriptions."""
    seen = set()
    ranked = []
    remaining = dict(works)
    while remaining and len(ranked) < 12:

        def score(key):
            w = remaining[key]
            groups = set(w["families"])
            public = w["source"].lower().split(":")[0].endswith((".md", ".json"))
            return (
                bool(groups - seen),
                public,
                len(groups - seen),
                len(groups),
                bool(w["options"]),
            )

        key = max(remaining, key=score)
        work = remaining.pop(key)
        ranked.append(
            {
                "id": key,
                "new_families": sorted(set(work["families"]) - seen),
                "interactions": work["suggested_pairs"],
            }
        )
        seen.update(work["families"])
    return ranked


def design(work, binding):
    allowed = binding.get("options", {})
    if allowed == "suggested":
        allowed = {k: True for k in list(work["options"])[:4]}
    gate.require(
        isinstance(allowed, dict)
        and len(allowed) <= 10
        and set(allowed) <= work["options"].keys(),
        "Review discovered options",
    )
    axes = {}
    for key, values in allowed.items():
        values = work["options"][key]["values"] if values is True else values
        gate.require(
            isinstance(values, list)
            and 2 <= len(values) <= 6
            and len(set(map(canonical, values))) == len(values),
            "Use distinct reviewed values",
        )
        axes[key] = values
    skip = binding.get("exclude", [])
    gate.require(
        isinstance(skip, list)
        and set(skip) <= set(work["changes"])
        and "control" not in skip,
        "Invalid exclusions",
    )
    changes = [v for v in work["changes"] if v not in skip]
    defaults = {k: v[0] for k, v in axes.items()}
    variants = [defaults]
    for size in (1, 2):
        for keys in combinations(axes, size):
            for values in product(*(axes[k][1:] for k in keys)):
                variants.append({**defaults, **dict(zip(keys, values, strict=True))})
    blocked = binding.get("incompatible", [])
    gate.require(
        isinstance(blocked, list)
        and all(
            isinstance(b, dict)
            and b
            and all(k in axes and v in axes[k] for k, v in b.items())
            for b in blocked
        ),
        "Invalid incompatible option set",
    )
    variants = [
        v
        for v in variants
        if not any(all(v[k] == x for k, x in b.items()) for b in blocked)
    ]
    gate.require(
        all(
            any(v[k] == value for v in variants)
            for k, values in axes.items()
            for value in values
        ),
        "Exclusions prevent exercising an option value",
    )
    gate.require(
        defaults in variants and len(changes) > 1,
        "Need a control and a distinct transformation",
    )
    budget = binding.get("budget", 32)
    gate.require(type(budget) is int and 2 <= budget <= 256, "Use 2 to 256 probes")
    probes = []
    # Cover each transformation on defaults and each option pair on the control.
    # Rotate changes across configurations before repeating a pair.
    pairs = [("control", defaults)]
    for i in range(1, max(len(changes), len(variants))):
        if i < len(changes):
            pairs.append((changes[i], defaults))
        if i < len(variants):
            pairs.append(("control", variants[i]))
    for offset in range(len(changes) - 1):
        for i, v in enumerate(variants[1:]):
            pairs.append((changes[1 + (i + offset) % (len(changes) - 1)], v))
            if len(pairs) >= budget:
                break
        if len(pairs) >= budget:
            break
    for change, mode in pairs[:budget]:
        probes.append({"change": change, "values": CHANGES[change], "options": mode})
    follow = binding.get("follow", [])
    if follow == "suggested":
        follow = list(work.get("followups", {}))
    gate.require(
        isinstance(follow, list)
        and len(follow) == len(set(follow))
        and set(follow) <= work.get("followups", {}).keys(),
        "Select discovered followups",
    )
    if follow:
        gate.require(
            len(probes) * (1 + len(follow)) <= 256,
            "Reduce the budget or selected followups",
        )
        probes.extend(
            [{**probe, "follow": target} for target in follow for probe in probes]
        )
    return {
        "possible": len(changes) * len(variants) * (1 + len(follow)),
        "excluded": skip,
        "probes": probes,
        "missing_changes": [
            c for c in changes if not any(p["change"] == c for p in probes)
        ],
        "missing_modes": [
            v for v in variants if not any(p["options"] == v for p in probes)
        ],
    }


def plan(files, adapter):
    sources = {str(p): gate.digest(document(Path(p))) for p in [*files, adapter]}
    works = discover(files)
    module = runpy.run_path(str(adapter))
    bindings = module["BINDINGS"]
    gate.require(
        isinstance(bindings, dict) and bindings and set(bindings) <= works.keys(),
        "Bind discovered workflow IDs",
    )
    selected = {}
    for key, binding in bindings.items():
        gate.require(
            isinstance(binding, dict)
            and set(binding)
            <= {"options", "exclude", "incompatible", "budget", "follow"},
            "Unknown binding setting",
        )
        selected[key] = {
            "operation": works[key]["operation"],
            **({"followups": works[key]["followups"]} if "follow" in binding else {}),
            **design(works[key], binding),
        }
    gate.require(
        sum(len(r["probes"]) for r in selected.values()) <= 512, "Limit checks to 512"
    )
    return {
        "sources": sources,
        "selected": selected,
        "unbound": sorted(works.keys() - bindings.keys()),
    }, module["check"]


def run(frozen, check):
    errors = []
    violations = []
    observations = []
    pending = []
    for key, work in frozen["selected"].items():
        if work["missing_modes"] or work["missing_changes"]:
            pending.append(key)
        for probe in work["probes"]:
            record = {"id": key, **probe}
            try:
                pair = check(key, copy_json(probe))
                gate.require(
                    isinstance(pair, (list, tuple)) and len(pair) == 2,
                    "Return expected and actual",
                )
                expected, actual = copy_json(pair)
            except Exception as error:  # noqa: BLE001 - preserve failed checks
                errors.append({**record, "error": type(error).__name__})
                continue
            outcome = {**record, "expected": expected, "actual": actual}
            observations.append(outcome)
            if canonical(expected) != canonical(actual):
                violations.append(outcome)
    return {
        "status": "BLOCKED" if violations or errors or pending else "PASSED",
        "runs": len(observations),
        "violations": violations,
        "observations": observations,
        "errors": errors,
        "pending": pending,
        "unbound": frozen["unbound"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("files", nargs="+")
    parser.add_argument("--adapter")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--freeze", type=Path)
    group.add_argument("--seal", type=Path)
    args = parser.parse_args()
    if not args.adapter and not (args.freeze or args.seal):
        works = discover(args.files)
        print(
            json.dumps(
                {
                    "status": "DISCOVERY",
                    "priorities": priorities(works),
                    "operations": works,
                }
            )
        )
        return 0
    if not args.adapter or not (args.freeze or args.seal):
        parser.error("Supply --adapter with --freeze or --seal")
    adapter = check_adapter(args.adapter)
    if args.freeze:
        frozen, _ = plan(args.files, adapter)
        gate.create(args.freeze, frozen)
        print(json.dumps({"status": "FROZEN", **frozen}))
        return 0
    raw = document(args.seal)
    frozen = json.loads(raw, object_pairs_hook=gate.unique_keys)
    sources = {str(p): gate.digest(document(Path(p))) for p in [*args.files, adapter]}
    gate.require(frozen["sources"] == sources, "Changed discovery inputs")
    current, check = plan(args.files, adapter)
    gate.require(canonical(current) == canonical(frozen), "Changed operation plan")
    result = run(frozen, check)
    gate.require(
        raw == document(args.seal)
        and all(gate.digest(document(Path(k))) == v for k, v in sources.items()),
        "Changed operation inputs",
    )
    print(json.dumps(result, allow_nan=False))
    return int(result["status"] != "PASSED")


if __name__ == "__main__":
    sys.exit(main())
