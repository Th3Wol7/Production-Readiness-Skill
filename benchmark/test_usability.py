"""Independent evidence must belong to this candidate, journey set and reviewer."""

import copy
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

scripts = Path(__file__).resolve().parents[1] / "skills/production-readiness/scripts"
sys.path.insert(0, str(scripts))
import usability

tasks = [
    dict(
        id=k, goal="Correct the number of reserved items for Friday", mode=k, budget=14, effects="local:book"
    )
    for k in ["pointer", "keyboard", "touch"]
]
study = dict(tasks=tasks, author="designer")
usability.validate(study, {"pointer", "keyboard", "touch"})
with TemporaryDirectory() as tmp:
    root = Path(tmp)
    packet = usability.issue(root, study, "seal", "artifact")
    rows = []
    for task in tasks:
        rows.append(
            dict(
                id=task["id"],
                mode=task["mode"],
                actions=["key"] if task["mode"] == "keyboard" else ["click"],
                checks={"saved": True},
                claimed=True,
                errors=0,
                overflow=False,
                dialogs=0,
                issues={},
                effects=dict(source="local:book", commits=[], changes=[0], outside=0),
                audits=3,
                tabs=[], travel=[],
                first="I expect reservations under the date",
                note="The new number was visible after reloading",
                ease=6,
            )
        )
    report = dict(
        report="seal",
        artifact="artifact",
        nonce=packet["nonce"],
        reviewer="observer",
        rows=rows,
    )

    def verify(data):
        return usability.evaluate(packet, data)

    assert verify(report)["completed"] == 3
    explicit = copy.deepcopy(report)
    explicit["rows"][1]["effects"].update(commits=[1], changes=[1])
    assert verify(explicit)["completed"] == 3
    variant = copy.deepcopy(packet)
    variant["tasks"][1].update(compare=True, contrast=True, tabLimit=0)
    usability.validate(variant, {"pointer", "keyboard", "touch"})
    compared = copy.deepcopy(report)
    choice = dict(layout="visible", displayed=True, correct=True, answer=0, beforeCommit=True, audit=2, reason="I could compare both totals above the selector")
    compared["rows"][1].update(comparison=choice, audits=4)
    assert usability.evaluate(variant, compared)["keyboard"]["keyboard keyboard"]["limit"] == 0
    for change in ({"tabs": [1]}, {"tabs": [2]}, {"tabs": [1, 1]}, {"tabs": None},
                   {"effects": None},
                   {"effects": dict(rows[1]["effects"], changes=[1])},
                   {"effects": dict(rows[1]["effects"], commits=[1], changes=[2])},
                   {"effects": dict(rows[1]["effects"], changes=[])},
                   {"effects": dict(rows[1]["effects"], source="local:other")},
                   {"effects": dict(rows[1]["effects"], changes=[2])},
                   {"effects": dict(rows[1]["effects"], outside=1)},
                   {"comparison": dict(choice, beforeCommit=False)},
                   {"comparison": dict(choice, correct=False)},
                   {"comparison": dict(choice, layout="scroll")},
                   {"comparison": dict(choice, displayed=False)},
                   {"travel": [0]},
                   {"travel": None},
                   {"comparison": None}, {"comparison": dict(choice, audit=3)},
                   {"comparison": dict(choice, layout="separate")},
                   {"comparison": dict(choice, layout="unknown")}):
        bad = copy.deepcopy(compared)
        bad["rows"][1].update(change)
        try:
            usability.evaluate(variant, bad)
        except ValueError:
            continue
        raise AssertionError(change)

    follow = copy.deepcopy(packet)
    follow["tasks"][1]["followupLimit"] = 2
    usability.validate(follow, {"pointer", "keyboard", "touch"})
    for receipt, focus, gap in [(True, True, 2), (False, True, 2), (True, False, 2), (True, True, 3)]:
        trial = copy.deepcopy(report)
        trial["rows"][1].update(
            actions=["key"] * (1 + gap),
            effects=dict(source="local:book", commits=[1, gap+1], changes=[1]+[0]*(gap-1)+[1], outside=0),
            continuity=dict(receipt=receipt, focus=[focus, True]))
        try:
            usability.evaluate(follow, trial)
        except ValueError:
            assert not (receipt and focus and gap <= 2)
        else:
            assert receipt and focus and gap <= 2

    for visibility in (None, [], [False], [1]):
        trial = copy.deepcopy(report)
        trial["rows"][1].update(tabs=[1], travel=[1], travelView=visibility)
        try:
            verify(trial)
        except ValueError:
            continue
        raise AssertionError("Accepted missing or obscured keyboard focus")

    for count in (4, 5):
        trial = copy.deepcopy(report)
        trial["rows"][1].update(
            actions=["key"] * (count + 1),
            tabs=[1, 2], travel=list(range(1, count + 1)), travelView=[True] * count,
            effects=dict(source="local:book", commits=[], changes=[0] * (count + 1), outside=0),
        )
        try:
            result = verify(trial)
        except ValueError as error:
            assert count == 5 and "consecutive navigation" in str(error)
        else:
            assert count == 4 and result["keyboard"]["keyboard keyboard"]["longestTravel"] == 4

    # Both narrow rental sessions completed but exposed different friction.
    history = Path(__file__).with_name("usability-sessions.json")
    rejected = []
    for r in json.loads(history.read_bytes()):
        task = dict(effects="local:book", id=r["task"], mode=r["mode"], budget=r["budget"])
        sample = dict(
            r,
            id=task["id"],
            tabs=[], travel=[],  # Legacy records lack Tab telemetry. Replay the rating and error rules only.
            effects=dict(source="local:book", commits=[], changes=[0]*len(r["actions"]), outside=0),
            checks=r["outcomes"],
            claimed=bool(r["claimed"]),
            overflow=bool(r["overflow"]),
            issues=r["rules_by_id"],
            note=r["experience"],
        )
        try:
            usability.evaluate({**packet, "tasks": [task]}, {**report, "rows": [sample]})
        except ValueError:
            rejected.append((r["task"], r["trial"]))
    assert rejected == [("glass", 1), ("glass", 2)]

    for field, val in (
        ("reviewer", "Designer"),
        ("nonce", "wrong"),
        ("report", "old"),
        ("artifact", "other"),
        ("rows", rows[:2]),
    ):
        try:
            verify({**report, field: val})
        except ValueError:
            continue
        raise AssertionError(field)
    for field, val in (
        ("checks", {"saved": False}),
        ("ease", 4),
        ("errors", 1),
        ("audits", 2),
        ("actions", ["key", "scroll"]),
        ("actions", []),
        ("issues", {"label": "critical"}),
        ("overflow", True),
        ("claimed", False),
        ("audits", 0),
        ("actions", ["click"]),
        ("actions", ["key"] * 15),
    ):
        bad = copy.deepcopy(report)
        bad["rows"][1][field] = val
        try:
            verify(bad)
        except ValueError:
            continue
        raise AssertionError(field)
print("Usability gate passed")
