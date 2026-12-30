"""Read-only retrieval over normalized terms from upstream bug-fix entries."""

import json
import re
from collections import Counter
from functools import lru_cache
from math import log
from pathlib import Path

from gate import require, unique_keys

ROOT = Path(__file__).resolve().parents[1] / "knowledge"
INDEX = ROOT / "history.json"
CARDS = ROOT / "experiments.json"
FAILURES = ROOT / "failures.json"


def words(text):
    return set(re.findall(r"[a-z][a-z0-9_]{2,43}", text.lower()))


def validate(index, cards):
    sources = index["sources"]
    require(sources and cards and index["cases"], "Empty history")
    for path in sources.values():
        require(
            re.fullmatch(r"[\w.-]+/[\w.-]+/[\w.-]+/[\w./-]+", path)
            and ".." not in path.split("/"),
            "Invalid release path",
        )
    cases = {}
    counts = Counter()
    seen = set()
    for key, line, ticket, tags in index["cases"]:
        ref = f"{key}:{line}"
        require(
            key in sources
            and type(line) is int
            and line > 0
            and ref not in cases
            and re.fullmatch(r"\d*", ticket)
            and len(tags) >= 3
            and tags == sorted(set(tags))
            and all(re.fullmatch("[a-z][a-z0-9_]{2,43}", t) for t in tags)
            and tuple(tags) not in seen,
            "Invalid historical reference",
        )
        seen.add(tuple(tags))
        repo, project, tag, file = sources[key].split("/", 3)
        url = f"https://github.com/{repo}/{project}/blob/{tag}/{file}#L{line}"
        cases[ref] = (project.lower(), url, set(tags))
        counts.update(tags)
    seen.clear()
    for name, ref, triggers, probe in cards:
        require(
            re.fullmatch(r"[a-z][a-z0-9.-]+", name)
            and name not in seen
            and ref in cases
            and words(triggers)
            and len(probe) >= 40,
            "Invalid experiment",
        )
        seen.add(name)
    return cases, cards, {t: log(1 + len(cases) / n) for t, n in counts.items()}


@lru_cache(maxsize=1)
def load():
    return validate(
        *(
            json.loads(path.read_bytes(), object_pairs_hook=unique_keys)
            for path in (INDEX, CARDS)
        )
    )


def validate_failures(data):
    known = {r[0] for r in load()[1]}
    commits = set()
    rows = []
    for project, group in data.items():
        repo = group["repository"]
        require(
            words(project)
            and re.fullmatch(r"[\w.-]+/[\w.-]+", repo)
            and ".." not in repo
            and group["records"],
            "Invalid project",
        )
        for record in group["records"]:
            name, sha = record["id"], record["sha"]
            path = record["file"]
            require(
                re.fullmatch("[a-z]+[.][a-z0-9.-]+", name)
                and name not in known
                and re.fullmatch("[a-f0-9]{40}", sha)
                and sha not in commits
                and path
                and not path.startswith("/")
                and "\\" not in path
                and ".." not in path.split("/")
                and len(words(record["terms"])) >= 3
                and len(record["failure"]) >= 25
                and len(record["probe"]) >= 55,
                "Invalid fix " + name,
            )
            commits.add(sha)
            known.add(name)
            rows.append(
                {
                    "project": project,
                    "source": f"https://github.com/{repo}/commit/{sha}",
                    "id": name,
                    "file": path,
                    "failure": record["failure"],
                    "probe": record["probe"],
                    "terms": record["terms"],
                }
            )
    require(rows, "Empty fixes")
    return rows


@lru_cache(maxsize=1)
def failures():
    return validate_failures(
        json.loads(FAILURES.read_bytes(), object_pairs_hook=unique_keys)
    )


def corroborate(keys, evidence):
    """Retain the strongest single file and its first occurrence per term."""
    matches = {}
    for word in sorted(keys):
        refs = evidence[word]
        if isinstance(refs, str):
            refs = {refs.rsplit(":", 1)[0]: refs}
        for path, ref in refs.items():
            matches.setdefault(path, {})[word] = ref
    return max(matches.values(), key=len, default={})


