"""Independent evidence must belong to this candidate, journey set and reviewer."""

import copy
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

scripts = Path(__file__).resolve().parents[1] / "skills/production-readiness/scripts"
sys.path.insert(0, str(scripts))
import usability

tasks = [
    dict(
        id=k, goal="Correct the number of reserved items for Friday", mode=k, budget=14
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
                audits=2,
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
        ("ease", 2),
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
