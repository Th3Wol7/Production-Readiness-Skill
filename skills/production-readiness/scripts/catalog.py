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


def detect(root, added):
    signals = {key: ["explicit"] for key in added}
    for path in files(root, launchers=True):
        rel = path.relative_to(root)
        if any(s.lower() in {"test", "tests", "spec", "fixtures", "docs", "examples",
                             "samples", "__tests__"} for s in rel.parts):
            continue
        if (path.suffix in {".md", ".txt", ".json", ".toml"} or path.name.startswith("test_")
                or re.search(r"(_test\.|\.test\.|\.spec\.|\.min\.)", path.name)
                or path.stat().st_size > 1_000_000):
            continue
        for i, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if line.lstrip().startswith(("#", "//", "*", "--")):
                continue
            for key, pattern in MATCH.items():
                if len(signals.get(key, ())) < 4 and pattern.search(line):
                    refs = signals.setdefault(key, [])
                    refs.append(f"{rel.as_posix()}:{i}")
    return signals
