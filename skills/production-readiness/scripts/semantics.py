"""Bind public business commitments to independent observations."""

import json
import re
import runpy
from collections import Counter

import gate
from behavior import check_adapter, copy_json
from handoffs import canonical


def shape(value, depth=0):
    """Bound initial structure and omit scalar values."""
    if depth >= 8:
        return "..."
    if isinstance(value, dict):
        return {k: shape(value[k], depth + 1) for k in list(value)[:40]}
    if isinstance(value, list):
        return [shape(v, depth + 1) for v in value[:3]]
    return type(value).__name__


def document(path):
    gate.require(
        path.is_file()
        and not path.is_absolute()
        and ".." not in path.parts
        and not gate.IGNORED.intersection(path.parts)
        and gate.STATE not in path.parents,
        "Keep semantic inputs in reviewed project source",
    )
    for part in (path, *path.parents):
        gate.check_path(part)
    return path.read_bytes()


def seal(spec, brief, policy):
    data = {"api": spec, "brief": brief, "policy": check_adapter(policy)}
    return {key: gate.digest(document(path)) for key, path in data.items()}


def tokens(text):
    return {
        s.removesuffix("s")
        for s in re.findall(
            "[a-z]{3,}", re.sub("([a-z])([A-Z])", r"\1 \2", text).lower()
        )
    }


def inventory(text):
    rows = []
    for line, paragraph in enumerate(text.splitlines(), 1):
        for clause in re.split(r"(?<=[.!?])\s+", paragraph.strip()):
            if not clause or clause.startswith(("#", "~~~", "\x60\x60\x60")):
                continue
            terms = tokens(clause)
            kinds = [
                label
                for label, words in (
                    (
                        "boundary",
                        "limit minimum maximum least most exactly below above until within before after",
                    ),
                    (
                        "accounting",
                        "sum total amount unused balance cost credit quota price unit charge rate fee round split",
                    ),
                    (
                        "lifecycle",
                        "once only when unless must never cannot reject require expire allow",
                    ),
                    (
                        "reversal",
                        "return reverse refund reopen cancel restore release undo void",
                    ),
                    (
                        "identity",
                        "each unique same different per duplicate original retry",
                    ),
                )
                if terms & tokens(words)
            ]
            if re.search(r"\d", clause):
                kinds.append("quantity")
            if kinds:
                rows.append({"line": line, "text": clause, "topics": kinds})
    return rows


def witness_variants(rows, actions):
    """Use quantities next to matching field names as questions, never as answers."""
    used = set()
    for row in rows:
        for m in re.finditer(r"(?<![\w.])\d{1,7}(?![\w.])", row["text"]):
            around = row["text"][max(0, m.start() - 28) : m.end() + 28]
            for name, (route, data) in actions.items():
                for key, value in data.items():
                    if type(value) is not int or not tokens(key) & tokens(around):
                        continue
                    for n in (int(m[0]), int(m[0]) - 1, int(m[0]) + 1):
                        tag = name, key, n
                        if tag in used or n == value:
                            continue
                        used.add(tag)
                        yield name, route, {**data, key: n}, row["line"]
                        if len(used) >= 128:
                            return


