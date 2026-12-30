"""Run the applicable readiness checks, or dispatch one tool with its native arguments."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True

import behavior
import catalog
import discover
import engine
import experience
import gate
import history
import impact
import operations
import sweep

HERE = Path(__file__).resolve().parent
TOOLS = ("model", "behavior", "intent", "operations", "sweep", "discover", "handoffs", "contrasts", "retain", "preserve",
         "gate", "engine", "finish", "browser", "usability")
ACTIONS = ("impact", "lookup", "suggest", "catalog", "scan", "init", "reconcile",
           "extend", "freeze", "run", "verify")
EXTRAS = ("preserve", "contrasts", "handoffs", "retain")
CONFIG = Path("readiness.json")
RECEIPT = gate.STATE / "workflow.sha256"


def command(tool, *args):
    if tool in ACTIONS:
        return command("engine", tool, *args)
    gate.require(tool in TOOLS, "Unknown tool")
    if tool in ("browser", "usability"):
        return ["node", HERE / (tool + ".cjs"), *args]
    # Some installations retain an earlier gate for previously frozen contracts.
    if tool == "gate" and (HERE / "gate-v2.py").is_file():
        tool = "gate-v2"
    return [sys.executable, "-B", HERE / (tool + ".py"), *args]


def read(path):
    gate.check_path(path)
    return engine.parse(path.read_bytes())


def arguments(values):
    return (isinstance(values, list) and bool(values)
            and all(isinstance(v, str) and v and "\0" not in v for v in values))


def settings():
    data = read(CONFIG) if CONFIG.exists() or CONFIG.is_symlink() else {}
    gate.require(isinstance(data, dict) and set(data) <= {*EXTRAS, "model", "behavior", "intent", "operations", "release", "implementation", "study"},
                 "Unknown readiness.json option")
    for name, value in data.items():
        if name in EXTRAS:
            gate.require(isinstance(value, list) and value and all(arguments(a) for a in value),
                         f"{name} needs a list of argument lists")
        else:
            gate.require(arguments(value), f"{name} needs an argument list")
    if "model" in data:
        args = data["model"]
        gate.require("--shape" not in args, "A shape preview cannot verify behavior")
        gate.require("--" in args and "{port}" in args[args.index("--")+1:],
                     "Supply the reviewed model launch command")
        spec = Path(args[0])
        gate.require(spec.is_file() and not spec.is_absolute() and ".." not in spec.parts
                     and not gate.IGNORED.intersection(spec.parts) and gate.STATE not in spec.parents,
                     "Keep the API description in reviewed project source")
    if "operations" in data:
        args = data["operations"]
        gate.require(len(args) >= 5 and args[-4] == "--adapter" and args[-2] == "--seal"
                     and all(not a.startswith("-") for a in args[:-4]), "Supply discovery sources, --adapter and --seal")
        behavior.check_adapter(args[-3])
    if "intent" in data:
        args = data["intent"]
        gate.require(len(args) == 3 and args[1] == "--seal", "Supply an adapter and --seal file")
        behavior.check_adapter(args[0])
    if "behavior" in data:
        gate.require(len(data["behavior"]) == 1, "Supply one reviewed behavior adapter")
        behavior.check_adapter(data["behavior"][0])
    for name in EXTRAS:
        for args in data.get(name, []):
            switches = args[:args.index("--")] if "--" in args else args
            gate.require(not any(a == "-h" or (a.startswith("--") and
                         ("--help".startswith(a) or "--fixture-only".startswith(a))) for a in switches),
                         "Workflow checks must exercise real outcomes")
    return data


def inspect(options, config, report):
    root = Path.cwd().resolve()
    if gate.STATE.exists() or gate.STATE.is_symlink():
        gate.check_path(gate.STATE)
    plan = read(engine.PLAN) if engine.PLAN.exists() else {}
    frozen_task = plan.get("request", {}).get("path")
    path = options.task_file or (Path(frozen_task) if frozen_task else None)
    task = engine.request(path)[0] if path else ""
    if frozen_task:
        gate.require(path.resolve() == Path(frozen_task).resolve(), "Use the planned task file")
    report["sweep"] = sweep.scan(root)
    if task:
        report["impact"], code = impact.analyze(root, task)
    else:
        code = dict(impact.sources(root))
    signals = {}
    catalog.inspect(root, [], signals)
    report["scan"] = catalog.scoped(root, plan.get("added", []), catalog.load(), task or None)
    report["suggest"] = history.search(options.terms or task, signals)
    selected = options.implementation or config.get("implementation")
    providers = [Path(p).resolve(strict=True) for p in selected] if selected else [
        root / name for name in code if (root / name).suffix.lower() in discover.SUFFIXES
    ]
    if providers:
        gate.require(all(root in p.parents for p in providers), "Select implementation inside project")
        gaps, omitted = discover.inventory(root, providers)
        report["discover"] = {"candidates": gaps, "omitted": omitted}
    surfaces = {}
    for name, content in code.items():
        experience.scan(surfaces, name, content)
    report["web_signals"] = [k for k in surfaces if k.startswith("surface:")]
    report["model_sources"] = sorted(p.name for p in root.glob("*openapi*.json") if p.is_file())
    report["configured"] = sorted(config)
    report["operation_sources"] = sorted(set(report["model_sources"]) |
                                         {n for n in ("brief.md", "help.txt") if Path(n).is_file()})
    if report["operation_sources"]:
        try:
            report["operation_priorities"] = operations.priorities(operations.discover(report["operation_sources"]))
        except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
            report["operation_review"] = str(exc)
    report["not_configured"] = [key for key in (*EXTRAS, "model", "behavior", "intent", "operations", "release", "study") if key not in config]
    report["contracts"] = [name for name, p in (("engine", engine.PLAN), ("gate", gate.PLAN))
                           if p.exists()]
    if engine.PLAN.exists():
        report["reconcile"] = reconcile(plan)
    return path


def reconcile(plan):
    base = gate.digest(engine.PLAN.read_bytes())
    if engine.LOCK.exists():
        gate.require(read(engine.LOCK)["plan"] == base, "Changed frozen plan")
        engine.extensions(plan, base)
    return engine.prepare(plan, catalog.load(), reconcile=True)


def execute(options, report):
    config = settings()
    path = inspect(options, config, report)
    steps = report["steps"] = []

    def step(tool, *args):
        name = tool + (" " + str(args[0]) if tool in ("engine", "finish", "gate") else "")
        result = subprocess.run(command(tool, *args), stdout=subprocess.DEVNULL, check=False)
        steps.append({"step": name, "exit": result.returncode})
        gate.require(result.returncode == 0, name + " failed. Inspect its evidence or run it separately.")

    if options.init:
        gate.require(not engine.PLAN.exists(), "Existing plan. Review reconcile instead")
        web = options.web or bool(report["web_signals"])
        flags = ["--task-file", str(path)] if path else []
        if web or options.delivery or options.fresh_only:
            gate.require(path, "Provide --task-file for delivery")
            flags.append("--delivery")
            if web:
                flags.append("--web")
            if options.fresh_only:
                flags.append("--fresh-only")
        step("engine", "init", *flags)
        report["contracts"].append("engine")
        report["reconcile"] = reconcile(read(engine.PLAN))
        report["next"] = "Review .readiness/obligations.json and freeze independently expected checks"
        return "PLANNING"
    if not (options.run or options.verify):
        return "DISCOVERY"

    contracts = report["contracts"]
    gate.require(contracts, "No reviewed contract. Initialize and freeze the applicable plan")
    gate.require("engine" in contracts or not report["web_signals"], "Web delivery needs engine coverage")
    if "engine" in contracts:
        delta = report["reconcile"]
        gate.require(not delta["missing"] and not delta["pending"], "Resolve discovery before running")
        gate.require(engine.LOCK.exists(), "Freeze obligations first")
        lock = read(engine.LOCK)
        flags = ["--driver", lock["driver"]["path"]]
        if "launcher" in lock:
            flags += ["--launcher", lock["launcher"]["path"]]
        if report["web_signals"]:
            gate.require(engine.delivery.DISCOVERY.exists() and read(engine.delivery.DISCOVERY).get("web"),
                         "Browser interface detected. Review delivery scope with --web")
    if "study" in config:
        gate.require("engine" in contracts and "study" in read(engine.PLAN),
                     "A study requires a frozen web plan")
    if "gate" in contracts:
        gate.require(gate.LOCK.exists(), "Freeze the release contract first")

    release = config.get("release")
    explorers = [tool for tool in ("model", "behavior", "intent", "operations") if tool in config]
    versions = {tool: gate.digest((HERE / (tool + ".py")).read_bytes()) for tool in explorers}
    if "operations" in explorers:
        for helper in ("behavior", "handoffs"):
            versions[helper] = gate.digest((HERE / (helper + ".py")).read_bytes())
    if "model" in explorers or "intent" in explorers or "operations" in explorers:
        versions["semantics"] = gate.digest((HERE / "semantics.py").read_bytes())
    if "intent" in explorers:
        for helper in ("behavior", "handoffs", "scenarios"):
            versions[helper] = gate.digest((HERE / (helper + ".py")).read_bytes())
    before = gate.snapshot()
    if options.run:
        RECEIPT.unlink(missing_ok=True)
        for args in config.get("preserve", []):
            step("preserve", *args)
        if release:
            step("finish", "run", "--", *release)
        for tool in explorers:
            result = subprocess.run(command(tool, *config[tool]), capture_output=True,
                                    timeout=600, check=False)
            steps.append({"step": tool, "exit": result.returncode})
            gate.require(result.stdout, f"{tool} failed. Run it separately for diagnostics")
            trial = report[tool] = engine.parse(result.stdout)
            gate.require(result.returncode == 0 and trial["status"] == "PASSED" and
                         trial["runs"] > 0 and not trial["violations"], "Inspect behavior counterexamples")
        if "gate" in contracts:
            step("gate", "run")
        if "engine" in contracts:
            step("engine", "run", *flags)
        gate.require(config == settings() and before == gate.snapshot(), "Workflow inputs changed during execution")
    elif config or RECEIPT.exists():
        receipt = read(RECEIPT)
        if explorers:
            gate.require(isinstance(receipt, dict) and receipt["versions"] == versions,
                         "Behavior evidence stale. Repeat --run")
            for tool in explorers:
                trial = report[tool] = receipt[tool]
                gate.require(trial["status"] == "PASSED" and trial["runs"] > 0 and not trial["violations"],
                             "Invalid exploration evidence")
            receipt = receipt["source"]
        gate.require(receipt == before, "Workflow evidence missing or stale. Repeat --run")
    for tool in ("contrasts", "handoffs", "retain"):
        for args in config.get(tool, []):
            step(tool, *args)
    if release:
        step("finish", "verify", "--", *release)
    if "gate" in contracts:
        step("gate", "verify")
    if options.run:
        receipt = before
        if explorers:
            receipt = {"source": before, "versions": versions, **{k: report[k] for k in explorers}}
        gate.create(RECEIPT, receipt)
    if "engine" in contracts:
        if "study" in read(engine.PLAN):
            report["review"] = ["visual-review.json", "study.json", "usability.json"]
            if options.run:
                if "study" in config:
                    session = subprocess.run(config["study"], stdout=sys.stderr, check=False)
                    steps.append({"step": "study", "exit": session.returncode})
                    gate.require(session.returncode == 0, "Independent session failed")
                    packet = read(gate.STATE / "study.json")
                    report["study"] = engine.usability.evaluate(packet, read(gate.STATE / "usability.json"))
                report["next"] = "Complete visual review and independent study, then use --verify"
                return "REVIEW"
        step("engine", "verify")
    gate.require(before == gate.snapshot(), "Source changed during verification")
    return "VERIFIED"


def main():
    args = sys.argv[1:]
    if args and args[0] in TOOLS + ACTIONS:
        try:
            return subprocess.call(command(*args))
        except OSError as error:
            sys.exit(f"BLOCKED: {error}")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False,
        epilog="Standalone tools: " + ", ".join(TOOLS + ACTIONS))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--init", action="store_true", help="discover and initialize an engine plan")
    mode.add_argument("--run", action="store_true", help="execute reviewed project commands and verify")
    mode.add_argument("--verify", action="store_true", help="verify existing evidence without rerunning probes")
    for name in ("web", "delivery", "fresh-only"):
        parser.add_argument("--" + name, action="store_true", help="initialization only")
    parser.add_argument("--task-file", type=Path)
    parser.add_argument("--terms", help="focus historical search, use - to read UTF-8 from stdin")
    parser.add_argument("--implementation", nargs="+", help="producer paths for consumer discovery")
    options = parser.parse_args(args)
    if not options.init and (options.web or options.delivery or options.fresh_only):
        parser.error("Use scope flags with --init")
    report = {}
    try:
        if options.terms == "-":
            options.terms = sys.stdin.buffer.read(65536).decode("utf8", errors="replace")
        status = execute(options, report)
    except (OSError, ValueError, KeyError, AttributeError, TypeError, RecursionError, subprocess.TimeoutExpired) as exc:
        status = "BLOCKED"
        report["reason"] = str(exc)
    print(json.dumps({"status": status, **report}))
    return {"BLOCKED": 1, "REVIEW": 2}.get(status, 0)


if __name__ == "__main__":
    raise SystemExit(main())
