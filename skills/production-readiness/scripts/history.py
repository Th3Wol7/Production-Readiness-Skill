"""Read-only retrieval over normalized terms from upstream bug-fix entries."""
from collections import Counter
from functools import lru_cache
import json
from math import log
from pathlib import Path
import re

from gate import require, unique_keys

ROOT = Path(__file__).resolve().parents[1] / "knowledge"
INDEX = ROOT / "history.json"
CARDS = ROOT / "experiments.json"


def words(text):
    return set(re.findall(r"[a-z][a-z0-9_]{2,43}", text.lower()))


def validate(index, cards):
    sources = index["sources"]
    require(sources and cards and index["cases"], "Empty history")
    for path in sources.values():
        require(re.fullmatch(r"[\w.-]+/[\w.-]+/[\w.-]+/[\w./-]+", path)
                and ".." not in path.split("/"), "Invalid release path")
    cases = {}
    counts = Counter()
    seen = set()
    for key, line, ticket, tags in index["cases"]:
        ref = f"{key}:{line}"
        require(key in sources and type(line) is int and line > 0 and ref not in cases
                and re.fullmatch(r"\d*", ticket) and len(tags) >= 3 and tags == sorted(set(tags))
                and all(re.fullmatch("[a-z][a-z0-9_]{2,43}", t) for t in tags)
                and tuple(tags) not in seen, "Invalid historical reference")
        seen.add(tuple(tags))
        repo, project, tag, file = sources[key].split("/", 3)
        url = f"https://github.com/{repo}/{project}/blob/{tag}/{file}#L{line}"
        cases[ref] = (project.lower(), url, set(tags))
        counts.update(tags)
    seen.clear()
    for name, ref, triggers, probe in cards:
        require(re.fullmatch(r"[a-z][a-z0-9.-]+", name) and name not in seen
                and ref in cases and words(triggers) and len(probe) >= 40, "Invalid experiment")
        seen.add(name)
    return cases, cards, {t: log(1 + len(cases) / n) for t, n in counts.items()}


@lru_cache(maxsize=1)
def load():
    return validate(*(json.loads(path.read_bytes(), object_pairs_hook=unique_keys)
                      for path in (INDEX, CARDS)))


def search(query, evidence=None, limit=5):
    """Require local corroboration on scans. Explicit searches need no project."""
    cases, cards, weights = load()
    focus = words(query)
    local = set(evidence or {})
    require(focus or evidence is not None, "Supply engineering terms")
    results = []
    for name, ref, triggers, probe in cards:
        project, url, tags = cases[ref]
        keys = words(triggers)
        hit = keys & focus
        present = keys & local
        if evidence is None:
            if not hit:
                continue
        elif not present or (not hit and (focus or len(present) < 2)):
            continue
        rank = 8 * len(hit) + min(len(present), 3) + len(focus & tags)
        results.append((rank, name, {"id": name, "probe": probe, "source": url,
                        "terms": sorted(hit | present),
                        "evidence": sorted({evidence[t] for t in present})}))
    selected = []
    groups = Counter()
    for _, name, row in sorted(results, key=lambda x: (-x[0], x[1])):
        group = name.split(".")[0]
        if groups[group] < 2:
            selected.append(row)
            groups[group] += 1
    leads = []
    if focus:
        for ref, (project, url, tags) in cases.items():
            overlap = focus & (tags | {project})
            if len(overlap) < min(2, len(focus)) or not overlap & tags:
                continue
            if evidence is not None and not (tags & local):
                continue
            score = sum(weights.get(t, 3) for t in overlap) / (len(tags) + 4) ** 0.35
            leads.append((score, ref, {"source": url, "terms": sorted(tags), "matched": sorted(overlap)}))
    return {"experiments": selected[:limit],
            "release_leads": [row for _, _, row in sorted(leads, reverse=True)[:limit]]}