def concepts(text):
    # Compare ordinary inflections without modifying literal release searches.
    terms = words(text)
    return {
        re.sub(r"(?:ing|ed|s)$", "", w).removesuffix("e") if len(w) > 4 else w
        for w in terms
        if w
        not in {
            "the",
            "and",
            "with",
            "before",
            "after",
            "from",
            "into",
            "use",
            "using",
            "compare",
            "check",
            "verify",
            "each",
            "both",
            "same",
            "one",
            "two",
            "first",
            "last",
            "for",
            "that",
            "when",
            "out",
            "then",
            "every",
            "new",
            "only",
            "through",
            "return",
            "against",
            "test",
            "include",
            "including",
            "why",
            "does",
            "which",
            "what",
            "how",
            "can",
            "not",
            "our",
            "appear",
            "are",
            "could",
            "may",
            "should",
            "will",
            "still",
            "while",
            "between",
            "during",
            "about",
            "more",
            "than",
            "also",
            "must",
            "even",
            "would",
            "without",
            "its",
            "has",
            "have",
            "but",
            "keep",
            "all",
            "where",
            "they",
            "get",
        }
    }


def search(query, evidence=None, limit=5):
    cases, cards, weights = load()
    focus = words(query)
    local = set(evidence or {})
    require(focus or evidence is not None, "Supply engineering terms")
    results = []
    exact = {
        r["project"]
        for r in failures()
        if query.strip().casefold() == r["project"].casefold()
    }

    intent = concepts(query)
    by_term = {}
    for key in sorted(local):
        for token in concepts(key):
            by_term.setdefault(token, set()).add(key)

    def consider(row, tags, origin):
        name = row["id"]
        keys = words(row["terms"])
        project = row.get("project")
        if exact and project not in exact:
            return
        hit = keys & focus
        triggers = concepts(row["terms"])
        context = concepts(row["probe"] + " " + name.replace(".", " "))
        intent_hit = (triggers | context) & intent

        matches = keys & local
        source_words = words(origin.replace("-", " "))
        named = (
            not project and bool(source_words & (local | focus)) and bool(intent_hit)
        )
        if (
            not exact
            and focus
            and not (hit or (evidence is not None and (intent_hit or named)))
        ):
            return
        if named:
            matches.update(source_words & local)
        for token in triggers:
            matches.update(by_term.get(token, ()))
        # Implementation vocabulary in the reproducer can corroborate an
        # alternate spelling when the query describes several symptoms.
        if len(intent_hit) >= 2 and not project:
            for token in context - intent:
                if len(token) >= 5:
                    matches.update(by_term.get(token, ()))
        refs = corroborate(matches, evidence) if evidence is not None else {}
        if evidence is not None:
            if not refs:
                return
            distinct = {
                term
                for term in refs
                if not any(term != other and term in other.split("_") for other in refs)
            }
            if (
                focus
                and not exact
                and not (triggers & intent)
                and len(intent_hit) < 2
                and not (triggers & by_term.keys() and named)
            ):
                return
            if (
                not named
                and len(distinct) < 2
                and (
                    project
                    or len(intent_hit) < 2
                    or not (triggers & intent or intent & concepts(name))
                )
            ):
                return
            if project and focus and len(intent_hit) < 2 and not exact:
                return

        rank = (
            8 * len(hit) + 3 * len(intent_hit) + min(len(refs), 3) + len(focus & tags)
        )
        # A dependency alone cannot establish which operation is involved.
        if named and evidence is not None:
            if not (
                (triggers & (by_term.keys() - source_words)) or len(intent_hit) >= 2
            ):
                return
            rank += 5
        if project and words(project) <= focus:
            rank += 8
        results.append(
            (
                rank,
                name,
                {
                    **row,
                    "terms": sorted(hit | refs.keys()),
                    "evidence": sorted(set(refs.values())),
                },
            )
        )

    for name, ref, triggers, probe in cards:
        origin, url, tags = cases[ref]
        consider(
            {"id": name, "probe": probe, "source": url, "terms": triggers}, tags, origin
        )
    for row in failures():
        consider(row, words(row["terms"]), row["project"])
    selected = []
    groups = Counter()
    for _, name, row in sorted(results, key=lambda x: (-x[0], x[1])):
        group = name.split(".")[0]
        if exact or groups[group] < 2:
            selected.append(row)
            groups[group] += 1
    leads = []
    if focus and not exact:
        for ref, (project, url, tags) in cases.items():
            overlap = focus & (tags | {project})
            if len(overlap) < min(2, len(focus)) or not overlap & tags:
                continue
            if evidence is not None and not (tags & local):
                continue
            score = sum(weights.get(t, 3) for t in overlap) / (len(tags) + 4) ** 0.35
            leads.append(
                (
                    score,
                    ref,
                    {"source": url, "terms": sorted(tags), "matched": sorted(overlap)},
                )
            )
    return {
        "experiments": selected[:limit],
        "release_leads": [row for _, _, row in sorted(leads, reverse=True)[:limit]],
    }
