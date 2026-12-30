"""Bind independent first-use sessions to a frozen web delivery."""

import secrets

from gate import check_path, create, require

MODES = {"pointer", "touch", "keyboard"}


def validate(study, screens):
    tasks = study["tasks"]
    require(
        isinstance(study["author"], str) and study["author"].strip(),
        "Identify the builder",
    )
    require(
        isinstance(tasks, list)
        and len(tasks) >= 3
        and {t["mode"] for t in tasks} == MODES,
        "Include pointer, keyboard and touch goals",
    )
    require(
        {t["id"] for t in tasks} == screens
        and len({(t["id"], t["mode"]) for t in tasks}) == len(tasks),
        "Cover each screen, unique screen/mode pairs",
    )
    for task in tasks:
        require(
            set(task) - {"compare", "contrast", "tabLimit", "travelLimit", "followupLimit"} == {"id", "mode", "budget", "goal", "effects"}
            and isinstance(task["effects"], str)
            and (task["effects"] == "oracle" or (
                task["effects"].startswith("local:") and task["effects"][6:].strip()
            ))
            and type(task.get("contrast", False)) is bool
            and (not task.get("contrast") or task.get("compare") is True)
            and type(task["budget"]) is int
            and type(task.get("compare", False)) is bool
            and ("followupLimit" not in task or (
                type(task["followupLimit"]) is int
                and 1 <= task["followupLimit"] < task["budget"]
            ))
            and ("travelLimit" not in task or (
                task["mode"] == "keyboard"
                and type(task["travelLimit"]) is int
                and 0 <= task["travelLimit"] <= task["budget"]
            ))
            and ("tabLimit" not in task or (
                task["mode"] == "keyboard"
                and type(task["tabLimit"]) is int
                and 0 <= task["tabLimit"] <= task["budget"]
            ))
            and isinstance(task["goal"], str)
            and len(task["goal"].strip()) >= 18
            and 1 <= task["budget"] <= 100,
            "Supply goal, budget and effects (local:key or oracle). Contrast requires comparison",
        )


def issue(root, study, seal, artifact):
    packet = {
        **study,
        "report": seal,
        "artifact": artifact,
        "nonce": secrets.token_hex(20),
    }
    invitation = root / "study.json"
    invitation.unlink(missing_ok=True)
    create(invitation, packet)
    return packet