class Contract:
    def __init__(self, spec, brief, policy, frozen, actions):
        self.paths = spec, brief, policy
        self.seal = seal(*self.paths)
        gate.require(
            json.loads(document(frozen), object_pairs_hook=gate.unique_keys)
            == self.seal,
            "Business inputs differ from the reviewed seal",
        )
        text = document(brief).decode("utf-8-sig")
        self.rows = inventory(text)
        self.actions = actions
        data = runpy.run_path(str(policy))
        self.rules = data["RULES"]
        gate.require(
            isinstance(self.rules, dict)
            and self.rules
            and all(
                isinstance(k, str)
                and k.strip()
                and isinstance(q, str)
                and len(q.strip()) >= 10
                and q in text
                for k, q in self.rules.items()
            ),
            "Each rule needs a literal handbook excerpt",
        )
        self.check = data["check"]
        self.reports = data.get("REPORTS", [])
        endpoints = json.loads(document(spec))["paths"]
        gate.require(
            isinstance(self.reports, list)
            and len(self.reports) <= 8
            and all(
                isinstance(p, str)
                and p.startswith("/")
                and not p.startswith("//")
                and not any(c in p for c in "{}#\\\r\n")
                and "get" in endpoints.get(p.split("?")[0], {})
                for p in self.reports
            ),
            "Use at most eight declared GET reports",
        )
        self.stories = data.get("STORIES", {})
        gate.require(
            isinstance(self.stories, dict) and len(self.stories) <= 32,
            "Too many stories",
        )
        self.hits = Counter()
        self.errors = {}
        self.invalid = {}
        self.outcomes = Counter()
        self.sources = {}

    def schedule(self, pool):
        routes = {route for route, _ in self.actions.values()}
        order = list(self.actions)
        paths = []
        for title, story in self.stories.items():
            gate.require(
                isinstance(title, str)
                and isinstance(story, list)
                and 1 <= len(story) <= 32,
                "Use named stories of one to 32 steps",
            )
            trace = []
            for route, body in story:
                gate.require(
                    route in routes and isinstance(body, dict),
                    "Use declared JSON actions",
                )
                label = f"story-{len(pool)}"
                pool[label] = route, body
                self.sources[label] = {"story": title}
                trace.append(label)
            paths.append(tuple(trace))
        # Preserve prerequisites, then challenge a business boundary.
        boundaries = []
        for base, route, body, line in witness_variants(self.rows, self.actions):
            label = f"boundary-{len(pool)}"
            pool[label] = route, body
            self.sources[label] = {"line": line, "base": base}
            i = order.index(base)
            if i < 30:
                boundaries.append(
                    tuple(order[:i]) + (label,) + tuple(order[i + 1 : min(i + 3, 32)])
                )
        return paths, boundaries

    def observe(self, seq, before, route, body, status, after, reports):
        args = copy_json([before, route, body, status, after, reports])
        try:
            checks = list(self.check(*args))
        except Exception as error:  # noqa: BLE001 - isolate user checks and block the verdict
            # A broken oracle is missing evidence, never a product discrepancy.
            self.invalid.setdefault(route, {"trace": seq, "type": type(error).__name__})
            return
        for name, expected, actual in checks:
            gate.require(
                name in self.rules and expected is not None,
                "Invalid or unknown business assertion",
            )
            self.hits[name] += 1
            self.outcomes[name, status < 300] += 1
            if canonical(expected) == canonical(actual):
                continue
            if name not in self.errors or len(seq) < len(self.errors[name]["trace"]):
                self.errors[name] = {
                    "rule": name,
                    "quote": self.rules[name],
                    "trace": seq,
                    "expected": copy_json(expected),
                    "observed": copy_json(actual),
                }

    def finish(self, result):
        gate.require(
            self.seal == seal(*self.paths), "Changed business inputs during exploration"
        )
        missed = sorted(self.rules.keys() - self.hits.keys())
        result["business"] = {
            "seal": self.seal,
            "rules": self.rules,
            "checks": dict(self.hits),
            "unexercised": missed,
            "policy_errors": self.invalid,
            "by_outcome": {
                k: {
                    "accepted": self.outcomes[k, True],
                    "rejected": self.outcomes[k, False],
                }
                for k in self.rules
            },
            "discrepancies": list(self.errors.values()),
            "origins": {k: v for k, v in self.sources.items() if k in result["inputs"]},
            "unmapped_lines": sorted(
                {
                    r["line"]
                    for r in self.rows
                    if not any(
                        q in r["text"] or r["text"] in q for q in self.rules.values()
                    )
                }
            ),
        }
        if missed or self.errors or self.invalid:
            result["status"] = "BLOCKED"
