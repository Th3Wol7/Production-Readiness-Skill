"""Trace likely producers and consumers without importing the application."""

import ast
import posixpath
import re
from collections import Counter, defaultdict, deque
from pathlib import PurePosixPath

from discover import files

JS = {".js", ".jsx", ".ts", ".tsx", ".mjs"}
SKIP = {
    "test",
    "tests",
    "__tests__",
    "spec",
    "fixtures",
    "docs",
    "examples",
    "samples",
    "mocks",
    "benchmarks",
    "generated",
    "vendored",
    "third_party",
}
STOP = {
    "return",
    "class",
    "from",
    "file",
    "data",
    "http",
    "https",
    "request",
    "response",
    "user",
    "server",
    "service",
    "default",
    "change",
    "changes",
    "support",
    "current",
    "existing",
    "should",
    "create",
    "before",
    "after",
    "when",
    "with",
    "that",
    "using",
    "updates",
    "update",
    "where",
    "will",
    "into",
    "same",
    "have",
    "this",
    "without",
    "only",
    "through",
    "array",
    "field",
    "value",
    "include",
    "every",
    "both",
    "add",
    "must",
    "make",
    "error",
    "status",
    "code",
    "keep",
    "under",
    "each",
    "even",
    "all",
    "python",
    "true",
    "false",
    "none",
    "name",
    "valid",
    "invalid",
    "other",
    "operation",
    "local",
    "docker",
    "deploy",
    "deployment",
    "container",
    "first",
    "last",
    "method",
    "object",
    "import",
    "success",
    "body",
    "work",
    "output",
    "input",
}


def terms(text):
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    return {
        t.removesuffix("s") if len(t) > 4 and not t.endswith("ss") else t
        for t in re.findall(r"[a-z][a-z0-9]{2,40}", text.lower())
        if t not in STOP
    }


def sources(root):
    for p in files(root, launchers=True):
        rel = p.relative_to(root)
        if (
            SKIP.intersection(x.lower() for x in rel.parts)
            or p.stat().st_size > 1_000_000
        ):
            continue
        if (
            p.suffix.lower() in {".md", ".txt", ".json", ".toml"}
            or p.name.startswith("test_")
            or p.stem in ("testing", "conftest")
            or re.search(r"(_test\.|\.test\.|\.spec\.|\.min\.)", p.name)
        ):
            continue
        yield rel.as_posix(), p.read_text(encoding="utf-8-sig", errors="replace")


def python_edges(name, text, resolve, link, bindings, calls):
    aliases = bindings[name]
    tree = ast.parse(text)
    instances = {}
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Assign)
            and isinstance(node.value, ast.Call)
            and isinstance(node.value.func, ast.Name)
        ):
            for var in node.targets:
                if isinstance(var, ast.Name):
                    instances[var.id] = node.value.func.id
        if isinstance(node, ast.Import):
            modules = [item.name for item in node.names]
            for item in node.names:
                aliases[item.asname or item.name.split(".")[0]] = (
                    resolve(item.name),
                    "",
                )
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                package = name.split("/")[: -node.level]
                base = ".".join(package + ([base] if base else []))
            modules = [base] + [base + "." + item.name for item in node.names]
            for item in node.names:
                aliases[item.asname or item.name] = (
                    resolve(base + "." + item.name) or resolve(base),
                    item.name,
                )
        elif isinstance(node, ast.Call):
            target = node.func
            if isinstance(target, ast.Attribute):
                target = target.value
            if isinstance(target, ast.Name):
                args = node.args + [kw.value for kw in node.keywords]
                names = {
                    v.id
                    for arg in args
                    for v in ast.walk(arg)
                    if isinstance(v, ast.Name)
                }
                if names:
                    calls.append((name, node.lineno, target.id, names))
            if not node.args or not isinstance(node.args[0], ast.Constant):
                continue
            func = getattr(node.func, "attr", getattr(node.func, "id", ""))
            if func not in ("import_module", "__import__") or not isinstance(
                node.args[0].value, str
            ):
                continue
            modules = [node.args[0].value]
        else:
            continue
        for key in modules:
            if key:
                link(name, resolve(key), "import", node.lineno)
    for var, constructor in instances.items():
        if constructor in aliases and var not in aliases:
            aliases[var] = aliases[constructor]


