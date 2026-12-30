"""Construct testable interpretations and small challenges from independent examples."""

import re
from itertools import combinations

import gate
from handoffs import canonical


def unique(items):
    return list({canonical(x): x for x in items}.values())


def texts(seed):
    return unique(
        [
            "plain",
            "",
            " ",
            "0",
            "001",
            "1.20",
            "true",
            "null",
            "yes",
            "2024-02-29",
            "1e3",
            "é",
            "e\u0301",
            "東京",
            "a\tb",
            "a\nb",
            "a\r\nb",
            "x\n",
            "a,b",
            'a"b',
            "a: b",
            "# item",
            "a.b",
            "a[0]",
            r"a\b",
            "a|b",
            " a ",
            "a  b",
            seed + seed,
            seed.upper(),
            seed + "\n",
            " " + seed,
            seed + " ",
            seed + "é",
        ]
    )


def scalar(text):
    if text.lower() in {"true", "false", "null"}:
        return {"true": True, "false": False, "null": None}[text.lower()]
    if re.fullmatch(r"[+-]?[0-9]{1,16}", text):
        return int(text)
    if re.fullmatch(r"[+-]?[0-9]{1,16}\.[0-9]{1,8}", text):
        return float(text)
    return text


def records(seed, expected):
    records = [[], seed[:1], seed[::-1], seed * 2, seed[1:] + seed[:1]]
    for item in unique(seed)[:6]:
        records.extend([[item, item], [item, *seed, item]])
    if all(type(x) is int for x in seed):
        records.extend(
            [[0], [1], [1, 0], [2, 10, 2], [-1, 1, 0], [0, 0], [3, 3, 1], [10, 2, 1, 2]]
        )
    elif all(isinstance(x, str) for x in seed):
        records.extend(
            [
                ["a"],
                ["a", "A", "a"],
                ["", "a", ""],
                ["1", "10", "2"],
                ["é", "e\u0301"],
                ["a.b", "a", "b"],
            ]
        )
    if type(expected) is int:
        models = {
            "row count": len,
            "distinct count": lambda a: len(unique(a)),
            "nonmissing count": lambda a: sum(x is not None for x in a),
        }
        if all(type(x) is int for x in seed):
            models.update(
                {
                    "sum": sum,
                    "distinct sum": lambda a: sum(unique(a)),
                    "positive sum": lambda a: sum(x for x in a if x > 0),
                }
            )
        return models, records
    models = {
        "preserve": lambda a: a,
        "distinct": unique,
        "reverse": lambda a: a[::-1],
        "omit empty": lambda a: [x for x in a if x is not None and x != ""],
    }
    if all(type(x) is int for x in seed) or all(isinstance(x, str) for x in seed):
        models.update(
            {
                "ascending": sorted,
                "descending": lambda a: sorted(a, reverse=True),
                "sorted distinct": lambda a: sorted(unique(a)),
                "lexical": lambda a: sorted(a, key=str),
            }
        )
    return models, records


def search(seed, expected):
    needle = seed["needle"]
    gate.require(
        needle and all(isinstance(v, str) for v in seed.values()),
        "Supply a nonempty literal needle",
    )

    def positions(c):
        return [m.start() for m in re.finditer(re.escape(c["needle"]), c["text"])]

    def overlap(c):
        return [
            i for i in range(len(c["text"])) if c["text"].startswith(c["needle"], i)
        ]

    models = {
        "characters": positions,
        "overlaps": overlap,
        "bytes": lambda c: [len(c["text"][:i].encode()) for i in positions(c)],
        "first": lambda c: positions(c)[:1],
    }
    if type(expected) is int:
        models = {
            "occurrences": lambda c: len(positions(c)),
            "overlaps": lambda c: len(overlap(c)),
            "matching lines": lambda c: sum(
                c["needle"] in s for s in c["text"].split("\n")
            ),
            "ignore case": lambda c: c["text"].casefold().count(c["needle"].casefold()),
        }
    if type(expected) is bool:
        models = {
            "contains": lambda c: c["needle"] in c["text"],
            "exact": lambda c: c["needle"] == c["text"],
            "prefix": lambda c: c["text"].startswith(c["needle"]),
            "ignore case": lambda c: c["needle"].casefold() in c["text"].casefold(),
        }
    cases = []
    for n in unique([needle, "a", "aa", "é", "."]):
        for s in [
            "",
            n,
            "x" + n,
            n + n,
            n + "\n" + n,
            n + "\r\n" + n + "\n",
            "é" + n,
            "aaa",
            "A a",
            n + " " + n + "\n",
            seed["text"],
        ]:
            cases.append({"needle": n, "text": s})
    return models, cases


