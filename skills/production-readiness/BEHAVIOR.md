# Discover failures from behavior

Use this for a stateful API, UI, command or worker. The runner takes action names and observations. It does not load historical examples, infer the meaning of a field name or need a list of suspected defects. The adapter is executable project code. Review it first. Use an isolated deployment, disposable identities and local substitutes for irreversible external actions.

## Run an investigation

1. Write down known risks before testing. From the public contract and downstream readers choose actions, alternate identities, boundary inputs, reversals and a competing writer. Include a known good action from the initial state. Never encode a suspected sequence as a single action.
2. Write a Python adapter like the example below. Start with no predictor. One fresh context per sequence must restore the same baseline. Reuse a running service only if its complete state can be reset safely. Seed business prerequisites before yielding. Stop clients and dispose of temporary data in a finally block. Log diagnostics to stderr.
3. Run `python -B READY behavior tests/behavior.py`. Use READY as described in [the command guide](RUN.md). Read the JSON even on a nonzero exit. Use the shortest trace shown for each failure kind and final action. The runner does not guarantee global minimization.
4. Replay each trace twice through a second client. Compare a nearby case changing one circumstance. A missing field, hidden timer, valid audit record or incomplete reset can explain a discrepancy. Label an issue confirmed only with an independent reason, identical replays, observed impact and a passing control. Record unexpected findings separately from predicted ones.
5. Add independent expectations and run again. Use simple arithmetic, an external contract or a separate consumer. Never call production logic to compute the answer. Keep a regression test for every confirmed defect. After a fix, replay the original trace and test its neighbors.

## Adapter contract

This runnable example uses an in-memory stand-in to demonstrate the interface. Replace the stand-in with calls to the actual application before claiming coverage.

```python
from contextlib import contextmanager

ACTIONS = ["take one", "take two", "return one"]
DEPTH = 3
BUDGET = 128

@contextmanager
def fresh():
    available = 3

    def client(action):
        nonlocal available
        if action is None:
            return {"available": available, "held": 3 - available}
        delta = {"take one": -1, "take two": -2, "return one": 1}[action]
        if not 0 <= available + delta <= 3:
            return False
        available += delta
        return True

    yield client
```

Each action returns True for acceptance or False for a business rejection. Raise on a timeout, transport error, server failure or unreadable response. Use client(None) for a fresh independent observation of all state that affects future decisions. Return a nonempty, sanitized JSON object. Normalize random IDs consistently and omit irrelevant clocks. Include durable balances, ownership and external side effects. Use a synchronous wait with a deadline for eventually consistent observations. Never hide discrepancies by returning the expected state.

An optional `predict(before, action)` returns a pair of expected acceptance and complete expected state. It runs before the action on a copy. For the example:

```python
def predict(before, action):
    n = before["held"] + {"take one": 1, "take two": 2, "return one": -1}[action]
    if n < 0 or n > 3:
        return False, before
    return True, {"available": 3 - n, "held": n}
```

## Generate numerical boundary cases

For an action accepting integer fields, add an optional adapter variable like `EXAMPLES = {"cut": {"start": 2, "end": 5}}`. Include "cut" in ACTIONS. Use this only for synthetic inputs where adjacent values, zero and substituting another field's value are safe. The runner varies one top-level integer at a time, ignores booleans and runs each variant once from a fresh baseline. It allows at most 256 additional probes. Seed any prerequisites in fresh.

Implement `client(action, example=None)`. When example is provided, submit it in place of the usual payload. If using a predictor, accept `predict(before, action, example=None)` too. The reference client follows the same convention. A boundary is a question, not an assumption that the input is invalid. An incorrect acceptance usually needs a predictor or reference to detect it.

## Check long histories through a second consumer

For a repeated action such as appending a revision, set `CYCLES = {"append": 64}` in addition to ACTIONS and implement `client.recover()`. Use a count above DEPTH and at most 256. The runner adds a fresh sequence of that many attempts. It compares observations at powers of two, the preceding counts and the final count. Inspect accepted and rejected edits. A rejected edit still counts as an attempt.

Have recover export the current result, open it through a separate clean reader and return the same normalized business fields observed through client(None). For an explicit business refusal return a nonempty object describing that refusal. Raise on infrastructure errors. Do not read the expected value from the source in place of testing the consumer. A consumer probe must leave the original unchanged. Use synthetic data and account for growth in disk and memory. Checkpoints sample history lengths and do not establish the first failing length.

## Compare a known-good version

Instead of predict, define `reference()` with the same interface as fresh. Point it at an independently reset, approved build or another implementation with equivalent initial data. The runner submits the same generated actions to both and reports the first different acceptance or state per sequence. It continues checking the candidate after a difference. A historical build can contain bugs and a change may be deliberate. Confirm which outcome is right before treating a difference as a regression. No baseline comparison detects a fault shared by both builds.

## Interpret the evidence

- A rejected action must preserve the observed business state. Identical prefixes should replay consistently. Equal visible states should have the same next acceptance and state for a given action. Only use these checks where those assumptions hold. Compare both traces for a history-dependent result.
- The engine learns which successful action pairs restore the initial state. It checks whether the pair leaves a residue when both actions succeed after another operation. It also learns constant sums or differences from top-level integer fields covering at least three baseline values. Later departures are advisory. Legitimate business rules may change the relationship. Investigate before deciding. A passing run with hypotheses still needs that review.
- Depth defaults to 3 (2 through 12). The budget defaults to 128 traces and must cover every ordered pair of the 2 through 32 actions, up to 4096 traces. Within budget the runner tries every sequence of that depth. Otherwise it covers every opening pair and samples unique longer traces with seed 0. Subtract boundary_runs and the number of cycle sequences from runs before multiplying by depth. Add the sum of cycle counts and one edit per boundary run, plus observations and resets. Split large surfaces by consumer. Include important interactions across groups.
- Compare runs with space and check accepted and rejected counts. Zero rejections means rejection behavior remains untested. This explores sequential interactions. Use separate tests for real concurrency, crashes, deployment and human interaction. A clean bounded run cannot prove completeness.

## Run with the full workflow

Add `"behavior": ["tests/behavior.py"]` to the reviewed readiness.json alongside the existing release contract. Use a source-controlled relative path outside ignored folders. The discovery step never imports the adapter. The full run allows ten minutes and blocks on failed checks, invalid adapters and empty coverage. Successful results are attached to the source receipt. Verification checks the receipt without exercising the app again. Run the standalone command for adapter exceptions. Use only synthetic data because observations appear in local reports.
