"""Inventory potential promises and reconcile a frozen journey map with live observations."""

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import catalog
import experience
import history
import impact
from gate import STATE, check_path, digest

DISCOVERY = STATE / "discovery.json"
ROLES = {"success", "reject", "downstream", "recovery", "existing"}
ROUTE = re.compile(
    r"""(?:\b(?:GET|PUT|POST|PATCH|DELETE|HEAD)\s+|(?:\.(?:get|post|put|delete|patch|route)|\bpath)\(\s*["']|(?:path|url|route)\s*==\s*["'])(/[\w/:.{}<>-]*)""",
    re.IGNORECASE,
)
BOUNDARIES = {
    "write": r"\b(?:insert into|update \w+ set|delete from|commit|save|write_text|write_bytes|persist|upsert)\b",
    "reader": r"\b(?:select .+ from|fetchall|fetchone|read_text|listdir|export|download|render|serialize)\b",
    "handoff": r"\b(?:enqueue|publish|worker|webhook|callback|urlopen|fetch|requests|sendmail|dispatch)\b",
    "upgrade": r"\b(?:alter table|create table|migrate|backfill|schema_version)\b",
    "control": r"\b(?:authorize|permission|role|tenant|quota|capacity|limit|expires|etag|if-match|idempotency)\b",
}


def inventory(task, rows, web=False, fresh=False):
    root = Path.cwd()
    anchors = {
        f"request:{i}": [f"task:{i}"]
        for i, s in enumerate(task.splitlines(), 1)
        if s.strip()
    }
    experience.scan(anchors, "task", task)
    for path in [
        *root.glob("*.md"),
        *((root / "docs").rglob("*.md") if not (root / "docs").is_symlink() else []),
    ]:
        if any(p.is_symlink() for p in [path, *path.parents]) or not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        if path.stat().st_size > 1_000_000:
            anchors["document:" + rel] = [rel]
            continue
        lines = path.read_text(encoding="utf8", errors="replace").splitlines()
        experience.scan(anchors, rel, "\n".join(lines))
        for i, line in enumerate(lines, 1):
            if i == 1 or re.match(r"^#{1,4} ", line):
                anchors[f"document:{rel}:{i}"] = [f"{rel}:{i}"]
            for route in ROUTE.findall(line):
                anchors.setdefault("route:" + route, []).append(f"{rel}:{i}")
    for rel, text in impact.sources(root):
        experience.scan(anchors, rel, text)
        for i, line in enumerate(text.splitlines(), 1):
            ref = f"{rel}:{i}"
            for route in ROUTE.findall(line):
                anchors.setdefault("route:" + route, []).append(ref)
            for kind, pattern in BOUNDARIES.items():
                if re.search(pattern, line, re.IGNORECASE):
                    anchors.setdefault(kind + ":" + rel, []).append(ref)
    evidence = {}
    catalog.inspect(root, [], evidence)
    matches = history.search(task, evidence)
    experiments = matches["experiments"]
    for row in experiments:
        anchors["experiment:" + row["id"]] = row["evidence"]
    return {
        "anchors": anchors,
        "web": web or any(k.startswith("surface:") for k in anchors),
        "fresh_only": fresh,
        "contrasts": {
            k: v[1]
            for k, v in experience.CONTRASTS.items()
            if any(a.startswith(f"contrast:{k}:") for a in anchors)
        },
        "experiments": experiments,
        "request_only": matches.get("request_only", []),
        "next_offsets": matches["next_offsets"],
        "fix_leads": matches["fix_leads"],
        "release_leads": matches["release_leads"],
        "obligations": rows,
        "impact": impact.analyze(root, task)[0],
    }


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate(plan, expected, parse):
    check_path(DISCOVERY)
    raw = DISCOVERY.read_bytes()
    require(plan["discovery"] == digest(raw) and "request" in plan, "Changed discovery")
    discovered = parse(raw)
    anchors = set(discovered["anchors"])
    if not discovered.get("web"):
        for rel, text in impact.sources(Path.cwd()):
            found = {}
            experience.scan(found, rel, text)
            require(
                not any(k.startswith("surface:") for k in found),
                "New web interface. Review the delivery plan with --web",
            )
    excluded = plan["outside"]
    require(
        isinstance(excluded, dict)
        and all(
            not k.startswith("request:") and isinstance(v, str) and len(v.strip()) >= 12
            for k, v in excluded.items()
        ),
        "Explain exclusions, never exclude requests",
    )
    covered = set()
    linked = set()
    journeys = plan["journeys"]
    require(isinstance(journeys, dict) and journeys, "Map user journeys")
    experience.validate(discovered, journeys, excluded)
    primary = set()
    for name, row in journeys.items():
        keys = row["covers"]
        require(
            name.strip() and isinstance(keys, list) and keys,
            "Name and link each journey",
        )
        covered.update(keys)
        checks = row["checks"]
        require(set(checks) == ROLES, "Missing journey role in " + name)
        used = set()
        for cases in checks.values():
            require(
                isinstance(cases, list)
                and cases
                and not used.intersection(cases)
                and set(cases) <= expected.keys(),
                "Link distinct observations in " + name,
            )
            used.update(cases)
        require(
            set(checks["success"]) - primary,
            "Provide a distinct primary result for " + name,
        )
        primary.update(checks["success"])
        linked.update(used)
    require(
        not covered.intersection(excluded) and covered.union(excluded) == anchors,
        "Unresolved anchors " + str(sorted(anchors - covered - excluded.keys())),
    )
    require(
        linked == expected.keys(),
        "Unlinked observations " + str(sorted(expected.keys() - linked)),
    )


