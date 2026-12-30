"""Replay the frozen keyboard and comparison criteria from recorded attempts."""

import json
from pathlib import Path
from statistics import mean


def summarize(rows):
    keyboard = [r for r in rows if r["mode"] == "keyboard"]
    return {
        "charged": sum(r["attempts"] if r["success"] else r["budget"] for r in keyboard),
        "raw": sum(r["attempts"] for r in keyboard),
        "tabs": sum(r["tabs"] for r in keyboard),
        "keyboard": sum(r["success"] for r in keyboard),
        "together": sum(r["success"] and r["comparison"] == "together" for r in rows),
        "unknown": sum(r["comparison"] == "unknown" for r in rows),
        "choices": sum(r["outcomes"].get("chosen", False) for r in rows),
        "success": sum(r["success"] for r in rows),
        "false": sum(r["false_completion"] for r in rows),
        "severe": sum(r["serious_or_critical"] for r in rows),
        "errors": sum(r["errors"] for r in rows),
        "ease": round(mean(r["ease"] for r in rows), 3),
    }


def wins(base, skill):
    return (
        skill["charged"] < base["charged"]
        and skill["together"] > base["together"]
        and all(skill[k] >= base[k] for k in ("choices", "success", "keyboard"))
        and all(skill[k] <= base[k] for k in ("false", "severe"))
    )


def compare(rows, summarize=summarize, wins=wins, layouts=("together", "separate", "unknown")):
    arms = ("global", "skill")
    apps = sorted({r["app"] for r in rows})
    assert len(rows) == 32 and len(apps) == 2
    assert len({r["instance"] for r in rows}) == 8
    assert len({r["artifact"] for r in rows}) == 4
    results = {}
    for app in apps:
        cohort = [r for r in rows if r["app"] == app]
        for pos, mode in enumerate(("keyboard", "pointer", "touch", "keyboard")):
            group = [r for r in cohort if r["position"] == pos]
            assert {(r["arm"], r["trial"]) for r in group} == {
                (a, i) for a in arms for i in (1, 2)
            }
            assert len({(r["task"], r["goal"]) for r in group}) == 1
            for r in group:
                assert mode == r["mode"]
                assert r["budget"] == (30 if mode == "keyboard" else 14)
                assert len(r["actions"]) == r["attempts"] <= r["budget"]
                if mode == "keyboard":
                    assert set(r["actions"]) <= {"key", "type"}
                tabs = r["tab_positions"]
                assert len(tabs) == r["tabs"] and tabs == sorted(set(tabs))
                assert all(0 < t <= r["attempts"] and r["actions"][t-1] == "key" for t in tabs)
                assert r["comparison"] in layouts
                assert r["decision"] and r["audits"] >= 4 and 1 <= r["ease"] <= 7
                assert r["outcomes"] and r["correct"] == all(r["outcomes"].values())
                assert r["success"] == bool(r["claimed"] and r["correct"] and r["attempts"])
                assert r["false_completion"] == bool(r["claimed"] and not r["correct"])
                assert r["serious_or_critical"] == sum(
                    v in {"serious", "critical"} for v in r["rules_by_id"].values()
                )
        for a in arms:
            sub = [r for r in cohort if r["arm"] == a]
            assert len({r["artifact"] for r in sub}) == 1
            for i in (1, 2):
                assert len({r["instance"] for r in sub if r["trial"] == i}) == 1
        result = {a: summarize([r for r in cohort if r["arm"] == a]) for a in arms}
        result["win"] = wins(result["global"], result["skill"])
        results[app] = result
    for i in (1, 2, None):
        results[f"round {i}" if i else "overall"] = {
            a: summarize([r for r in rows if r["arm"] == a and (not i or r["trial"] == i)])
            for a in arms
        }
    results["joint_win"] = all(results[app]["win"] for app in apps)
    return results


if __name__ == "__main__":
    print(json.dumps(compare(json.loads(Path(__file__).with_name("choices-sessions.json").read_bytes())), indent=2))
