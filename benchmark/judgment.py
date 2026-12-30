"""Replay the prespecified comparison from the independent operator records."""

import json
from pathlib import Path
from statistics import mean


def summarize(rows):
    return {
        "easy": sum(r["success"] and r["ease"] >= 6 and not r["errors"] for r in rows),
        "success": sum(r["success"] for r in rows),
        "keyboard": sum(r["success"] for r in rows if r["mode"] == "keyboard"),
        "false": sum(r["false_completion"] for r in rows),
        "severe": sum(r["serious_or_critical"] for r in rows),
        "actions": sum(r["attempts"] for r in rows),
        "errors": sum(r["errors"] for r in rows),
        "ease": round(mean(r["ease"] for r in rows), 2),
    }


def wins(base, assisted):
    return (
        assisted["easy"] > base["easy"]
        and assisted["success"] >= base["success"]
        and assisted["keyboard"] >= base["keyboard"]
        and assisted["false"] <= base["false"]
        and assisted["severe"] <= base["severe"]
    )


def compare(records):
    budgets = {"pointer": 16, "keyboard": 38, "touch": 16}
    arms = ("global", "skill")
    apps = {r["app"] for r in records}
    assert len(apps) == 2 and len(records) == 24
    report = {}
    for app in sorted(apps):
        rows = [r for r in records if r["app"] == app]
        assert len({r["instance"] for r in rows}) == 4
        assert len({r["artifact"] for r in rows}) == 2
        for mode, budget in budgets.items():
            group = [r for r in rows if r["mode"] == mode]
            assert {(r["arm"], r["trial"]) for r in group} == {
                (arm, i) for arm in arms for i in (1, 2)
            }
            assert len({(r["task"], r["goal"]) for r in group}) == 1
            for r in group:
                assert 0 < r["attempts"] == len(r["actions"]) <= budget == r["budget"]
                assert 1 <= r["ease"] <= 7 and r["errors"] >= 0
                assert r["outcomes"] and r["correct"] == all(r["outcomes"].values())
                assert r["success"] == bool(r["claimed"] and r["correct"])
                assert r["false_completion"] == bool(r["claimed"] and not r["correct"])
                assert r["serious_or_critical"] == sum(
                    v in {"serious", "critical"} for v in r["rules_by_id"].values()
                )
        result = {}
        for arm in arms:
            sub = [r for r in rows if r["arm"] == arm]
            assert len({r["artifact"] for r in sub}) == 1
            result[arm] = summarize(sub)
        result["win"] = wins(result["global"], result["skill"])
        report[app] = result
    for i in (1, 2):
        report[f"round {i}"] = {
            a: summarize([r for r in records if r["arm"] == a and r["trial"] == i])
            for a in arms
        }
    report["consistent"] = all(report[a]["win"] for a in apps)
    return report


if __name__ == "__main__":
    path = Path(__file__).with_name("judgment-sessions.json")
    print(json.dumps(compare(json.loads(path.read_bytes())), indent=2))