def launcher(path):
    require(
        path and path.suffix == ".py" and path.is_file(),
        "Supply reviewed Python launcher",
    )
    check_path(path)
    return {"path": str(path.resolve()), "digest": digest(path.read_bytes())}


def deploy(path, driver, expected, journeys, read, compare, fresh_only=False):
    browser = {}
    web = experience.screens(journeys)
    receipts = {}
    instances = set()
    missed = {}
    for phase in ("fresh",) if fresh_only else ("fresh", "upgrade"):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp).resolve()
            subprocess.run(
                [
                    sys.executable,
                    "-B",
                    path,
                    driver,
                    *(["--upgrade"] if receipts else []),
                ],
                env=dict(
                    os.environ,
                    READINESS_PHASE=phase,
                    READINESS_EVIDENCE=str(folder),
                    READINESS_BROWSER=str(
                        Path(__file__).with_name("browser.cjs").resolve()
                    ),
                ),
                stdin=subprocess.DEVNULL,
                stdout=sys.stderr,
                check=True,
                timeout=600,
            )
            receipt = read(folder, "deployment.json", None)
            require(
                set(receipt) == {"artifact", "before", "after", "previous"},
                "Malformed deployment",
            )
            for field in ("artifact", "before", "after"):
                require(
                    isinstance(receipt[field], str) and receipt[field].strip(),
                    "Missing instance or artifact",
                )
            for field in ("before", "after"):
                require(
                    receipt[field] not in instances, "Instance not replaced or reused"
                )
                instances.add(receipt[field])
            previous = receipt["previous"]
            if receipts:
                require(
                    receipt["artifact"] == receipts["fresh"]["artifact"]
                    and isinstance(previous, str)
                    and previous.strip()
                    and previous != receipt["artifact"],
                    "Inconsistent upgrade artifacts",
                )
            else:
                require(previous is None, "Expected clean deployment")
            if web:
                browser[phase] = experience.capture(folder, phase, journeys, read)
            receipts[phase] = receipt
            missed[phase] = compare(folder, expected, read(folder, "actual.json", None))
    failed = set().union(*missed.values())
    incomplete = {
        name: sorted(bad)
        for name, row in journeys.items()
        if (bad := failed.intersection(set().union(*row["checks"].values())))
    }
    return {
        "deployments": receipts,
        "browser": browser,
        "upgrade_tested": not fresh_only,
        "missed": missed,
        "incomplete": incomplete,
        "complete": len(journeys) - len(incomplete),
    }
