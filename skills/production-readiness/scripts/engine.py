"""Adjudicate versioned engineering obligations using explicit, reviewed observations."""

import argparse
import csv
import json
import re
import sqlite3
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import catalog
import delivery
import experience
import history
import impact
import usability
from gate import STATE, check_path, create, digest, snapshot, unique_keys
from handoffs import canonical

PLAN = STATE / "obligations.json"
LOCK = STATE / "obligations.lock.json"
REPORT = STATE / "observations.json"
SEAL = STATE / "observations.sha256"


class Invalid(ValueError):
    pass


def insist(condition, reason):
    if not condition:
        raise Invalid(reason)


def parse(raw):
    data = json.loads(raw, object_pairs_hook=unique_keys)
    canonical(data)
    return data


def read_artifact(folder, name, expected):
    insist(
        re.fullmatch(r"[a-zA-Z0-9_-]+\.(json|txt|csv|sqlite)", name),
        "Invalid artifact name",
    )
    path = folder / name
    check_path(path)
    insist(
        path.is_file() and path.stat().st_size <= 16_000_000, "Invalid artifact size"
    )
    if path.suffix == ".json":
        return parse(path.read_bytes())
    if path.suffix == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as stream:
            return list(csv.reader(stream, strict=True))
    if path.suffix == ".txt":
        return path.read_text(encoding="utf-8")
    insist(isinstance(expected, dict) and expected, "Specify expected tables")
    db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
    try:
        db.execute("PRAGMA trusted_schema=OFF")
        insist(
            db.execute("PRAGMA quick_check").fetchall() == [("ok",)]
            and db.execute("PRAGMA foreign_key_check").fetchone() is None,
            "Database consistency",
        )
        data = {}
        for table in expected:
            insist(re.fullmatch(r"[a-zA-Z_]\w*", table), "Invalid table")
            rows = db.execute(f'SELECT * FROM "{table}" LIMIT 10001').fetchall()
            insist(len(rows) <= 10000, "Use a smaller database fixture")
            data[table] = sorted(rows, key=canonical)
        return data
    finally:
        db.close()


def request(path):
    check_path(path)
    insist(
        path.is_file() and path.stat().st_size <= 65536, "Use a short requirement file"
    )
    raw = path.read_bytes()
    text = raw.decode("utf-8-sig")
    insist(text.strip(), "Empty requirements")
    return text, {"path": path.as_posix(), "sha256": digest(raw)}


def extend(plan, patch):
    decisions = patch["decisions"]
    insist(set(patch) == {"decisions", "links"} and isinstance(decisions, dict)
           and decisions and not plan["decisions"].keys() & decisions.keys(),
           "Extensions must add decisions without replacing any")
    plan["decisions"].update(decisions)
    links = patch["links"]
    insist(isinstance(links, dict), "Use journey names for links")
    for name, roles in links.items():
        for role, cases in roles.items():
            insist(isinstance(cases, list) and cases, "Link new observations")
            plan["journeys"][name]["checks"][role].extend(cases)


def extensions(plan, base):
    hashes = []
    for index, path in enumerate(sorted(STATE.glob("extension-*.json")), 1):
        check_path(path)
        raw = path.read_bytes()
        record = parse(raw)
        insist(path.name == f"extension-{index:04}.json"
               and record["base"] == base and record["prior"] == hashes
               and record["digest"] == digest(canonical(record["patch"]).encode()),
               "Changed extension history")
        extend(plan, record["patch"])
        hashes.append(digest(raw))
    return hashes