def generate(anchors):
    gate.require(anchors, "Provide public examples before generation")
    gate.require(
        len(anchors) <= 32,
        "Use at most 32 representative examples per generated decision",
    )
    seed, expected = anchors[0][:2]
    inputs = [a[0] for a in anchors]
    gate.require(
        all(type(x) is type(seed) for x in inputs), "Use a consistent input shape"
    )
    if isinstance(seed, str):
        models = (
            {
                "characters": len,
                "bytes": lambda s: len(s.encode()),
                "trimmed": lambda s: len(s.strip()),
            }
            if type(expected) is int
            else {
                "literal": lambda s: s,
                "trim": str.strip,
                "collapse whitespace": lambda s: " ".join(s.split()),
                "infer type": scalar,
                "normalize newlines": lambda s: s.replace("\r\n", "\n"),
            }
        )
        return models, unique([s for x in inputs[:5] for s in texts(x)])
    if isinstance(seed, list):
        gate.require(any(inputs), "Supply a populated record example")
        return records([v for x in inputs for v in x], expected)
    if isinstance(seed, dict) and set(seed) == {"text", "needle"}:
        return search(seed, expected)
    if type(seed) is int and type(expected) is bool:
        models = {}
        yes = [x for x, y, *_ in anchors if y]
        no = [x for x, y, *_ in anchors if not y]
        edges = sorted({x for n in inputs for x in (n, n - 1, n + 1)})
        for edge in edges:
            if not yes or not no or min(yes) <= max(no):
                models[f"at most {edge}"] = lambda x, e=edge: x <= e
            if not yes or not no or max(yes) >= min(no):
                models[f"at least {edge}"] = lambda x, e=edge: x >= e
        return models, [n + i for n in inputs for i in (-3, -2, -1, 0, 1, 2, 3)]
    if type(seed) is int and type(expected) is int:
        models = {}
        points = [(a[0], a[1]) for a in anchors]
        for (x, y), (u, v) in combinations([(0, 0), *points], 2):
            if x != u and (v - y) % (u - x) == 0:
                rate = (v - y) // (u - x)
                fee = y - rate * x
                models[f"rate {rate} plus {fee}"] = lambda n, r=rate, f=fee: n * r + f
        if models:
            unit = next(iter(models.values()))(1)
            models["one charge per booking"] = lambda n: unit if n else 0
        return models, unique(
            [0, 1, 2, 10] + [max(0, n + i) for n in inputs for i in (-2, -1, 1, 2, n)]
        )
    raise ValueError("Unsupported examples. Supply explicit interpretations and cases")


def select(rows, survivors, budget):
    """Prefer pair separation and preserve a control under a small budget."""
    gate.require(type(budget) is int and 3 <= budget <= 256, "Use a budget of 3 to 256")

    def differences(row):
        predictions = row["predictions"]
        return {
            (a, b)
            for a, b in combinations(predictions, 2)
            if canonical(predictions[a]) != canonical(predictions[b])
        }

    splits = [differences(r) for r in rows]
    remaining = set(combinations(survivors, 2))
    chosen = []
    covered = set()
    groups = set()
    while len(chosen) < min(budget, len(rows)):

        def score(i):
            kind = rows[i]["kind"]
            fresh = splits[i] - covered
            return (
                kind not in groups,
                len(fresh & remaining),
                len(fresh),
                kind != "unknown",
                len(splits[i]),
                -i,
            )

        i = max((i for i in range(len(rows)) if i not in chosen), key=score)
        covered.update(splits[i])
        groups.add(rows[i]["kind"])
        chosen.append(i)
    return [rows[i] for i in chosen]
