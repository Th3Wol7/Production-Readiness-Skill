"""Validate external evidence and select review questions without executing repository code."""
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from discover import files
from gate import require, unique_keys

PACK = Path(__file__).resolve().parents[1] / "knowledge" / "rules.json"
PATTERNS = {
    "http": r"\b(?:fetch|requests\.(?:get|post)|axios|urlopen|HttpClient|http\.get)\s*\(",
    "api": r"\b(?:FastAPI|Flask|express|APIRouter|createServer|HttpGet|RestController)\b|@\w+\.(?:route|get|post|put|delete)\(",
    "storage": r"\b(?:sqlite3?|psycopg2?|sqlalchemy|mongoose|indexedDB|localStorage|jdbc|prisma)\b|\b(?:insert into|create table)\s",
    "migration": r"\b(?:alembic|liquibase|flyway|user_version|schema_version|alter table|RunPython)\b",
    "files": r"\b(?:write_text|write_bytes|writeFileSync|writeFile|unlink|rename|removeFile|createWriteStream)\s*\(|\bopen\([^\n]*['" + '"' + r"][awx]",
    "export": r"\b(?:export_\w+|DictWriter|csv\.writer|to_csv|to_excel|write_csv|writerow)\b",
    "import": r"\b(?:DictReader|csv\.reader|read_csv|read_excel|import_file|parse_csv|FileReader|multipart|UploadFile)\b",
    "queue": r"\b(?:celery|enqueue|dequeue|ConsumerRecord|BullMQ|BackgroundTasks|job_queue|queue\.Queue|claim_job)\b",
    "cache": r"\b(?:lru_cache|cache_control|setex|memcached|Cacheable|CacheStorage|cache\.get|etag)\b",
    "ui": r"<(?:input|form|button|select|textarea)\b|\b(?:useState|addEventListener|onSubmit)\b",
    "pagination": r"\b(?:paginator|page_size|pageSize|next_cursor|per_page|paginate|offset\s+\d+)\b",
    "cli": r"\b(?:argparse|sys\.argv|process\.argv|click\.command|Typer|clap|cobra\.Command|OptionParser)\b",
    "time": r"\b(?:datetime|timestamp|timezone|DateTimeOffset|zoneinfo|LocalDate|Instant|Date\.parse)\b",
    "money": r"\b(?:currency|amount_cents|unit_price|invoice_total|Money|subtotal)\b",
    "deployment": r"\b(?:readinessProbe|livenessProbe|healthcheck|HEALTHCHECK|imagePullPolicy|gunicorn|uvicorn)\b",
    "logging": r"\b(?:logging|logger|log4j|slog|winston|tracing)\.",
    "retry": r"\b(?:retry|retries|backoff|idempotency_key|retry_after|RetryPolicy)\b",
}
MATCH = {key: re.compile(pattern, re.I) for key, pattern in PATTERNS.items()}
FIELDS = set("id topic source title basis requirement probe exception grade".split())


def load(path=PACK):
    doc = json.loads(path.read_bytes(), object_pairs_hook=unique_keys)
    require(isinstance(doc, dict) and set(doc) == {"version", "rules"}
            and doc["version"] == 1 and isinstance(doc["rules"], list), "Invalid catalog")
    rules = {}
    for row in doc["rules"]:
        require(isinstance(row, dict) and set(row) == FIELDS
                and all(isinstance(s, str) and s.strip() for s in row.values()), "Incomplete record")
        key = row["id"]
        url = urlsplit(row["source"])
        require(re.fullmatch(r"[a-z][a-z0-9.-]+", key) and not key.startswith("local.")
                and key not in rules and row["topic"] in MATCH and row["grade"] in ("B", "C")
                and url.scheme == "https" and url.hostname and not url.username
                and not any(c.isspace() for c in row["source"]), "Invalid evidence metadata")
        rules[key] = row
    require({r["topic"] for r in rules.values()} == set(MATCH), "Incomplete topic coverage")
    return rules


