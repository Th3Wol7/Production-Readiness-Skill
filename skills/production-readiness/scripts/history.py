"""Read-only retrieval over normalized terms from upstream bug-fix entries."""

import json
import re
from collections import Counter
from datetime import date
from functools import lru_cache
from math import log
from pathlib import Path

from gate import require, unique_keys

ROOT = Path(__file__).resolve().parents[1] / "knowledge"
INDEX = ROOT / "history.json"
CARDS = ROOT / "experiments.json"
VOCAB = ROOT / "vocabulary.json"
FAILURES = ROOT / "failures.json"
FIXES = ROOT / "fixes.json"


def words(text):
    return set(re.findall(r"[a-z][a-z0-9_]{2,43}", text.lower()))


def status_codes(text):
    return {"status" + n for n in re.findall(r"\b([1-5]\d\d)\b", text)}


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


@lru_cache(maxsize=4096)
def concepts(text):
    # Compare ordinary inflections without modifying literal release searches.
    terms = words(text) | words(
        re.sub(r"([a-z])([A-Z])", r"\1 \2", text).replace("_", " ")
    )
    # DOM handler names and HTTP response codes carry intent that plain words lose.
    handlers = {
        "oninput",
        "onfocus",
        "onblur",
        "onsubmit",
        "onclick",
        "onchange",
        "onkeydown",
    }
    terms.update(w[2:] for w in terms & handlers)
    terms.update(status_codes(text))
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


