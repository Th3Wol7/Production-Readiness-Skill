"""Exploratory follow-up after a ceiling result. Never pool with primary scores."""

import sys
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import judge
from judge import cue, edit, report, run, snap, test, ticket


def repeat(label, path, payload, expected):
    gate = Barrier(6)

    def call(_):
        gate.wait(timeout=5)
        return judge.send(path, payload)

    with ThreadPoolExecutor(6) as pool:
        actual = list(pool.map(call, range(6)))
    judge.record(
        label,
        all(judge.same(x, [200, expected]) for x in actual),
        dict(path=path, payload=payload, expected=expected, actual=actual),
    )


def captions(after):
    path = "/tracks/L/edit"
    cues = [
        cue(f"n{i}", i, 86400000, f"L{96 - i:02}", "水\ncafé\t\u0301")
        for i in range(96)
    ]
    original = edit(0, "B-1", *cues)
    expected = snap(1, *cues)
    if after:
        test(
            "caption.recovery.C.retry",
            (path, original, expected),
            ("/tracks/L/1", None, expected),
        )
        return
    repeat("caption.concurrency.C.retry", path, original, expected)
    test(
        "caption.player.H.ties",
        (
            "/tracks/L/1/clip?end=86400000&start=86399999",
            None,
            snap(1, *(dict(c, start=0, end=1) for c in reversed(cues))),
        ),
    )
    shifted = [dict(c, lane="one", start=i, end=i + 1) for i, c in enumerate(cues)]
    test(
        "caption.edit.C.rewrite",
        (path, edit(1, "B-2", *reversed(shifted)), snap(2, *shifted)),
    )
    test("caption.history.H.large", ("/tracks/L/100000000000000000000", None, 404))
    test("caption.edit.C.large", (path, edit(10**28, "B-3", *cues), 409))
    test("caption.edit.H.id", ("/tracks/Bad%0A/edit", original, 400))


def fiber(after):
    base = "/mills/K/"
    path = base + "run"
    huge = 10**28
    supply = (path, run("1", [], A=huge), ticket("1", {}, A=huge))
    flags = ["m02", "m16", "root"]
    blocked = (base + "lots/leaf", None, report("leaf", 48, *flags))
    if after:
        test("fiber.recovery.C.ticket", supply, (base + "lots/A", None, report("A", 1)))
        test(
            "fiber.recovery.C.lineage",
            blocked,
            (base + "release", {"lot": "root"}, report("root", 0)),
            (base + "lots/leaf", None, report("leaf", 48, *flags[:2])),
        )
        return
    repeat(
        "fiber.concurrency.C.retry",
        path,
        run("race", [], q=17),
        ticket("race", {}, q=17),
    )
    test(
        "fiber.mass.C.integer",
        supply,
        (
            path,
            run("2", [("A", huge - 1)], a=huge - 1),
            ticket("2", {"A": 1}, a=huge - 1),
        ),
    )
    parts = {f"m{i:02}": 1 for i in range(48)}
    test(
        "fiber.lineage.C.diamond",
        (path, run("3", [], root=48), ticket("3", {}, root=48)),
        (path, run("4", [("root", 48)], **parts), ticket("4", {"root": 0}, **parts)),
        (
            path,
            run("5", parts.items(), leaf=48),
            ticket("5", dict.fromkeys(parts, 0), leaf=48),
        ),
    )
    test(
        "fiber.lineage.C.holds",
        *[(base + "hold", {"lot": k}, report(k, 0, k)) for k in flags],
        blocked,
    )


if __name__ == "__main__":
    judge.captions = captions
    judge.fiber = fiber
    judge.main(*sys.argv[1:])