def evaluate(packet, data):
    reviewer = data["reviewer"]
    require(
        isinstance(reviewer, str)
        and reviewer.strip()
        and reviewer.strip().casefold() != packet["author"].strip().casefold(),
        "Use an independent evaluator",
    )
    require(
        all(data[k] == packet[k] for k in ("report", "artifact", "nonce")),
        "Wrong session or deployment",
    )
    rows = data["rows"]
    require(
        isinstance(rows, list) and len(rows) == len(packet["tasks"]),
        "Missing first-use sessions",
    )
    problems = []
    effort = {}
    for task, row in zip(packet["tasks"], rows):
        key = task["id"] + " " + task["mode"]
        require(
            row["id"] == task["id"] and row["mode"] == task["mode"],
            "Unexpected session",
        )
        allowed = (
            {"key", "type"}
            if task["mode"] == "keyboard"
            else {"click", "key", "type", "scroll", "select"}
        )
        actions = row["actions"]
        require(
            isinstance(actions, list) and set(actions) <= allowed, "Invalid input mode"
        )
        require(
            all(
                isinstance(row[k], str) and len(row[k].strip()) >= 8
                for k in ["first", "note"]
            ),
            "Record the first choice and observed result",
        )
        require(
            type(row["ease"]) is int
            and 1 <= row["ease"] <= 7
            and type(row["errors"]) is int
            and row["errors"] >= 0,
            "Invalid ratings",
        )
        if task["mode"] == "keyboard":
            tabs = row.get("tabs")
            require(
                isinstance(tabs, list)
                and all(type(i) is int and 1 <= i <= len(actions)
                        and actions[i - 1] == "key" for i in tabs)
                and tabs == sorted(set(tabs)),
                "Missing or invalid Tab positions",
            )
            limit = task.get("tabLimit", min(8, task["budget"]))
            travel = row.get("travel")
            require(
                isinstance(travel, list)
                and all(type(i) is int and 1 <= i <= len(actions)
                        and actions[i - 1] == "key" for i in travel)
                and travel == sorted(set(travel)) and set(tabs) <= set(travel),
                "Missing or invalid keyboard travel positions",
            )
            if travel:
                visible = row.get("travelView")
                require(isinstance(visible, list) and len(visible) == len(travel)
                        and all(type(v) is bool for v in visible),
                        "Missing keyboard visibility evidence")
                for index, seen in zip(travel, visible):
                    if not seen:
                        problems.append(f"{key} navigation input {index} lost or obscured focus")
            streak = longest = 0
            previous = -1
            for index in travel:
                streak = streak + 1 if index == previous + 1 else 1
                longest = max(longest, streak)
                previous = index
            maximum = task.get("travelLimit", min(4, task["budget"]))
            effort[key] = {
                "actions": len(actions), "tabs": len(tabs), "limit": limit,
                "longestTravel": longest, "travelLimit": maximum,
            }
            if longest > maximum:
                problems.append(f"{key} used {longest} consecutive navigation keys, limit {maximum}")
            if len(tabs) > limit:
                problems.append(f"{key} used {len(tabs)} Tabs, limit {limit}")
        effects = row.get("effects")
        require(isinstance(effects, dict) and effects.get("source") == task["effects"],
                "Missing or mismatched state observer")
        commits = effects.get("commits")
        counts = effects.get("changes")
        outside = effects.get("outside")
        require(
            isinstance(counts, list) and len(counts) == len(actions)
            and all(type(n) is int and n >= 0 for n in counts)
            and type(outside) is int and outside >= 0
            and isinstance(commits, list)
            and all(type(i) is int and 1 <= i <= len(actions)
                    and actions[i - 1] != "scroll" and i not in row.get("tabs", []) for i in commits)
            and commits == sorted(set(commits)),
            "Invalid business effect trace",
        )
        if outside or any(n and i not in commits for i, n in enumerate(counts, 1)):
            problems.append(key + " changed data outside intended commits")
        if any(n > 1 for n in counts):
            problems.append(key + " multiple storage changes in one input")
        if "followupLimit" in task:
            trace = row.get("continuity")
            require(isinstance(trace, dict), "Missing continuity evidence")
            if len(commits) < 2 or any(counts[i-1] != 1 for i in commits):
                problems.append(key + " needs two or more distinct saved changes")
            if trace.get("receipt") is not True:
                problems.append(key + " missing visible result after reload")
            if task["mode"] == "keyboard":
                focus = trace.get("focus")
                if not isinstance(focus, list) or len(focus) != len(commits) or not all(v is True for v in focus):
                    problems.append(key + " lost visible keyboard focus after save")
            for a, b in zip(commits, commits[1:]):
                if b - a > task["followupLimit"]:
                    problems.append(f"{key} took {b-a} inputs between saves")
        if task.get("compare"):
            choice = row.get("comparison")
            require(
                isinstance(choice, dict)
                and isinstance(choice.get("reason"), str)
                and len(choice["reason"].strip()) >= 12
                and type(choice.get("audit")) is int
                and type(row["audits"]) is int
                and 2 <= choice["audit"] <= row["audits"] - 2,
                "Missing comparison observation before reload",
            )
            if task.get("contrast") and (
                type(choice.get("answer")) is not int or choice.get("correct") is not True
                or choice.get("layout") != "visible" or choice.get("displayed") is not True
            ):
                problems.append(key + " missing visible and correct comparison")
            if choice.get("beforeCommit") is not True or choice.get("layout") not in {"visible", "scroll"}:
                problems.append(key + " required memory or lacked comparison evidence")
        checks = row["checks"]
        issues = row["issues"]
        require(
            isinstance(issues, dict)
            and set(issues.values())
            <= {"critical", "serious", "moderate", "minor", "unknown"},
            "Invalid audit",
        )
        if not (
            isinstance(checks, dict)
            and checks
            and all(v is True for v in checks.values())
            and row["claimed"] is True
            and 0 < len(actions) <= task["budget"]
            and ("key" if task["mode"] == "keyboard" else "click") in actions
            and row["overflow"] is False
            and row["dialogs"] == 0
            and type(row["audits"]) is int
            and row["audits"] >= 3
            and row["ease"] >= 5
            and row["errors"] == 0
            and not set(issues.values()) & {"critical", "serious", "unknown"}
        ):
            problems.append(key)
    require(not problems, "Blocked user tasks: " + ", ".join(problems))
    return {
        "completed": len(rows),
        "keyboard": effort,
        "reviewer": reviewer,
        "errors": sum(r["errors"] for r in rows),
        "ease": [r["ease"] for r in rows],
        "rules": sorted({rule for r in rows for rule in r["issues"]}),
    }


def review(root, action, study, seal, artifact, parse):
    if action == "run":
        issue(root, study, seal, artifact)
        return "UNVERIFIED until a fresh evaluator completes study.json"
    paths = [root / name for name in ("study.json", "usability.json")]
    for path in paths:
        require(path.is_file(), "Missing independent evaluation")
        check_path(path)
    packet, data = (parse(p.read_bytes()) for p in paths)
    require(
        packet
        == {**study, "report": seal, "artifact": artifact, "nonce": packet["nonce"]},
        "Study changed",
    )
    return evaluate(packet, data)
