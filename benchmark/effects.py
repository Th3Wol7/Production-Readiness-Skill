"""Replay the visible comparison and unintended write study."""

import json
from pathlib import Path

import choices


def summary(rows):
    result = choices.summarize(rows)
    del result["together"]
    result.update(
        primary=sum(
            r["success"] and r["gap"] and r["comparison"] == "visible" and not r["unexpected"]
            for r in rows
        ),
        visible=sum(r["comparison"] == "visible" for r in rows),
        gap=sum(r["gap"] for r in rows),
        unexpected=sum(r["unexpected"] for r in rows),
        actions=sum(r["attempts"] for r in rows),
        effort=sum(r["attempts"] if r["success"] else r["budget"] for r in rows),
    )
    return result


def win(base, skill):
    return (
        skill["primary"] > base["primary"]
        and skill["unexpected"] == 0
        and all(skill[k] >= base[k] for k in ("success", "keyboard"))
        and all(skill[k] <= base[k] for k in ("false", "severe"))
    )


def replay(rows):
    answers = {}
    for r in rows:
        trace = r["effects"]
        assert trace["source"] == "local:book"
        changes = trace["changes"]
        commits = trace["commits"]
        assert len(changes) == r["attempts"]
        assert all(type(n) is int and n >= 0 for n in [*changes, trace["outside"]])
        assert commits == sorted(set(commits))
        assert all(1 <= i <= len(changes) and i not in r["tab_positions"] for i in commits)
        assert r["unexpected"] == trace["outside"] + sum(
            n for i, n in enumerate(changes, 1) if i not in commits
        )
        assert type(r["expected"]) is int
        assert answers.setdefault((r["app"], r["task"]), r["expected"]) == r["expected"]
        assert r["answer"] is None or type(r["answer"]) is int
        assert r["gap"] == (r["answer"] == r["expected"])
    return choices.compare(rows, summary, win, ("visible", "scroll", "separate", "unknown"))


if __name__ == "__main__":
    data = Path(__file__).with_name("effects-sessions.json")
    print(json.dumps(replay(json.loads(data.read_bytes())), indent=2))
