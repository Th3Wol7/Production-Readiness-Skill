"""Derive behavior contrasts and bind browser evidence to the tested release."""

import re
import struct

from gate import STATE, check_path, create, digest, require

CONTRASTS = {
    "batch": (
        r"\b(import\w*|archive\w*|bulk|batches|batch|csv|zip|restore\w*|upload\w*)\b",
        "Break a middle item, omit or add a member, duplicate an identity and collide with existing state. Check rollback and retry.",
    ),
    "history": (
        r"\b(old|legacy|restore\w*|revision\w*|edition\w*|history|upgrade\w*)\b",
        "Retain terminal and older records, round-trip all children and original receipts. Reconcile derived totals after two boots.",
    ),
    "race": (
        r"\b(concurrent\w*|stale|revision\w*|version\w*|capacity|remaining|reserve\w*|quota)\b",
        "Race two distinct clients against the final slot or revision. Also race identical confirmations and verify one effect.",
    ),
    "transition": (
        r"\b(cancel\w*|close\w*|finish\w*|approv\w*|mov\w*|reassign\w*|hold|pause\w*|active)\b",
        "Try late changes, earlier versions and cancellation on either side of the transition. Retry blocked work after release.",
    ),
    "reader": (
        r"\b(report\w*|calendar\w*|ledger\w*|export\w*|subscription\w*|reconcil\w*|receipt\w*|dashboard\w*)\b",
        "Read through each original client, old and new owners, exports and totals after replay, reassignment and restart.",
    ),
    "bounds": (
        r"\b(range\w*|limit\w*|size\w*|interval\w*|amount\w*|minimum|maximum|overlap\w*|between|positive)\b",
        "Try exact endpoints, one outside each, enclosing intervals, wrong types and empty input. Prove a failed edit preserves prior data.",
    ),
    "access": (
        r"\b(owner\w*|permission\w*|role\w*|assign\w*|private|tenant\w*|staff|badge\w*)\b",
        "Try missing, foreign and previous identities through alternate entrypoints, imports, deep links and stored references.",
    ),
    "replay": (
        r"\b(retr\w+|replay\w*|offline|queue\w*|idempoten\w*|duplicate\w*|resubmit\w*)\b",
        "Repeat identical and changed requests after another mutation and replacement. Reconcile downstream effects and original responses.",
    ),
}
REVIEW = ("navigation", "layout", "keyboard", "feedback", "exposure", "alternatives", "friction", "wording", "continuity", "hierarchy")
TEMPLATE = STATE / "visual-review.json"


def scan(anchors, rel, text):
    for i, line in enumerate(text.splitlines(), 1):
        for key, (pattern, _) in CONTRASTS.items():
            if re.search(pattern, line, re.IGNORECASE):
                anchors.setdefault(f"contrast:{key}:{rel}", []).append(f"{rel}:{i}")
        if (
            not rel.endswith(".md")
            and rel != "task"
            and re.search(
                r"<(?:button|input|form|select|textarea|a\s+href|dialog)\b|data-testid=|addEventListener\(['\"](?:submit|click)",
                line,
                re.IGNORECASE,
            )
        ):
            anchors.setdefault("surface:" + rel, []).append(f"{rel}:{i}")


def screens(journeys):
    return {row["screen"] for row in journeys.values() if "screen" in row}


def validate(inventory, journeys, excluded):
    web = inventory.get("web", False)
    seen = set()
    for name, row in journeys.items():
        if not web:
            require("screen" not in row, "Use --web for browser journeys")
            continue
        if "screen" in row:
            key = row["screen"]
            require(
                re.fullmatch("[a-z][a-z0-9-]{0,54}", key)
                and key not in seen
                and "service" not in row,
                "Each screen needs a unique slug",
            )
            seen.add(key)
        else:
            require(
                isinstance(row.get("service"), str)
                and len(row["service"].strip()) >= 20
                and not any(k.startswith("surface:") for k in row["covers"]),
                "Map a screen or justify a service-only journey: " + name,
            )
    if web:
        require(
            seen and not any(k.startswith("surface:") for k in excluded),
            "Missing browser coverage",
        )


