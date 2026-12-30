"""Behavioral checks require neither a defect label nor a knowledge store."""

import sys
from contextlib import contextmanager
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]).resolve() / "scripts"))
import behavior


def run(fault=None, **options):
    @contextmanager
    def fresh():
        state = {"left": 6, "right": 0}
        hidden = False

        def step(action):
            nonlocal hidden
            if action is None:
                return state
            amount = {"x": 1, "y": 2, "z": -1}[action]
            if not 0 <= state["right"] + amount <= 6:
                if fault == "partial":
                    state["left"] -= 1
                if fault == "hidden":
                    hidden = True
                return False
            if hidden:
                return False
            if fault == "residue" and action == "z" and state["right"] > 1:
                state["left"] -= 1
            state["left"] -= amount
            state["right"] += amount
            return True

        def recover():
            return (
                {"refused": True} if fault == "reader" and state["right"] > 3 else state
            )

        step.recover = recover
        yield step

    if options.pop("paired", False):
        options["reference"] = fresh
    return behavior.explore(dict(fresh=fresh, ACTIONS=["x", "y", "z"], **options))


growth = run("reader", CYCLES={"x": 6})
assert [c["count"] for c in growth["checkpoints"]] == [1, 2, 3, 4, 6]
assert growth["violations"][0]["kind"] == "consumer divergence"
assert len(growth["violations"][0]["trace"]) == 4
assert not run(CYCLES={"x": 6})["violations"]
clean = run()
paired = run(paired=True)
assert paired["reference"] and paired["status"] == "PASSED"


@contextmanager
def wrong():
    def action(name):
        return {"left": 6, "right": 0} if name is None else False

    yield action


assert run(reference=wrong)["violations"][0]["kind"] == "reference divergence"
assert clean["runs"] == clean["space"] == 27
assert clean["accepted"] + clean["rejected"] == 81
assert clean["rejected"] and not clean["hypotheses"] and not clean["violations"]
assert run("partial")["violations"][0]["kind"] == "rejection changed state"
hidden = run("hidden")
assert hidden["status"] == "BLOCKED"
assert any(
    x["kind"] == "history dependent" and x["trace"] != x["compare"]
    for x in hidden["violations"]
)
drift = run("residue")
assert drift["status"] == "PASSED"
assert {x["kind"] for x in drift["hypotheses"]} == {
    "integer relation",
    "conditional reversal",
}
assert run(predict=lambda state, action: (True, state))["status"] == "BLOCKED"
neighbors = behavior.boundaries({"x": {"a": 3, "b": 7, "c": True}}, ["x", "y"])
assert len(neighbors) == 8
assert any(data["a"] == data["b"] for _, data in neighbors.values())
assert all(data["c"] is True for _, data in neighbors.values())
sample = list(behavior.traces("xyz", 6, 15))
assert len(set(sample)) == 15 and len({s[:2] for s in sample}) == 9
assert sample == list(behavior.traces("xyz", 6, 15))
for bad in ({"BUDGET": 8}, {"DEPTH": 1}, {"BUDGET": 4097}):
    try:
        run(**bad)
    except ValueError:
        continue
    raise AssertionError(bad)
print(
    "Reset, acceptance, hidden history, inferred relations, model and sampling passed"
)
