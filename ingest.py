"""Stage public fix leads for review. No checkout, patch or executable content is fetched."""

import argparse
import concurrent.futures
import json
import os
import re
import subprocess
import tempfile
import time
from datetime import date
from pathlib import Path

DATA = Path(__file__).resolve().parent / "skills/production-readiness/knowledge"
BASE = DATA / "fixes.json"
SOURCES = json.loads((DATA / "failures.json").read_bytes())
CURATED = {r["sha"] for source in SOURCES.values() for r in source["records"]}
FIX = re.compile(
    r"\b(fix(?:es|ed)?|avoid|prevent|regression|crash(?:es)?|incorrect|wrong|panic|hang|"
    r"leak|race|deadlock|broken|bug|restore|corruption|overflow|handle missing|infinite loop)\b",
    re.IGNORECASE,
)
NOISE = re.compile(
    r"\b(docs?|document(?:ed|ing|ation)?|doctrees?|docstrings?|typos?|changelog|release notes|backport|bump(?:ed)?|deps|"
    r"revert|lint|formatting|flaky|tests?|test_\w*|testing|ci|chore|comments?|translations?|agents?|fixup|readme|spelling|workflows?|"
    r"prompt|instructions?|secrets?|credentials?|tokens?=)\b|https?://|@|\$\{|[<>|]",
    re.IGNORECASE,
)
SHA = re.compile("[0-9a-f]{40}")
FILTER = r'[.[]|[.sha,(.parents|length),.commit.committer.date,(.commit.message|split("\n")[0])]]'


def read(path):
    def unique(pairs):
        data = dict(pairs)
        if len(data) != len(pairs):
            raise ValueError("Duplicate JSON key")
        return data

    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def useful(title):
    return (
        20 <= len(title) <= 180
        and title.isprintable()
        and len(re.findall(r"[a-zA-Z]{3,}", title)) >= 4
        and FIX.search(title)
        and not NOISE.search(title)
    )


def validate(data, base):
    if not isinstance(data, dict) or set(data) != set(SOURCES):
        raise ValueError("Expected all reference projects")
    seen = set(CURATED)
    for name, source in SOURCES.items():
        group = data[name]
        if (
            set(group) != {"repository", "records"}
            or group["repository"] != source["repository"]
            or not group["records"]
        ):
            raise ValueError(f"Invalid source or empty records for {name}")
        rows = {}
        titles = set()
        for row in group["records"]:
            sha, title = row["sha"], row["title"]
            if (
                set(row) != {"sha", "date", "title"}
                or not SHA.fullmatch(sha)
                or sha in seen
                or not useful(title)
                or title.casefold() in titles
                or date.fromisoformat(row["date"]).isoformat() != row["date"]
            ):
                raise ValueError(f"Invalid or duplicate record for {name}")
            seen.add(sha)
            titles.add(title.casefold())
            rows[sha] = row
        if base and any(rows.get(r["sha"]) != r for r in base[name]["records"]):
            raise ValueError(
                f"Candidate removed or rewrote existing evidence for {name}"
            )


def fetch(repo, page, head):
    endpoint = f"repos/{repo}/commits?per_page=100&page={page}"
    if head:
        endpoint += "&sha=" + head
    for attempt in range(3):
        try:
            return json.loads(
                subprocess.check_output(
                    ["gh", "api", "--hostname", "github.com", endpoint, "--jq", FILTER],
                    timeout=60,
                )
            )
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            if attempt == 2:
                raise
            time.sleep(2**attempt)


def collect(name, prior, pages, excluded):
    repo = SOURCES[name]["repository"]
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
        raise ValueError("Invalid repository")
    rows = {r["sha"]: r for r in prior.get(name, {}).get("records", [])}
    titles = {r["title"].casefold() for r in rows.values()}
    head = None
    for page in range(1, pages + 1):
        batch = fetch(repo, page, head)
        if not batch:
            if page == 1:
                raise ValueError(f"Empty upstream response for {name}")
            break
        if page == 1:
            head = batch[0][0]
            if not SHA.fullmatch(head):
                raise ValueError("Malformed head")
        for sha, parents, timestamp, raw in batch:
            if parents != 1 or sha in rows or sha in CURATED:
                continue
            title = " ".join(raw.split())
            key = title.casefold()
            if (
                useful(title)
                and key not in titles
                and not any(t in key for t in excluded)
            ):
                rows[sha] = {"sha": sha, "title": title, "date": timestamp[:10]}
                titles.add(key)
        if len(batch) < 100:
            break
    ordered = sorted(rows.values(), key=lambda r: (r["date"], r["sha"]), reverse=True)
    return {"repository": repo, "records": ordered}


def refresh(out, pages):
    if out.is_symlink() or out.resolve() == BASE:
        raise ValueError("Stage into a separate, regular candidate file")
    base = read(BASE) if BASE.exists() else {}
    prior = read(out) if out.exists() else base
    if prior or out.exists():
        validate(prior, base)
    excluded = [
        s.strip().casefold()
        for s in os.getenv("READINESS_EXCLUDE_TERMS", "").split(",")
        if s.strip()
    ]
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        results = pool.map(lambda name: collect(name, prior, pages, excluded), SOURCES)
        data = dict(zip(SOURCES, results))
    validate(data, prior)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as stage:
        temp = Path(stage) / "candidate.json"
        with temp.open("w", encoding="utf8", newline="\n") as stream:
            json.dump(data, stream, ensure_ascii=False, separators=(",\n", ":"))
            stream.write("\n")
        validate(read(temp), prior)
        temp.replace(out)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="command", required=True)
    check = actions.add_parser("check", help="offline structure and retention check")
    check.add_argument("path", nargs="?", type=Path, default=BASE)
    build = actions.add_parser(
        "refresh", help="read public commit metadata using an authenticated gh CLI"
    )
    build.add_argument("--out", type=Path, required=True)
    build.add_argument("--pages", type=int, choices=range(1, 25), default=3)
    args = parser.parse_args()
    if args.command == "refresh":
        data = refresh(args.out, args.pages)
    else:
        data = read(args.path)
        validate(data, read(BASE))
    print(
        len(data),
        "projects,",
        sum(len(g["records"]) for g in data.values()),
        "fix leads",
    )


if __name__ == "__main__":
    main()