def screenshot(folder, phase, file, width, phone):
    path = folder / file
    check_path(path)
    require(
        path.is_file() and 100 < path.stat().st_size <= 12_000_000,
        "Invalid screenshot",
    )
    raw = path.read_bytes()
    require(
        raw.startswith(b"\x89PNG\r\n\x1a\n")
        and struct.unpack(">II", raw[16:24]) == (width, 800 if phone else 850),
        "Unexpected screenshot dimensions",
    )
    name = f"{phase}-{digest(raw)}.png"
    target = STATE / name
    if target.exists():
        check_path(target)
        require(digest(target.read_bytes()) == digest(raw), "Screenshot changed")
    else:
        with target.open("xb") as stream:
            stream.write(raw)
    return name


def capture(folder, phase, journeys, read):
    rows = read(folder, "browser.json", None)
    pending = {(k, m) for k in screens(journeys) for m in ("desktop", "phone")}
    evidence = []
    for row in rows:
        key, mode = row["screen"], row["mode"]
        require((key, mode) in pending, "Unexpected browser journey")
        pending.remove((key, mode))
        events = set(row["events"])
        phone = mode == "phone"
        require(
            "touchstart" in events
            if phone
            else "Tab" in events and bool(events & {"Enter", " "}),
            "Missing input evidence",
        )
        states = row["states"]
        width = 360 if phone else 1366
        require(
            len(states) >= 2
            and states[0]["width"] == width
            and (not phone or states[-1]["width"] == 320)
            and all(
                s["overflow"] is False
                and (s["width"] == width or (phone and s["width"] == 320))
                for s in states
            ),
            "Check layout and viewport",
        )
        frames = [f"{key}-{mode}-{i}.png" for i in range(len(states))]
        require(row["frames"] == frames and row["file"] == frames[-2 if phone else -1],
                "Missing journey frames")
        images = [screenshot(folder, phase, file, state["width"], phone)
                  for file, state in zip(frames, states)]
        evidence.append(
            {
                "file": images[-2 if phone else -1],
                "frames": images,
                "screen": key,
                "mode": mode,
                "states": states,
                "events": sorted(events),
            }
        )
    require(not pending, "Missing browser journeys")
    return evidence


def review(action, proof, seal, parse):
    flags = set()
    views = set()
    for rows in proof.values():
        for item in rows:
            views.add(item["screen"] + "/" + item["mode"])
            for state in item["states"]:
                flags.update(state["copy"])
            for name in item["frames"]:
                path = STATE / name
                check_path(path)
                require(digest(path.read_bytes()) == path.stem.split("-", 1)[1],
                        "Changed screenshot")
    if action == "run":
        TEMPLATE.unlink(missing_ok=True)
        create(
            TEMPLATE,
            {
                "report": seal, "pass": False, "findings": dict.fromkeys(REVIEW, ""),
                "copy_review": dict.fromkeys(sorted(flags), ""),
                "frame_review": dict.fromkeys(sorted(views), ""),
            },
        )
        return "UNVERIFIED until images reviewed and verify passes"
    check_path(TEMPLATE)
    data = parse(TEMPLATE.read_bytes())
    frames = data.get("frame_review")
    require(
        isinstance(frames, dict) and set(frames) == views
        and all(isinstance(value, str) and len(value.strip()) >= 40 for value in frames.values())
        and len(set(frames.values())) == len(views),
        "Inspect entry, decision and result frames separately on desktop and phone",
    )
    notes = data["findings"]
    resolutions = data.get("copy_review")
    require(
        isinstance(resolutions, dict) and set(resolutions) == flags
        and all(isinstance(v, str) and len(v.strip()) >= 24 for v in resolutions.values())
        and len(set(resolutions.values())) == len(flags),
        "Review each wording signal against the rendered task and explain retained exceptions",
    )
    require(
        data["report"] == seal
        and data["pass"] is True
        and set(notes) == set(REVIEW)
        and all(isinstance(v, str) and len(v.strip()) >= 24 for v in notes.values())
        and len(set(notes.values())) == len(REVIEW),
        "Inspect screenshots and complete the current visual review",
    )
    return "reviewed"