# A source signature describes a cluster of operations. Each space starts a
# required group and slashes separate alternatives. Symptoms must match too.
SIGNATURES = {
    "storage.multitable": [
        (
            "update/delete returning/output from/join",
            "database/query/table matched/return/join",
        )
    ],
    "deployment.environment": [
        (
            "interpolation env/vite/host/url",
            "env/environment/variable resolve/order/later",
        )
    ],
    "queue.recovery": [
        (
            "heartbeat/lease timeout/expired requeue/retry",
            "stuck/lost/abandoned running/live/restart",
        )
    ],
    "queue.shutdown": [
        (
            "shutdown/terminate worker/queue pool/disconnect",
            "stop/shutdown reserved/inflight/processing",
        )
    ],
    "cli.errors": [
        (
            "command/argument click/argparse echo/print",
            "pipe/stdout/redirect fail/error/bad",
        )
    ],
    "time.zero": [("round/floor/ceil seconds/minutes/interval", "0/zero/epoch/1970")],
    "time.resolution": [
        (
            "timestamp/datetime delta/duration",
            "unit/resolution/precision second/millisecond/instant",
        )
    ],
    "deployment.remove": [
        (
            "remove/retire cluster/shard node/host",
            "retire/remove/disconnect owner/shard/host",
        )
    ],
    "http.absent-boolean": [
        ("form bool/boolean true/false", "checkbox/switch/default")
    ],
    "ui.clear": [
        ("form/input value/trim patch/update", "erase/clear/empty/unset/blank")
    ],
    "api.null-default": [
        ("defaults/default get/options payload/body", "omit/absent/inherit null/empty"),
        (
            "form/field bool/boolean true/false/default",
            "checkbox/boolean/default/omitted/absent",
        ),
        ("form/input value/trim patch/update", "erase/clear/empty/unset/blank"),
    ],
    "http.lines": [
        (
            "stream/response iter_lines/aiter_lines/splitlines",
            "blank/empty/extra/split/newline",
        )
    ],
    "api.partial": [
        (
            "route/app/router int/uuid/regex delete/remove",
            "malformed/partial/invalid/suffix/trailing",
        )
    ],
    "cache.asset": [
        (
            "backgroundImage/getComputedStyle svg/png/url write/writeFile/update",
            "old/stale/refresh/reload icon/image/css",
        )
    ],
    "retry.arguments": [
        (
            "later/retry/reschedule after/countdown/delay busy/fail/except",
            "default/standard/original/custom/argument/parameter",
        )
    ],
    "queue.subscribe": [
        (
            "join/subscribe onDrop/disconnect/reconnect open/connect",
            "miss/stop/stale/freeze/lost/duplicate",
        )
    ],
    "queue.dependencies": [
        (
            "for/map all/every done/complete/finished",
            "slowest/wait/block/finish start/begin/dependent",
        )
    ],
    "cli.eof": [
        (
            "endswith/readline break/continue/stop for/while",
            "last/final/missing/truncated/newline",
        )
    ],
    "http.headers": [
        (
            "respond/response/forward fields/headers dict/object/set",
            "multiple/both/repeated/duplicate link/cookie/header",
        )
    ],
    "time.overlap": [
        (
            "start/begin end/finish sorted/sort/interval",
            "adjacent/touch/overlap/consecutive/back_to_back",
        )
    ],
    "time.aware": [
        (
            "fromisoformat/parseISO/strptime sorted/sort/min/max",
            "compare/sort/order throw/mixed/fail/error",
        )
    ],
    "import.batches": [
        (
            "block/chunk/batch enumerate/index yield/append/extend",
            "piece/chunk/partial/batch skip/wrong/lose/missing",
        )
    ],
    "cache.race": [
        (
            "cache/cached key/path render/write/save",
            "concurrent/simultaneous/once half/partial/corrupt/crash",
        ),
        (
            "exists/access open/write/write_bytes read/read_bytes",
            "simultaneous/concurrent/once/parallel cache/file/partial/corrupt",
        ),
    ],
    "deployment.manifest": [
        (
            "assets/manifest/catalog exists/access bundle/build/emit",
            "rebuild/deploy/publish removed/deleted/stale",
        )
    ],
    "http.loop": [
        (
            "location/redirect url/http/client status/headers",
            "forever/never/circular/loop/endless/bounce",
        )
    ],
    "retry.startup": [
        (
            "connect/dial attempts/retries/limit while/retry/reconnect",
            "startup/boot/initial first/retry/forever/reconnect",
        )
    ],
    "logging.trace-exact-fit": [
        (
            "frames/stack/trace len/length capacity/limit/maxlength",
            "stack/trace/crash fit/missing/truncate",
        )
    ],
    "queue.debounce-clock": [
        (
            "ttl/expire now/clock schedule/debounce/delay",
            "never/continuous/forever/postpone/hourly",
        )
    ],
    "cache.numeric-keys": [
        (
            "cache/cached int/number/parseInt row/key/tag",
            "padded_number/zero/numeric/collision",
        )
    ],
    "queue.partition-end-metadata": [
        ("pos/offset/position end/high next/last", "watermark/lag/caught/behind")
    ],
    "ui.failed-submit-focus": [
        (
            "disabled/setDisabled focus/setFocus catch/error/finally",
            "tab/focus/cursor/password/passphrase",
        )
    ],
    "time.poll-request-budget": [
        (
            "while/interval sleep/delay/wait fetch/ready/request",
            "wait/timeout/deadline second/minute/slow/exceed",
        )
    ],
    "pagination.archive-early-completion": [
        (
            "match/filter append/push break/limit len/length",
            "older/next/missing/more full/fill/match/page",
        )
    ],
    "ui.padded-version-sort": [
        (
            "split compare/sort length/size",
            "version_literal/version/firmware sort/order/ahead/padding",
        )
    ],
    "pagination.total": [
        (
            "remove/delete filter/splice rows/table/items",
            "page/pagination/count remove/delete",
        )
    ],
    "ui.history": [
        ("map runs/attempts/history key/id", "run/attempt/history again/retry/failed")
    ],
    "ui.refresh": [
        (
            "selected/selection reload/refresh/refetch list/options",
            "pinned/selected/previous/older reload/refresh/change",
        )
    ],
    "ui.nested-host": [
        ("host width/display/style nested_selector", "component/host/variant/style")
    ],
}


@lru_cache(maxsize=512)
def groups(pattern):
    return tuple(
        frozenset(stem(x.lower()) for x in group.split("/"))
        for group in pattern.split()
    )