def walk(roots, graph):
    paths = {r: [r] for r in sorted(roots)}
    pending = deque(paths)
    while pending:
        start = pending.popleft()
        for end in sorted(graph[start]):
            if end not in paths:
                paths[end] = paths[start] + [end]
                pending.append(end)
    return paths


def references(root, task):
    """Only explicit, small in-project contract documents. Never follow links."""
    names = {
        s.removeprefix("./")
        for s in re.findall(
            r"(?<![\w./-])(?:\./)?[\w/-]+\.(?:md|txt)\b", task, re.IGNORECASE
        )
    }
    if not names:
        return {}
    docs = {}
    for path in files(root):
        key = path.relative_to(root).as_posix()
        if (
            key in names
            and path.stat().st_size <= 65536
            and path.resolve().is_relative_to(root.resolve())
        ):
            docs[key] = path.read_text(encoding="utf-8-sig", errors="replace")
            if len(docs) == 4:
                break
    return docs


def analyze(root, task, docs=None):
    code = dict(sources(root))
    if docs is None:
        docs = references(root, task)
    lookup = defaultdict(set)
    route_readers = defaultdict(list)
    routes = defaultdict(set)
    writers = defaultdict(set)
    readers = defaultdict(list)
    graph, reverse = defaultdict(set), defaultdict(set)
    edges = {}
    unparsed = []
    words = terms(task)
    hits = {}
    freq = Counter()
    bindings, calls = defaultdict(dict), []
    for name, text in code.items():
        path = PurePosixPath(name)
        if path.suffix == ".py":
            key = name[:-3].removesuffix("/__init__").split("/")
            for i in range(len(key)):
                lookup[".".join(key[i:])].add(name)
        hits[name] = words & terms(name + "\n" + text)
        freq.update(hits[name])

    def resolve(key):
        candidates = lookup.get(key, ())
        return next(iter(candidates)) if len(candidates) == 1 else None

    def link(src, dst, kind, line):
        if not dst or src == dst or dst not in code:
            return
        graph[src].add(dst)
        reverse[dst].add(src)
        edges.setdefault(
            (src, dst), {"from": src, "to": dst, "kind": kind, "line": line}
        )

    for name, text in code.items():
        path = PurePosixPath(name)
        if path.suffix == ".py":
            try:
                python_edges(name, text, resolve, link, bindings, calls)
            except (SyntaxError, ValueError, RecursionError):
                unparsed.append(name)
        for line_no, line in enumerate(text.splitlines(), 1):
            if line.lstrip().startswith(("#", "//", "--")):
                continue
            if path.suffix in JS:
                for spec in re.findall(
                    r"""(?:from\s*|import\s*\(?|require\s*\()\s*['"](\.[^'"]+)['"]""",
                    line,
                ):
                    key = posixpath.normpath(posixpath.join(str(path.parent), spec))
                    for candidate in [key] + [
                        key + tail + ext
                        for tail in ("", "/index")
                        for ext in sorted(JS)
                    ]:
                        if candidate in code:
                            link(name, candidate, "module", line_no)
                            break
            if path.name == "Dockerfile" and re.match(
                r"(?i)^\s*(cmd|entrypoint)\b", line
            ):
                for module in re.findall(r"[\w./-]+", line):
                    link(
                        name,
                        module.removeprefix("./")
                        if PurePosixPath(module).suffix in JS | {".py"}
                        else resolve(module),
                        "launch",
                        line_no,
                    )
            for uri in re.findall(r"""['"\x60](/[a-zA-Z][\w./-]*)""", line):
                key = uri.rstrip("/")
                if re.search(
                    r"@\w+\.|\.route\(|add_url_rule|\.path\s*==|\b(?:app|router|server|api)\.(?:get|post|put|delete|patch)\(['\"]/",
                    line,
                ):
                    routes[key].add(name)
                else:
                    route_readers[key].append((name, line_no))
            for verb, table in re.findall(
                r"(?i)\b(insert\s+into|update|delete\s+from|from|join)\s+[\x60\"\[]?(\w+)",
                line,
            ):
                if verb.lower() in ("from", "join"):
                    if re.search(r"(?i)\bselect\b", line):
                        readers[table.lower()].append((name, line_no))
                elif not line.lstrip().startswith("from "):
                    writers[table.lower()].add(name)

    def owner(file, symbol):
        seen = set()
        while symbol in bindings[file] and (file, symbol) not in seen:
            seen.add((file, symbol))
            file, symbol = bindings[file][symbol]
        return file

    for site, line, callee, args in calls:
        caller = owner(site, callee)
        if caller and caller != site:
            for arg in sorted(args & bindings[site].keys()):
                dependency = owner(site, arg)
                if (
                    dependency
                    and dependency != caller
                    and (caller, dependency) not in edges
                ):
                    link(caller, dependency, "injection", line)
                    edges[caller, dependency]["site"] = site

    for kind, uses, providers in (
        ("route", route_readers, routes),
        ("table", readers, writers),
    ):
        for key, callers in uses.items():
            for source, line in callers:
                for target in sorted(providers[key]):
                    link(source, target, kind, line)

    explicit = set(code).intersection(
        x.removeprefix("./") for x in re.findall(r"[\w./-]+", task.rstrip("."))
    )
    route_seeds = {
        name for key, group in routes.items() if key in task for name in group
    }
    rank = {}
    for name, match in hits.items():
        if match:
            rank[name] = sum(1 / freq[t] for t in sorted(match)) + len(
                terms(name) & match
            )
    seeds = explicit | route_seeds
    if not seeds:
        threshold = max(0.5, max(rank.values(), default=0) / 3)
        seeds = {
            n
            for n in sorted(rank, key=lambda n: (-rank[n], n))[:8]
            if rank[n] >= threshold
        }
    # A launch path can connect an imported framework to the application using it.
    forward, backward = walk(seeds, graph), walk(seeds, reverse)
    paths = {**forward, **backward}
    for (src, dst), edge in sorted(edges.items()):
        if edge["kind"] == "launch" and src in backward:
            for name, path in walk([dst], graph).items():
                paths.setdefault(name, backward[src] + path)
                forward.setdefault(name, paths[name])
    for (src, dst), edge in sorted(edges.items()):
        if dst in forward and edge["kind"] in ("table", "route") and src not in paths:
            paths[src] = forward[dst] + [src]
    fallback = bool(unparsed or not seeds or not edges or len(paths) < 2)
    report = {
        "roots": sorted(seeds),
        "documents": sorted(docs),
        "affected": sorted(paths),
        "paths": paths,
        "edges": [edges[k] for k in sorted(edges) if k[0] in paths and k[1] in paths],
        "unparsed": unparsed,
        "consumers": sorted(set(backward) - seeds),
        "fallback": fallback,
    }
    return report, code