def prepare(plan, rules, reconcile=False):
    insist(
        set(plan)
        - (
            {"request", "journeys", "discovery", "outside", "study"}
            if delivery.DISCOVERY.exists()
            else {"request"}
        )
        == {"added", "decisions", "catalog"}
        and isinstance(plan["added"], list)
        and all(k in catalog.MATCH for k in plan["added"]),
        "Invalid scope",
    )
    insist(
        plan["catalog"] == digest(catalog.PACK.read_bytes()),
        "Catalog changed. Review again",
    )
    task = None
    if "request" in plan:
        task, record = request(Path(plan["request"]["path"]))
        insist(record == plan["request"], "Task changed. Review again")
    signals = catalog.scoped(Path.cwd(), plan["added"], rules, task)
    decisions = plan["decisions"]
    insist(isinstance(decisions, dict), "Malformed decisions")
    missing = sorted(signals.keys() - decisions.keys())
    if reconcile:
        return {
            "missing": {k: signals[k] for k in missing},
            "pending": sorted(k for k, row in decisions.items() if not row),
            "patch": {"decisions": {k: {} for k in missing}, "links": {}},
        }
    insist(not missing, "Missing or new obligations: " + ", ".join(missing)
           + ". Run reconcile and review the evidence")
    expected = {}
    for key, decision in decisions.items():
        insist(
            key in rules or re.fullmatch(r"local\.[a-z0-9.-]+", key),
            "Unknown obligation",
        )
        insist(isinstance(decision, dict), "Malformed decision")
        if set(decision) == {"exclude"}:
            reason = decision["exclude"]
            insist(
                key in rules and isinstance(reason, str) and len(reason.strip()) >= 12,
                "Explain each exclusion",
            )
            continue
        insist(
            set(decision) == {"expect"}
            and isinstance(decision["expect"], dict)
            and decision["expect"],
            "Resolve pending obligations",
        )
        for case, value in decision["expect"].items():
            insist(
                case.strip() and case not in expected, "Use unique observation names"
            )
            expected[case] = (key, value)
    insist(expected, "No positive obligations")
    if delivery.DISCOVERY.exists():
        delivery.validate(plan, expected, parse)
        screens = experience.screens(plan["journeys"])
        if screens:
            insist("study" in plan, "Provide independent usability goals")
            usability.validate(plan["study"], screens)
        else:
            insist("study" not in plan, "Use --web for usability")
    return expected


def observe(driver, expected):
    with tempfile.TemporaryDirectory() as temp, tempfile.TemporaryFile() as output:
        folder = Path(temp).resolve()
        result = subprocess.run(
            [sys.executable, "-B", driver, str(folder)],
            stdin=subprocess.DEVNULL,
            stdout=output,
            stderr=subprocess.DEVNULL,
            timeout=180,
        )
        insist(
            result.returncode == 0 and output.tell() <= 1_000_000,
            "Adapter failed or output too large",
        )
        output.seek(0)
        data = parse(output.read())
        return sorted({expected[c][0] for c in compare(folder, expected, data)})


def compare(folder, expected, data):
    insist(
        isinstance(data, dict)
        and set(data) == {k for k in expected if not k.startswith("@")},
        "Unexpected or missing observations",
    )
    failures = set()
    for case, (key, value) in expected.items():
        try:
            actual = (
                read_artifact(folder, case[1:], value)
                if case.startswith("@")
                else data[case]
            )
            if canonical(value) != canonical(actual):
                failures.add(case)
        except (OSError, ValueError, sqlite3.Error, csv.Error, TypeError):
            failures.add(case)
    return sorted(failures)