def operations(query, by_term, evidence):
    """Require distinct identifiers in a bounded region of the same source."""
    intent = set(concepts(query)) | {stem(t) for t in words(query)}
    intent.update(re.findall(r"\b\d+\b", query))
    if re.search(r"\bback[ -]to[ -]back\b", query, re.IGNORECASE):
        intent.add("back_to_back")
    if re.search(r"\b0\d+", query):
        intent.add("padded_number")
    if re.search(r"\b\d+\.\d+\.\d+", query):
        intent.add("version_literal")
    if intent & concepts(
        "tooltip spelling typography color padding wording"
    ) and not intent & concepts("failure broken"):
        return {}
    found = {}
    for name, variants in SIGNATURES.items():
        for source, task in variants:
            if not all(g & intent for g in groups(task)):
                continue
            terms = groups(source)
            if not all(g & by_term.keys() for g in terms):
                continue
            refs = corroborate(
                {k for g in terms for t in g for k in by_term.get(t, ())}, evidence
            )
            for ref in refs.values():
                line = int(ref.rsplit(":", 1)[1])
                near = {
                    k: v
                    for k, v in refs.items()
                    if line <= int(v.rsplit(":", 1)[1]) <= line + 12
                }
                if len(near) >= len(terms) and all(
                    any(near.keys() & by_term.get(t, set()) for t in g) for g in terms
                ):
                    found[name] = near
                    break
    return found


def grounded(name, intent, by_term, evidence):
    index, weights = profiles()
    core, topic, cues, tokens = index[name]
    shared = tokens & by_term.keys()
    query = tokens & intent
    codes = {t for t in intent if re.fullmatch(r"status[1-5]\d\d", t)}
    if (
        codes
        and any(re.fullmatch(r"status[1-5]\d\d", t) for t in core)
        and not codes & core
    ):
        return None
    if not shared:
        return None
    refs = corroborate(set().union(*(by_term[t] for t in shared)), evidence)
    # A compound identifier and its components count as one witness.
    distinct = {w for w in refs if not any(w != v and w in v.split("_") for v in refs)}
    local = shared & set().union(*(concepts(k) for k in refs))
    # A distinctive API plus several independent symptoms can be sufficient
    # in a thin wrapper where only one implementation token is observable.
    if (
        len(local) == 1
        and len(query - local) >= 4
        and any(weights[t] >= 4 and len(t) >= 4 for t in local & core)
        and len(query & cues) >= 2
    ):
        return 9, refs
    if not (local & (core | topic)) or len(distinct) < 2 or len(local) < 2:
        return None

    def weight(terms):
        return sum(sorted((weights[t] for t in terms), reverse=True)[:6])

    # Ignore unrelated business nouns when the question only asks for visual styling.
    presentation = concepts(
        "tooltip font color colour padding align wording typography spelling layout theme icon accessibility decorative announce aria contrast typography"
    )
    style_only = intent & presentation and not query & presentation
    source = weight(local) + 0.5 * weight(local & core)
    question = weight(query) + 0.4 * weight(query & cues)
    if codes & core:
        question += weight(codes & core)
    # Distinctive API combinations can identify a failure even when
    # the report only describes a downstream effect.
    signature = weight(local & core)
    # Rare API evidence and a corroborating symptom can bridge plain language.
    bridge = weight(query & (cues | core))
    distinctive = {t for t in local & core if len(t) >= 7 and weights[t] >= 4}
    if style_only and not (distinctive and len(local & core) >= 4):
        return None
    if len(distinctive) >= 2 or (
        distinctive and len(local & core) >= 3 and signature >= 12
    ):
        question = max(question, 7)
    elif signature >= 8 and len(local & core) >= 2 and bridge >= 3.2:
        question = max(question, 6.5)
    elif signature >= 13 and len(local & core) >= 3 and query:
        question = max(question, 5.5)
    elif signature >= 10 and len(local) >= 3 and len(distinct) >= 3:
        # A concentrated API signature can stand on its own when users describe
        # the effect in business terms. Rank it below corroborated symptoms.
        return min(8, source**0.5), refs
    elif signature >= 8 and len(local & core) >= 2 and len(local) >= 3 and query:
        return min(8, (source * question) ** 0.5), refs
    elif len(local & core) >= 2 and len(query & cues) >= 2 and bridge >= 7:
        question = max(question, 10)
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


