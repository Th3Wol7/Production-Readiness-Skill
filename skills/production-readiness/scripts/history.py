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
VOCAB = ROOT / "vocabulary.json"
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


def stem(w):
    if len(w) > 5 and w.endswith(("ies", "ied")):
        return w[:-3] + "y"
    if len(w) > 5 and w.endswith(("ches", "shes", "sses", "xes")):
        return w[:-2]
    if len(w) > 4 and not w.endswith(("ss", "us", "is")):
        w = re.sub(r"(?:ing|ed|s)$", "", w)
    return w.removesuffix("e") if len(w) > 3 else w


def concepts(text):
    # Compare ordinary inflections without modifying literal release searches.
    terms = words(text) | words(
        re.sub(r"([a-z])([A-Z])", r"\1 \2", text).replace("_", " ")
    )
    return {
        stem(w)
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
            "returns",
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


@lru_cache(maxsize=1)
def profiles():
    vocab = json.loads(VOCAB.read_bytes(), object_pairs_hook=unique_keys)
    cases, cards, _ = load()
    rows = [
        (name, trigger, probe, cases[ref][0]) for name, ref, trigger, probe in cards
    ]
    rows.extend(
        (r["id"], r["terms"], r["probe"] + " " + r["failure"], r["project"])
        for r in failures()
    )
    require(
        len(rows) == len(vocab) and {r[0] for r in rows} == vocab.keys(),
        "Incomplete vocabulary",
    )
    indexed = {}
    counts = Counter()
    for name, trigger, probe, origin in rows:
        identifiers, symptoms = vocab[name]
        require(words(identifiers) and words(symptoms), "Empty profile")
        core = concepts(trigger + " " + identifiers)
        topic = concepts(origin.replace("-", " "))
        cues = concepts(symptoms + " " + name.replace(".", " "))
        tokens = core | topic | cues | concepts(probe)
        indexed[name] = (core, topic, cues, tokens)
        counts.update(tokens)
    return indexed, {k: log((len(rows) + 1) / n) for k, n in counts.items()}


def grounded(name, intent, by_term, evidence):
    index, weights = profiles()
    core, topic, cues, tokens = index[name]
    shared = tokens & by_term.keys()
    query = tokens & intent
    if not shared:
        return None
    refs = corroborate(set().union(*(by_term[t] for t in shared)), evidence)
    # A compound identifier and its components count as one witness.
    distinct = {w for w in refs if not any(w != v and w in v.split("_") for v in refs)}
    local = shared & set().union(*(concepts(k) for k in refs))
    if not (local & (core | topic)) or len(distinct) < 2 or len(local) < 2:
        return None

    def weight(terms):
        return sum(sorted((weights[t] for t in terms), reverse=True)[:6])

    # Ignore unrelated business nouns when the question only asks for visual styling.
    presentation = concepts(
        "tooltip font color colour padding align wording typography spelling layout theme icon accessibility decorative announce aria contrast typography"
    )
    if intent & presentation and not query & presentation:
        return None
    source = weight(local) + 0.5 * weight(local & core)
    question = weight(query) + 0.4 * weight(query & cues)
    # Distinctive API combinations can identify a failure even when
    # the report only describes a downstream effect.
    signature = weight(local & core)
    # Rare API evidence and a corroborating symptom can bridge plain language.
    bridge = weight(query & (cues | core))
    distinctive = {t for t in local & core if len(t) >= 7 and weights[t] >= 4}
    if len(distinctive) >= 2 or (
        distinctive and len(local & core) >= 3 and signature >= 12
    ):
        question = max(question, 7)
    elif signature >= 8 and len(local & core) >= 2 and bridge >= 3.2:
        question = max(question, 6.5)
    elif signature >= 13 and len(local & core) >= 3 and query:
        question = max(question, 5.5)
    elif (
        not query - topic
        or source < 7
        or question < 2.8
        or (len(query) < 2 and source < 13)
    ):
        return None
    score = (source * question) ** 0.5 + 1.5 * bool(topic & local)
    if score < 8.5:
        return None
    # Avoid voting twice for a compound API name and its shorter fragments.
    compounds = {t for t in local if "_" in t}
    repeated = local & {part for t in compounds for part in t.split("_")}
    score += 0.5 * min(2, len(distinctive)) - 0.5 * len(repeated)
    return score, refs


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
        if evidence is not None and intent and not exact:
            ranked = grounded(name, intent, by_term, evidence)
            if ranked:
                score, refs = ranked
                results.append(
                    (
                        score,
                        name,
                        {
                            **row,
                            "terms": sorted(hit | refs.keys()),
                            "evidence": sorted(set(refs.values())),
                        },
                    )
                )
            return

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
    best = max((item[0] for item in results), default=0)
    for score, name, row in sorted(results, key=lambda x: (-x[0], x[1])):
        if evidence is not None and intent and not exact and score < best * 0.97:
            continue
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