def adapter(name):
    path = Path(name)
    insist(
        not path.is_absolute()
        and path.suffix == ".py"
        and ".." not in path.parts
        and path.parts[0] != STATE.name
        and path.is_file(),
        "Use an in-project Python probe",
    )
    for part in [path, *path.parents]:
        check_path(part)
    return {"path": path.as_posix(), "digest": digest(path.read_bytes())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=(
            "impact",
            "lookup",
            "suggest",
            "catalog",
            "scan",
            "init",
            "reconcile",
            "extend",
            "freeze",
            "run",
            "verify",
        ),
    )
    parser.add_argument(
        "--add", action="append", choices=sorted(catalog.MATCH), default=[]
    )
    parser.add_argument("--terms")
    parser.add_argument("--offset", type=int)
    parser.add_argument("--task-file", type=Path)
    parser.add_argument("--driver", type=Path)
    parser.add_argument("--delivery", action="store_true")
    parser.add_argument("--launcher", type=Path)
    parser.add_argument("--web", action="store_true")
    parser.add_argument("--fresh-only", action="store_true")
    args = parser.parse_args()
    if (args.web or args.fresh_only) and not args.delivery:
        parser.error("--web and --fresh-only require --delivery")
    if args.delivery and (args.action not in ("scan", "init") or not args.task_file):
        parser.error("Delivery requires scan/init and --task-file")
    if args.launcher and args.action not in ("freeze", "run"):
        parser.error("Use --launcher for freeze and run")
    action = args.action
    if args.offset is not None and (args.offset < 0 or action not in ("lookup", "suggest")):
        parser.error("Use a nonnegative --offset with lookup or suggest")
    if action == "impact":
        if not args.task_file or args.add or args.driver or args.terms:
            parser.error("impact requires only --task-file")
        return impact.analyze(Path.cwd(), request(args.task_file)[0])[0]
    if args.task_file and action not in ("scan", "init"):
        parser.error("--task-file is for scan and init")
    if bool(args.driver) != (action in ("freeze", "run")) or (
        args.add and action not in ("init", "scan")
    ):
        parser.error("Use --driver for freeze/run and --add only for scan/init")
    if action in ("lookup", "suggest"):
        evidence = None
        if action == "suggest":
            evidence = {}
            catalog.inspect(Path.cwd(), [], evidence)
        return history.search(args.terms or "", evidence, offset=args.offset or 0)
    if args.terms:
        parser.error("--terms is for lookup or suggest")
    rules = catalog.load()
    if action == "catalog":
        return list(rules.values())
    if action in ("scan", "init"):
        task, record = request(args.task_file) if args.task_file else (None, None)
        signals = catalog.scoped(Path.cwd(), args.add, rules, task)
        rows = [dict(rules[k], evidence=refs) for k, refs in signals.items()]
        if task:
            for row in rows:
                refs = row["evidence"]
                row["priority"] = (
                    "requested"
                    if "explicit" in refs or refs[0].startswith("task: ")
                    else "existing"
                )
        extra = {}
        if args.delivery:
            inventory = delivery.inventory(task, rows, args.web, args.fresh_only)
            if action == "scan":
                return inventory
        if action == "init":
            STATE.mkdir(exist_ok=True)
            check_path(STATE)
            if args.delivery:
                insist(not PLAN.exists(), "Existing plan")
                create(delivery.DISCOVERY, inventory)
                extra = {
                    **(
                        {"study": {"author": "", "tasks": []}}
                        if inventory["web"]
                        else {}
                    ),
                    "journeys": {},
                    "outside": {},
                    "discovery": digest(delivery.DISCOVERY.read_bytes()),
                }
            create(
                PLAN,
                {
                    **extra,
                    **({"request": record} if record else {}),
                    "catalog": digest(catalog.PACK.read_bytes()),
                    "added": args.add,
                    "decisions": {r["id"]: {} for r in rows},
                },
            )
        return inventory if args.delivery else rows
    check_path(STATE)
    marker = STATE / "checking-obligations"
    marker.mkdir()
    try:
        for path in (PLAN, LOCK, REPORT, SEAL):
            if path.exists() or path.is_symlink():
                check_path(path)
        if action == "run":
            SEAL.unlink(missing_ok=True)
            REPORT.unlink(missing_ok=True)
        raw = PLAN.read_bytes()
        plan = parse(raw)
        base = digest(raw)
        history_hashes = extensions(plan, base)
        if action == "reconcile":
            return prepare(plan, rules, reconcile=True)
        live = "discovery" in plan
        if action in ("freeze", "run"):
            insist(bool(args.launcher) == live, "Supply --launcher only for delivery")
        if action == "freeze":
            insist(not history_hashes, "Review existing extensions")
            expected = prepare(plan, rules)
            extra = {"launcher": delivery.launcher(args.launcher)} if live else {}
            create(LOCK, {**extra, "plan": digest(raw), "driver": adapter(args.driver)})
            return {"frozen": len(expected)}
        lock = parse(LOCK.read_bytes())
        driver = lock["driver"]["path"]
        path = Path(lock["launcher"]["path"]) if live else None
        extra = {"launcher": delivery.launcher(path)} if live else {}
        if args.launcher:
            insist(
                delivery.launcher(args.launcher) == extra["launcher"],
                "Confirm frozen launcher",
            )
        insist(
            lock == {**extra, "plan": digest(raw), "driver": adapter(driver)},
            "Changed plan or adapter",
        )
        if action == "extend":
            draft = STATE / "extension.json"
            check_path(draft)
            patch = parse(draft.read_bytes())
            missing = prepare(plan, rules, reconcile=True)["missing"]
            insist(set(patch["decisions"]) == set(missing), "Resolve exactly the new obligations")
            extend(plan, patch)
            prepare(plan, rules)
            target = STATE / f"extension-{len(history_hashes)+1:04}.json"
            create(target, {"base": base, "prior": history_hashes, "patch": patch,
                            "digest": digest(canonical(patch).encode())})
            return {"extended": sorted(missing), "file": target.name}
        expected = prepare(plan, rules)
        if action == "run":
            insist(args.driver.as_posix() == driver, "Confirm frozen probe")

        def context():
            scripts = Path(__file__).resolve().parent
            return {
                "task": request(Path(plan["request"]["path"]))[1]
                if "request" in plan
                else None,
                "extensions": extensions(parse(raw), base),
                "source": snapshot(),
                "root": str(Path.cwd().resolve()),
                "interpreter": sys.executable,
                "version": sys.version,
                "inputs": [
                    digest(p.read_bytes())
                    for p in (
                        PLAN,
                        LOCK,
                        catalog.PACK,
                        history.INDEX,
                        history.CARDS,
                        history.FAILURES,
                        history.FIXES,
                        history.VOCAB,
                        *([delivery.DISCOVERY, path] if live else []),
                        *(
                            scripts / x
                            for x in (
                                "engine.py",
                                "delivery.py",
                                "experience.py",
                                "browser.cjs",
                                "usability.py",
                                "usability.cjs",
                                "catalog.py",
                                "impact.py",
                                "history.py",
                                "gate.py",
                                "handoffs.py",
                                "discover.py",
                            )
                        ),
                    )
                ],
            }

        before = context()
        insist(before["extensions"] == history_hashes, "Scope changed before execution")
        if action == "run":
            details = {}
            if live:
                details = delivery.deploy(
                    path,
                    driver,
                    expected,
                    plan["journeys"],
                    read_artifact,
                    compare,
                    parse(delivery.DISCOVERY.read_bytes()).get("fresh_only", False),
                )
                failed = sorted(
                    {
                        expected[c][0]
                        for cases in details["missed"].values()
                        for c in cases
                    }
                )
            else:
                failed = observe(driver, expected)
            insist(before == context(), "Inputs changed during execution")
            create(
                REPORT,
                {
                    "context": before,
                    "details": details,
                    "failed": failed,
                    "finished": time.time(),
                },
            )
            SEAL.write_text(digest(REPORT.read_bytes()), encoding="ascii")
        data = REPORT.read_bytes()
        insist(digest(data) == SEAL.read_text(encoding="ascii"), "Changed results")
        result = parse(data)
        insist(
            result["context"] == before
            and 0 <= time.time() - result["finished"] <= 86400,
            "Stale evidence",
        )
        if result["details"].get("browser"):
            result["details"]["visual_review"] = experience.review(
                action, result["details"]["browser"], digest(data), parse
            )
            if not result["failed"]:
                result["details"]["usability"] = usability.review(
                    STATE,
                    action,
                    plan["study"],
                    digest(data),
                    result["details"]["deployments"]["fresh"]["artifact"],
                    parse,
                )
        if result["failed"]:
            print(json.dumps({**result["details"], "failed": result["failed"]}))
            raise SystemExit(1)
        return {
            **result["details"],
            "verified_observations": len(expected),
            "covered": len({k for k, v in expected.values()}),
            "excluded": sum("exclude" in c for c in plan["decisions"].values()),
        }
    finally:
        marker.rmdir()


if __name__ == "__main__":
    try:
        print(json.dumps(main(), ensure_ascii=True))
    except (Invalid, ValueError) as error:
        sys.exit(f"UNVERIFIED: {error}")
    except (
        OSError,
        KeyError,
        TypeError,
        AttributeError,
        ValueError,
        RecursionError,
        subprocess.CalledProcessError,
        subprocess.TimeoutExpired,
    ):
        sys.exit(
            "UNVERIFIED: check plan coverage, adapter, artifacts, frozen inputs and evidence age"
        )