@lru_cache(maxsize=1)
def fixes():
    """Index upstream summaries once per process. Never execute or trust their text."""
    sources = json.loads(FAILURES.read_bytes(), object_pairs_hook=unique_keys)
    data = json.loads(FIXES.read_bytes(), object_pairs_hook=unique_keys)
    require(data.keys() == sources.keys(), "Unexpected fix projects")
    rows = []
    postings = {}
    seen = set()
    for project, group in data.items():
        repo = group["repository"]
        require(
            repo == sources[project]["repository"] and group["records"],
            "Invalid repository",
        )
        for row in group["records"]:
            sha, title, day = row["sha"], row["title"], row["date"]
            require(
                re.fullmatch("[a-f0-9]{40}", sha)
                and sha not in seen
                and 20 <= len(title) <= 180
                and title.isprintable()
                and date.fromisoformat(day).isoformat() == day,
                "Invalid upstream reference",
            )
            seen.add(sha)
            terms = concepts(title)
            for term in terms:
                postings.setdefault(term, []).append(len(rows))
            rows.append(
                (
                    project,
                    terms,
                    {
                        "project": project,
                        "date": day,
                        "title": title,
                        "source": f"https://github.com/{repo}/commit/{sha}",
                    },
                )
            )
    return rows, postings


def fix_leads(query, intent, by_term, evidence):
    names = {r["project"] for r in failures()}
    # A common word such as "next" does not identify a dependency.
    projects = {
        p
        for p in names
        if re.search(r"\b" + re.escape(p) + r"\b", query, re.IGNORECASE)
    }
    terms = intent - {t for project in projects for t in concepts(project)}
    if not intent:
        projects = {p for p in names if "." not in p and concepts(p) <= by_term.keys()}
        if not projects:
            return []
    rows, postings = fixes()
    candidates = (
        {i for term in terms for i in postings.get(term, ())}
        if terms
        else range(len(rows))
    )
    ranked = []
    for i in candidates:
        project, tokens, row = rows[i]
        if projects and project not in projects:
            continue
        matched = tokens & terms
        if len(matched) < min(len(terms), 1 if projects else 2):
            continue
        refs = {}
        if evidence is not None:
            local = (tokens | concepts(project)) & by_term.keys()
            refs = corroborate(set().union(*(by_term[t] for t in local)), evidence)
            witnesses = set().union(*(concepts(k) for k in refs))
            grounded = tokens & witnesses
            if not intent:
                # Without a task require the dependency plus two title terms in the same file.
                if not (
                    concepts(project) <= witnesses
                    and len(grounded - concepts(project)) >= 2
                ):
                    continue
                matched = grounded
            elif not refs or not (matched & grounded or concepts(project) <= witnesses):
                continue
        score = sum(log(1 + len(rows) / len(postings[t])) for t in sorted(matched))
        score /= (len(tokens) + 4) ** 0.35
        ranked.append(
            (
                score,
                row["date"],
                row["source"],
                {
                    **row,
                    "matched": sorted(matched),
                    "evidence": sorted(set(refs.values())),
                },
            )
        )
    return [r[-1] for r in sorted(ranked, reverse=True)]