# Secondary evidence distinguishes related operations within the same broad topic.
GATES = {
    "api.encoding": r"jsonify|application/json|jsonresponse|fastapi|\.json\(",
    "api.nonfinite": r"allow_nan|float\(|isfinite|nan\b|infinity",
    "cache.revalidate": r"etag|if.none.match|revalidate|last.modified",
    "cache.variant": r"vary|accept.language|cache_key|make_key",
    "cli.batch": r"prompt\(|input\(|isatty\(|required\s*=\s*true|confirm\(",
    "cli.streams": r"stdin|stdout|stderr|print\(|json\.dump|sys\.exit|\.write\(",
    "files.flush": r"fsync|fdatasync|durab|sync_all|writethrough",
    "http.head-length": r"\.head\(|['" + '"' + r"]HEAD['" + '"' + r"]",
    "http.no-content": r"204|no.content|\.json\(",
    "http.stale-write": r"if.match|etag|\.put\(|\.patch\(",
    "storage.backup": r"backup|vacuum into|pg_dump|restore_database",
    "storage.empty-aggregate": r"\b(?:sum|avg|group_concat|array_agg|string_agg)\s*\(",
    "storage.rollback": r"begin |rollback|transaction|executemany|savepoint|\.atomic\(",
    "time.fold": r"zoneinfo|astimezone|pytz|localize|tz_convert|dst\(|localtime",
    "time.gap": r"zoneinfo|astimezone|pytz|localize|tz_convert|dst\(|localtime",
    "logging.span": r"span_id|start_span|tracer|opentelemetry|traceparent",
    "ui.focus": r"autofocus|tabindex|\.focus\(|dialog\b|keydown|aria-modal",
    "migration.downgrade": r"downgrade|rollback|down_migration|rollingupdate",
    "migration.default": r"add (?:column )?.{0,90}default|server_default|addfield",
    "migration.json-blob": r"jsonb|json_extract|json_valid|cast\(.{0,60} as blob",
    "pagination.resize": r"page_size|pagesize|per_page|limit\b",
    "money.round": r"round|quantize|tax|discount|split|divide",
}
SECONDARY = {name: re.compile(pattern, re.I) for name, pattern in GATES.items()}


def inspect(root, added, evidence=None):
    signals = {key: ["explicit"] for key in added}
    secondary = {}
    for path in files(root, launchers=True):
        rel = path.relative_to(root)
        if any(s.lower() in {"test", "tests", "spec", "fixtures", "docs", "examples",
                             "samples", "__tests__", "mocks", "benchmarks", "generated", "vendored", "third_party"} for s in rel.parts):
            continue
        if (path.suffix in {".md", ".txt", ".json", ".toml"} or path.name.startswith("test_") or path.stem in ("testing", "conftest")
                or re.search(r"(_test\.|\.test\.|\.spec\.|\.min\.)", path.name)
                or path.stat().st_size > 1_000_000):
            continue
        nearby = set()
        extra = {}
        for i, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if not line.strip() or line.lstrip().startswith(("#", "//", "*", "--")):
                continue
            ref = f"{rel.as_posix()}:{i}"
            if evidence is not None:
                for term in re.findall(r"[a-z][a-z0-9_]{2,43}", line.lower()):
                    evidence.setdefault(term, ref)
            for key, pattern in MATCH.items():
                if (key not in nearby or len(signals.get(key, ())) < 4) and pattern.search(line):
                    nearby.add(key)
                    if len(signals.get(key, ())) < 4:
                        signals.setdefault(key, []).append(ref)
            for key, pattern in SECONDARY.items():
                if key not in secondary and key not in extra and pattern.search(line):
                    extra[key] = ref
        for key, ref in extra.items():
            if key.split(".")[0] in nearby or key.startswith(("ui.", "api.", "time.")):
                secondary[key] = ref
    return signals, secondary


def select(root, added, rules):
    topics, secondary = inspect(root, added)
    selected = {}
    for name, row in rules.items():
        topic = row["topic"]
        if topic in added or (topic in topics and (name not in GATES or name in secondary)):
            refs = topics[topic].copy()
            if name in secondary and secondary[name] not in refs:
                refs.append(secondary[name])
            selected[name] = refs
    return selected