def relevant(task, inventory, report, code, chosen, docs):
    """Separate operation-specific concerns from unrelated project capabilities."""
    active = set(report["affected"])
    # Limit incidental protocol and persistence signals to application modules.
    # Keep the full reachable graph for consumers and explicit feature requests.
    entries = {edge["to"] for edge in report["edges"] if edge["kind"] == "launch"}
    directories = {posixpath.dirname(p) for p in entries}
    service = {
        p for p in active if posixpath.dirname(p) in directories and p != "Dockerfile"
    }
    if not service or len(service) == 1 and len(active) > 4:
        service = active
    service.update(p for p in report["roots"] if p in task)
    local_code = "\n".join(code[n] for n in sorted(service))
    nearby = "\n".join(code[n] for n in sorted(active))
    launch = "\n".join(v for n, v in code.items() if n.endswith("Dockerfile"))
    prompt = task.lower()
    contract = "\n".join(docs.values())

    def request(pattern):
        return re.search(pattern, prompt, re.IGNORECASE)

    def operation(pattern):
        return re.search(pattern, local_code, re.IGNORECASE)

    def signals(pattern):
        return re.search(pattern, nearby, re.IGNORECASE)

    http = request(
        r"\b(?:api|http|web|client|endpoint|dav|post|put|patch|get /|delete /|requests?|responses?)\b"
    )
    command = request(
        r"\b(?:cli|command|stdout|stderr|invocation|script|exit code|batch mode)\b"
    )
    mutation = request(
        r"\b(?:persist\w*|durab\w*|atomic\w*|batch|transactions?|replace\w*|store\w*|writes?|assign\w*|transfer\w*|reserve\w*|reservation\w*|concurren\w*|restart\w*|edit\w*|update\w*|rollback|partial\w*|patch|put|post|delete|recover\w*)\b"
    )
    direct = {
        "cli": command or request(r"\b(?:shell|noninteractive|command.line)\b"),
        "logging": request(r"\b(?:log\w*|telemetry|audit\w*|span|tracing)\b"),
        "deployment": request(r"\b(?:canary|rolling|rollout|staged?|serving group)\b"),
        "ui": request(
            r"\b(?:browser|form\w*|keyboard|dashboard|button|ui|html|dialog|page|editor|navigation|visible links?)\b"
        ),
        "pagination": request(
            r"\b(?:cursor\w*|paginat\w*|pages?|continuation|offset limit|per.page|next.token)\b"
        ),
        "retry": request(
            r"\b(?:retr(?:y|ies|ying|ied)|backoff|attempt\w*|outage|budget)\b"
        ),
        "cache": request(
            r"\b(?:cach\w*|revalidat\w*|offline|if.none.match|vary|variants?)\b"
        ),
        "queue": request(
            r"\b(?:brokers?|workers?|jobs?|queue\w*|ack\w*|message\w*|deliver\w*|redeliver\w*|replay\w*)\b"
        ),
        "import": request(r"\b(?:csv|tsv|import\w*|ingest\w*|delimiter\w*)\b"),
        "migration": request(
            r"\b(?:legacy|migration\w*|upgrad\w*|downgrade|schema|older|existing data)\b"
        ),
        "money": request(
            r"\b(?:invoice\w*|ledger|currency|price\w*|cost\w*|payments?|fees?|amount\w*|money|cents?|total\w*)\b"
        ),
        "time": request(
            r"\b(?:time\w*|calendar\w*|recurr\w*|dates?|intervals?|scheduling|scheduled times?|zone|dst|utc offset\w*)\b"
        ),
    }

    def agreement(pattern):
        return re.search(pattern, contract, re.IGNORECASE)

    protected = set(chosen)
    for name, refs in inventory.items():
        if "explicit" in refs:
            protected.add(name)
    if report["fallback"]:
        protected.update(inventory)

    def retain(key, why):
        if key not in protected:
            chosen[key] = why
            protected.add(key)

    if not report["fallback"]:

        def omit(key):
            if "explicit" not in inventory.get(key, []):
                chosen.pop(key, None)
                protected.discard(key)

        if http and not request(
            r"\b(?:command.line|cli|shell|stdout|stderr|exit code|entrypoint|startup|noninteractive)\b"
        ):
            direct["cli"] = False
            for key in ("cli.status", "cli.streams", "cli.batch"):
                omit(key)
        numeric = request(
            r"\b(?:numbers?|numeric|floats?|decimal\w*|finite|nonfinite|nan|infinity|stats|measurements?|readings?|metrics?|arbitrary json|json values?)\b"
        )
        fractional = request(
            r"\b(?:round\w*|tax\w*|rates?|discount\w*|percent\w*|basis points|bps|prorat\w*|division|divide\w*|fractions?)\b"
        )
        if (
            not fractional
            and request(r"\bcents?\b")
            and not operation(r"\b(?:round|quantize)\(")
        ):
            omit("money.round")
        has_empty = (
            request(r"\b204\b|no.content|bodyless")
            or operation(r"\b204\b|NO_CONTENT")
            or (request(r"\bdav\b") and signals(r"\b204\b|NO_CONTENT"))
        )
        if not has_empty:
            omit("http.no-content")
        file_io = operation(
            r"os\.replace\(|os\.rename\(|shutil\.move\(|fsync\(|fdatasync\("
        )
        transient = operation(r"TemporaryDirectory\(|mkdtemp\(") and not operation(
            r"os\.replace\(|os\.rename\(|shutil\.move\("
        )
        if transient and not request(r"fsync|file publication|save to disk|filesystem"):
            file_io = False
        if not file_io and not request(
            r"\bfiles?\b|on.disk|directory|filesystem|artifacts?|snapshot|manifest"
        ):
            for key in ("files.replace", "files.flush"):
                if "explicit" not in inventory.get(key, []) and chosen.get(key) in (
                    "persistent state",
                    "file-backed state",
                ):
                    chosen.pop(key)
                    protected.discard(key)
        if not numeric:
            omit("api.nonfinite")
        local = {
            k
            for k, refs in inventory.items()
            if any(r.rsplit(":", 1)[0] in active for r in refs)
        }
        if signals(r"\b(?:retries|retry|attempts|max_retries|retry_count)\b") and (
            agreement(r"\b(?:retries|retry|attempts?|backoff)\b")
            or (
                direct["queue"]
                and signals(r"max_retries|attempts?.{0,24}[<>=]\s*\d|retry_limit")
            )
        ):
            retain("retry.attempts", "bounded attempts in a dependent operation")
        if mutation and agreement(
            r"(?:outdated|stale|mismatched?) (?:base|version|revision)|if-match|conditional writes"
        ):
            retain("http.stale-write", "referenced conditional update contract")
        if mutation and agreement(
            r"proppatch|atomic\b|roll back|all.or.nothing|no changes\b"
        ):
            retain("storage.rollback", "referenced all-or-nothing update")
            retain("storage.visibility", "atomic changes observed by readers")
        if (
            mutation
            and operation(r"\bretr(?:y|ies)\b")
            and operation(r"attempts?.{0,20}[<>]=?\s*\d+")
        ):
            retain("retry.attempts", "bounded attempts in the active service")
        if (
            mutation
            and request(
                r"batch|transfer|jobs?|builds?|queue|replay|redeliver|messag|dispatch|worker"
            )
            and operation(
                r"select\b.{0,80}\bfrom\s+(?:receipts?|dedup\w*|idempotenc\w*)\b"
            )
            and operation(r"insert\s+into\s+(?:receipts?|dedup\w*|idempotenc\w*)\b")
        ):
            retain("queue.duplicate", "existing request replay ledger")
        if (
            mutation
            and request(r"legacy (?:api|clients?|writes?)|mixed (?:clients?|versions?)")
            and request(r"baseline|fallback|defaults?|inherit\w*")
        ):
            retain("migration.default", "mixed-client default behavior")
        # A change to eligibility or routing can affect in-flight work even if
        # the request never names a broker. Require state and a consuming operation.
        for path in sorted(service if not direct["queue"] else active):
            unit = code[path]
            state = re.search(
                r"(?:[.'\"](?:queued|requeued|pending|outbox)\b|\b(?:from|into|update)\s+(?:jobs|tasks|messages|outbox)\b)",
                unit,
                re.IGNORECASE,
            )
            consume = re.search(
                r"\b(?:dispatch|deliver|dequeue|lease|claim|acknowledge|redeliver|reserve|worker|consume)\s*\(",
                unit,
                re.IGNORECASE,
            )
            if (
                state
                and consume
                and (
                    mutation
                    or direct["queue"]
                    or signals(r"sqlite3|\.objects\.|\.transaction\(")
                )
            ):
                retain("queue.ack", "pending work and consumer in " + path)
                retain("queue.duplicate", "repeatable delivery in " + path)
                break
        for k in sorted(local):
            topic = k.split(".")[0]
            if topic in direct and not direct[topic]:
                continue
            if topic == "storage" and k != "storage.empty-aggregate" and not mutation:
                continue
            if k == "migration.json-blob" and not operation(
                r"jsonb|json_extract|json_valid|cast\(.{0,60} as blob"
            ):
                continue
            if k == "storage.backup" and not request(r"backup|upgrad|restore"):
                continue
            if k == "storage.empty-aggregate" and not request(
                r"\bsql\b|aggregat|quer|empty string|group by"
            ):
                continue
            if (
                topic == "files"
                and not file_io
                and not request(
                    r"output|\bfiles?\b|publish|snapshot|export|filesystem|on disk"
                )
            ):
                continue
            if topic == "api" and not http and not request(r"json"):
                continue
            if k == "api.nonfinite" and not numeric:
                continue
            if k == "money.round" and not fractional and request(r"\bcents?\b"):
                continue
            if k == "http.no-content" and not has_empty:
                continue
            if (
                k == "http.stale-write"
                and not operation(r"if[-_]match|HTTP_IF_MATCH|\.headers.{0,30}ETag")
                and not request(
                    r"if.match|conditional|optimistic|stale|precondition|version conflict"
                )
            ):
                continue
            if k == "logging.observation" and not request(
                r"\b(?:log\w*|timestamps?|audit\w*|observed time|event time)\b"
            ):
                continue
            if k == "retry.budget" and not request(r"budget|shared|global|rate limit"):
                continue
            if topic == "export" and not signals(
                r"csv\.writer|dictwriter|to_csv|write_csv|writerow"
            ):
                continue
            if k == "http.head-length" and not http:
                continue
            protected.add(k)
        if request(
            r"\b(?:discounts?|rates?|basis points|bps|refunds?|tax)\b"
        ) and signals(r"cents|unit_price|currency|subtotal"):
            retain("money.exact", "priced values on the affected path")
            retain("money.round", "fractional adjustment")
        if request(
            r"text/csv|(?:accept|input|post|upload|import|ingest)\w*[^.\n]{0,80}\bcsv\b"
        ) or signals(r"csv\.(?:DictReader|reader)\("):
            retain("import.csv-spaces", "delimited input")
        if signals(r"csv\.(?:DictWriter|writer)\(|\.writerow\(|\.to_csv\("):
            retain("export.csv-lines", "reachable delimited writer")
            retain("export.csv-quotes", "reachable delimited writer")
        if (
            mutation
            and signals(r"json\.loads\(")
            and signals(r"sqlite3|jsonb")
            and signals(r"\b(?:blob|payload|receipt|jsonb)\b|json\.loads\(\w+\[")
            and (
                (
                    request(r"populated|legacy|upgrad|mixed versions?")
                    and operation(r"json\.loads\(\w+\[")
                )
                or any(
                    re.search(r"json\.loads\(", code[n])
                    and re.search(
                        r"json_valid|json_extract|\bblob\b|jsonb",
                        code[n],
                        re.IGNORECASE,
                    )
                    for n in service
                )
            )
        ):
            retain("migration.json-blob", "persisted serialized records")
        if (
            http
            and request(r"\breplay\w*")
            and signals(r"receipt|idempotenc|replay|journal")
        ):
            retain("queue.ack", "durable acknowledgement")
            retain("queue.duplicate", "repeated submission")
        if (
            http
            and not request(r"\bxml only\b")
            and signals(
                r"\b(jsonify|json\.dumps|JSONResponse|application/json|json_response)\b"
            )
        ):
            retain("api.encoding", "JSON on a reachable HTTP path")
        if http and (
            request(r"\b(?:head|dav|downloads?|public readers?|get /)")
            or signals(r"def do_HEAD|\.head\(|['\"]HEAD['\"]")
        ):
            retain("http.head-length", "HTTP read contract")
        if (
            http
            and request(r"\b(?:reports?|exports?|feeds?|downloads?|manifest\w*)\b")
            and signals(r"@\w+\.get\(|\.route\(|def do_GET")
        ):
            retain("http.head-length", "existing HTTP representation")
        if http and has_empty and mutation:
            retain("http.no-content", "bodyless response in changed service")
        if mutation and (
            request(r"if.match|version conflict|stale (?:request|edit|revision)")
            or signals(r"\bif[-_]match\b|HTTP_IF_MATCH")
            or (
                http
                and request(r"""["'](?:rev|revision|version)["']\s*:""")
                and operation(r"\b(?:rev|revision|version)\b")
            )
        ):
            retain("http.stale-write", "conditional mutation")
        if request(
            r"\b(?:idempotency|idempotent|retries|redelivery|replay)\b"
        ) and signals(r"\b(queue|message|delivery|enqueue|worker)\b"):
            retain("queue.duplicate", "repeatable delivery")
        if mutation and signals(
            r"sqlite3|\.commit\(|\btransaction\b|os\.replace\(|\bfsync\(|\.atomic\("
        ):
            retain("storage.visibility", "observable persistent changes")
            if signals(r"begin immediate|rollback\(") or request(
                r"\batomic\w*|rollback|multiple|partial|(?:conflict|batch|all.or.nothing|transfer|exclusive|transaction|together)\w*"
            ):
                retain("storage.rollback", "failed multi-record write")
        if mutation and operation(r"os\.replace\(|os\.rename\(|shutil\.move\("):
            retain("files.replace", "persistent file publication")
        if file_io and mutation and operation(r"\bfsync\(|\bfdatasync\("):
            retain("files.flush", "file synchronization")
        if http and request(r"container launch|entrypoint|server startup") and launch:
            retain("cli.status", "service process launch")
        if signals(r"<a\s+[^>]*href=|<button\b") and request(
            r"public readers|navigation|public pages|web interface"
        ):
            retain("ui.focus", "interactive consumer")
        if direct["time"] and signals(r"tzinfo|pytz|zoneinfo|timezone|astimezone"):
            retain("time.fold", "civil time conversion")
            retain("time.gap", "civil time conversion")
    return protected