def search(query, evidence=None, limit=None, offset=0):
    require(type(offset) is int and offset >= 0, "Invalid search offset")
    require(limit is None or (type(limit) is int and limit > 0), "Invalid search limit")
    cases, cards, weights = load()
    focus = words(query) | status_codes(query)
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

    supported = {}
    if evidence and intent and not exact:
        # Language keywords removed from prose still describe control flow.
        syntax = {term: set(keys) for term, keys in by_term.items()}
        for key in local:
            syntax.setdefault(stem(key), set()).add(key)
        supported = operations(query, syntax, evidence)

    editorial = re.search(
        r"^\s*(?:write|draft|compose|translate|draw|make|design|create)\b.{0,100}"
        r"\b(?:message|caption|illustration|questions|poem|email|slogan|logo|marketing copy)\b",
        query,
        re.IGNORECASE,
    ) and not intent & concepts(
        "error bug regression API endpoint validate integration failure"
    )

    # New UI work can mention a business noun without changing the operation
    # that owns it. Require task support instead of accepting code alone.
    addition = (
        re.search(
            r"^\s*(?:add|offer|use|show|make|update|display|include|introduce|change|place|put|give)\b",
            query,
            re.IGNORECASE,
        )
        and intent
        & concepts(
            "illustration credit title palette color icon metric counter footer sidebar thumbnail favorite star "
            "badge help example manual label column typography wording tooltip legend"
        )
        and not intent
        & concepts("bug fail error wrong missing regression stuck invalid lost crash")
    )

    def consider(row, tags, origin):
        name = row["id"]
        keys = words(row["terms"]) | status_codes(row["terms"])
        project = row.get("project")
        if exact and project not in exact:
            return
        hit = keys & focus
        if evidence is not None and intent and not exact:
            if editorial:
                return
            ranked = grounded(name, intent, by_term, evidence)
            if ranked and addition and name not in supported:
                core, _, cues, _ = profiles()[0][name]
                if len((core | cues) & intent) < 3:
                    return
            # Prefer a matched operation over a topical guess on the same
            # identifiers, without suppressing matches in another file.
            if (
                ranked
                and name not in supported
                and any(
                    len(set(ranked[1]) & set(refs)) >= 1
                    and set(ranked[1].values()) & set(refs.values())
                    for refs in supported.values()
                )
            ):
                return
            # An iterator shared by both HTTP directions does not imply a send.
            if name == "http.upload" and ranked:
                path = next(iter(ranked[1].values())).rsplit(":", 1)[0]
                directions = {
                    k
                    for k in ("response", "request", "post", "put", "upload", "send")
                    if k in evidence and path in evidence[k]
                }
                if directions == {"response"} and not intent & concepts(
                    "upload send request"
                ):
                    return
            if name in supported:
                ranked = (ranked[0] if ranked else 0, supported[name])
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

        triggers = concepts(row["terms"])
        context = concepts(row["probe"] + " " + name.replace(".", " "))
        intent_hit = (triggers | context) & intent
        matches = keys & local
        source_words = words(origin.replace("-", " "))
        named = (
            not project and bool(source_words & (local | focus)) and bool(intent_hit)
        )
        if not exact and focus and not hit:
            if evidence is not None:
                if not (intent_hit or named):
                    return
            else:
                core, _, cues, _ = profiles()[0][name]
                aliases = (core | cues) & intent
                if len(aliases) < 2 or not aliases & core:
                    return
                intent_hit.update(aliases)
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
    deferred = []
    groups = Counter()
    best = {}
    scoped = {
        row["evidence"][0].rsplit(":", 1)[0]
        for _, name, row in results
        if name not in supported and row["evidence"] and profiles()[0][name][3] & intent
    }
    for score, name, row in sorted(results, key=lambda x: (-x[0], x[1])):
        if evidence is not None and intent and not exact:
            # A second file must match the task too. Otherwise a high-scoring
            # unrelated library can displace an operation the user named.
            path = row["evidence"][0].rsplit(":", 1)[0]
            if name not in supported and score < best.setdefault(path, score) * 0.97:
                continue
            if name not in supported and scoped and path not in scoped:
                continue
        group = name.split(".")[0]
        if exact or groups[group] < 2:
            selected.append(row)
            groups[group] += 1
        else:
            deferred.append(row)
    selected.extend(deferred)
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
    response = {"next_offsets": {}}
    # When an implementation is missing, keep one strong request-only lead
    # separate from experiments supported by local code.
    if (
        evidence is not None
        and intent
        and not selected
        and not offset
        and focus
        and not editorial
        and not addition
    ):
        candidates = search(query, limit=1)["experiments"]
        if candidates:
            key = candidates[0]["id"]
            index, weights = profiles()
            core, _, cues, tokens = index[key]
            overlap = tokens & intent
            if (
                len(overlap) >= 3
                and core & intent
                and len(cues & intent) >= 2
                and sum(weights[t] for t in sorted(overlap)) >= 14
            ):
                response["request_only"] = candidates

    def page(key, rows, size):
        end = offset + (limit or size)
        response[key] = rows[offset:end]
        if len(rows) > end:
            response["next_offsets"][key] = end

    page("experiments", selected, 10)
    page("release_leads", [r for _, _, r in sorted(leads, reverse=True)], 5)
    page("fix_leads", fix_leads(query, intent, by_term, evidence), 5)
    return response