def task_rules(text, detected):
    """Match the requested operation separately from the technology inventory."""
    text = re.sub(r"\b(?:do not|don't|no need to|without adding|out of scope:)\s+(?:add|implement|build|introduce|support)?[^.;\n]{0,65}(?=[.;\n]|$)", " ", text.lower())
    text = re.sub(r"[_-]+", " ", text)

    def has(pattern):
        return bool(re.search(r"\b(?:" + pattern + r")\b", text))

    selected = {}

    def include(reason, *ids):
        selected.update({key: reason for key in ids})

    api = has(r"api|https?|endpoints?|routes?|webhooks?|requests?|responses?|(?:get|post|put|patch|delete) /[a-z0-9]+")
    json_output = has(r"json|ndjson|application/json|jsonl")
    if api and (json_output or "api.encoding" in detected or has(r"endpoints?|api|json responses?")):
        include("structured response", "api.encoding")
        if has(r"float\w*|nan|infinity|nonfinite|numeric|numbers?|decimal\w*|measurements?|metrics?|statistics|arbitrary json|json values?") or "api.nonfinite" in detected:
            include("numeric response", "api.nonfinite")
    if has(r"head|content length") or (api and (
            "http.head-length" in detected or has(r"get /[a-z0-9]+|downloads?|public readers?"))):
        include("response size", "http.head-length")
    if has(r"204|no content") or (api and "http.no-content" in detected):
        include("empty response", "http.no-content")
    if has(r"if match|conditional (?:write|request|update)s?|optimistic|stale (?:edit|write|version|update|request)s?|preconditions?|version conflicts?|compare and swap|optimistic locking|lost updates?"):
        include("conditional update", "http.stale-write")
    if has(r"cache\w*|revalidat\w*|if none match"):
        if has(r"revalidat\w*|offline|expir\w*|stale|etag|if none match"):
            include("cache freshness", "cache.revalidate")
        if has(r"language\w*|locales?|vary|variant\w*"):
            include("representation reuse", "cache.variant")
    command = has(r"cli|command(?: line)?|subcommand|exit (?:code|status)|stdout|stderr|shell script") or (
        "cli.status" in detected and has(r"fail (?:the )?build|nonzero|non zero|invocation|argument parser"))
    if command:
        include("command outcome", "cli.status")
        if has(r"noninteractive|unattended|prompt\w*|batch|required?|mandatory|nonblank|missing (?:input|argument|option)|automation"):
            include("unattended input", "cli.batch")
        if has(r"stdout|stderr|pipe\w*|print\w*|machine readable|diagnostics?|output stream|quiet"):
            include("command output", "cli.streams")
    if "cli.status" in detected and has(r"container launch|entrypoint|server startup|command line launch"):
        include("process startup", "cli.status")
    if has(r"rolling (?:deployment|release|update)|canary|staged? rollout|progressive delivery|serving groups?"):
        include("staged delivery", "deployment.stages")
    if has(r"csv|comma separated values|tsv"):
        if has(r"export\w*|download\w*|output|emit\w*|writ\w*|report\w*|generat\w*|return\w*|serializ\w*"):
            include("delimited output", "export.csv-lines", "export.csv-quotes")
        if has(r"import(?:ing|s)?|upload\w*|parse\w*|read csv|ingest\w*|load csv"):
            include("delimited ingestion", "import.csv-spaces")
    file_op = has(r"files?|on disk|filesystem|directory|artifacts?|manifest|snapshot|json file|csv file|save to disk|output folder")
    if file_op and has(r"replace\w*|publish\w*|overwrit\w*|write\w*|save\w*|persist\w*|previous|last good|atomic\w*|rebuild\w*|generat\w*|upload\w*|store\w*"):
        include("file publication", "files.replace")
        if has(r"fsync|power loss|disk sync|durab\w*|crash safe") or "files.flush" in detected:
            include("durable file", "files.flush")
    store = has(r"sql\w*|databases?|tables?|transactions?|persistent|persist\w*|durab\w*|storage|survive\w*|restart\w*|saved|records?|rows?")
    batch = has(r"batch\w*|atom\w*|bulk|all or nothing|together|as a unit|transfer\w*|move\w*|multiple (?:writes|records|rows)|rollback|roll back|partial\w*|transaction\w*|consistent snapshot|concurrent writes?|exclusive\w*")
    if store and "files.replace" in detected and has(r"persist\w*|save\w*|restart\w*|durab\w*") and "storage.visibility" not in detected:
        include("file-backed state", "files.replace")
    if has(r"durab\w*|persist\w*|last good|survive\w*"):
        for rule in ("files.flush", "files.replace", "storage.visibility"):
            if rule in detected:
                include("persistent state", rule)
    if store and batch:
        include("multi-write consistency", "storage.rollback", "storage.visibility")
    if has(r"aggregate\w*|window function\w*|group concat|string agg") or (
            has(r"sql|quer\w*") and has(r"nulls?|empty strings?|empty text")):
        include("aggregate semantics", "storage.empty-aggregate")
    if has(r"migration\w*|migrate\w*|schema changes?|database upgrade\w*|alter table|older database\w*"):
        if has(r"defaults?|column\w*|mixed versions?|older clients?|backward\w*"):
            include("upgrade compatibility", "migration.default")
        if has(r"downgrade\w*|rollback|roll back|revers\w*"):
            include("schema reversal", "migration.downgrade")
        if has(r"json|blobs?|bytes"):
            include("historical representation", "migration.json-blob")
        if has(r"backup\w*|restore\w*|database upgrade\w*"):
            include("recovery copy", "storage.backup")
    if has(r"currenc\w*|money|monetary|prices?|costs?|invoice\w*|amounts?|cents?|payments?|refunds?"):
        include("currency amounts", "money.exact")
        if has(r"round\w*|tax\w*|split\w*|discount\w*|percentage\w*|rates?|prorat\w*"):
            include("currency policy", "money.round")
    if has(r"paginat\w*|page (?:size|token)s?|cursors?|continuation\w*|next page"):
        include("paged traversal", "pagination.empty")
        if has(r"page sizes?|per page|limit\w*|resiz\w*") or "pagination.resize" in detected:
            include("page bounds", "pagination.negative", "pagination.resize")
    if has(r"queues?|enqueu\w*|brokers?|acknowledg\w*|acks?|redeliver\w*|at least once|job workers?|message consumer\w*"):
        include("work delivery", "queue.ack", "queue.duplicate")
    if has(r"retr(?:y|ies|ied|ying)|backoff|reattempt\w*"):
        include("bounded attempts", "retry.attempts")
        if has(r"budgets?|global|client wide|outage\w*|rate limit\w*|shared limit\w*"):
            include("shared retry capacity", "retry.budget")
    if has(r"local time\w*|time ?zones?|dst|daylight saving\w*|wall clock|ambiguous time\w*"):
        include("civil time", "time.fold", "time.gap")
    if has(r"form\w*|web ui|interface|dialog\w*|inputs?|dashboard|buttons?|controls?") and has(r"browser|keyboard|ui|forms?|dashboard|buttons?|dialogs?|interactive"):
        include("interactive navigation", "ui.focus")
        if has(r"validat\w*|errors?|invalid|fields?|forms?|inputs?"):
            include("input feedback", "ui.field-errors")
    if has(r"log\w*|tracing|telemetry|audit\w*"):
        if has(r"timestamp\w*|observed time|ingestion time|event time"):
            include("event provenance", "logging.observation")
        if has(r"trace\w*|spans?|correlat\w*"):
            include("trace correlation", "logging.span")
    if has(r"database backups?|restore from backup"):
        include("recovery copy", "storage.backup")
    return selected


def scoped(root, added, rules, task=None):
    broad = select(root, added, rules)
    if task is None:
        return broad
    chosen = task_rules(task, broad)
    if not chosen:
        return broad
    # A narrow request can omit existing consumers. Keep their checks in the decision set.
    ranked = {key: ["task: " + reason] + broad.get(key, []) for key, reason in chosen.items()}
    for key, refs in broad.items():
        ranked.setdefault(key, refs)
    return ranked
