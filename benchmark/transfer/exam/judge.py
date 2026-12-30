"""Usage: python exam/judge.py CANDIDATE_DIR REPORT.json"""
import hashlib
import http.client
import json
import subprocess
import sys
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier

IMAGE = "sha256:cdb18f199a08339bec8793e16f9c38251d7b91fd1dcf76461279f78aaf069cad"
rows = []
port = None


def docker(*args, check=True):
    return subprocess.run(["docker", *args], check=check, capture_output=True,
                          text=True, timeout=40).stdout.strip()


def send(path, data=None):
    client = http.client.HTTPConnection("127.0.0.1", port, timeout=3)
    try:
        client.request("GET" if data is None else "POST", path,
                       None if data is None else json.dumps(data).encode(),
                       {"Content-Type": "application/json"})
        response = client.getresponse()
        raw = response.read(1000000)
        try:
            body = json.loads(raw.decode())
        except ValueError:
            body = {"invalid": repr(raw[:100])}
        return [response.status, body]
    except (OSError, http.client.HTTPException) as exc:
        return [0, str(exc)]
    finally:
        client.close()


def start(name, app):
    global port
    docker("create", "--name", name, "--network", name, "--cap-drop=ALL",
           "--security-opt=no-new-privileges", "--pids-limit=80", "--memory=256m",
           "-p", "127.0.0.1::8080", "-v", name + ":/data", "-w", "/srv",
           IMAGE, "python", "app.py")
    docker("cp", str(app), name + ":/srv/app.py")
    docker("start", name)
    port = int(docker("port", name, "8080/tcp").split(":")[-1])
    for _ in range(300):
        if send("/health")[0] == 200:
            return
        time.sleep(.1)
    raise RuntimeError("health check failed: " + str(subprocess.run(["docker", "logs", name], capture_output=True).stderr[-500:]))


def same(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def test(label, *calls):
    observations = []
    for path, payload, expected in calls:
        status, body = send(path, payload)
        ok = status == expected if type(expected) is int else status == 200 and same(body, expected)
        observations.append(dict(path=path, payload=payload, expected=expected,
                                 actual=[status, body], ok=ok))
    record(label, all(o["ok"] for o in observations), observations)


def record(label, ok, evidence):
    product, journey, severity, behavior = label.split(".", 3)
    rows.append(dict(product=product, journey=journey, severity=severity, behavior=behavior,
                     ok=ok, evidence=evidence))


def race(label, path, choices, reader):
    barrier = Barrier(2)

    def compete(choice):
        barrier.wait(timeout=4)
        return send(path, choice[0])

    with ThreadPoolExecutor(2) as pool:
        responses = list(pool.map(compete, choices))
    final = send(reader)
    ok = any(same(responses[i], [200, choices[i][1]]) and responses[1-i][0] == 409
             and same(final, [200, choices[i][2]]) for i in range(2))
    record(label, ok, dict(path=path, choices=choices, actual=responses, reader=reader, final=final))


def cue(key, a, b, lane="de", text="hallo"):
    return dict(id=key, start=a, end=b, lane=lane, text=text)


def edit(base, key, *changes):
    return dict(base=base, request=key, changes=changes)


def snap(n, *items):
    return dict(revision=n, cues=items)


def captions(restarted):
    root = "/tracks/Scene"
    write = root + "/edit"
    a = cue("1", 0, 10)
    b = cue("2", 10, 40)
    c = cue("3", 7, 25, "ar", "  صبح\n🌊 ")
    first = edit(0, "one", b, c, a)
    v1 = snap(1, a, c, b)
    x = cue("1", 20, 40)
    y = cue("2", 0, 20)
    v2 = snap(2, y, c, x)
    v3 = snap(3, y, x)
    clip = root + "/1/clip?start=8&end=10"
    sliced = snap(1, cue("3", 0, 2, "ar", c["text"]), cue("1", 0, 2))
    if restarted:
        test("caption.recovery.C.history", (root + "/1", None, v1), (root, None, v3))
        test("caption.recovery.C.retry", (write, first, v1), (root, None, v3))
        test("caption.recovery.H.player", (clip, None, sliced))
        test("caption.recovery.C.continue", (write, edit(3, "four", c), snap(4, y, c, x)),
             (root + "/3", None, v3))
        return
    test("caption.edit.H.new", (root, None, 404), (write, first, v1))
    test("caption.edit.H.fetch", (root, None, v1))
    test("caption.edit.C.swap", (write, edit(1, "two", x, y), v2), (root, None, v2))
    test("caption.edit.C.stale", (write, edit(1, "stale", x), 409), (root, None, v2))
    remove = dict(id="3", delete=True)
    test("caption.edit.C.overlap", (write, edit(2, "three", remove, cue("1", 19, 40)), 409),
         (root, None, v2))
    test("caption.edit.C.delete", (write, edit(2, "three", remove), v3), (root, None, v3))
    test("caption.history.C.old", (root + "/1", None, v1), (root + "/2", None, v2))
    test("caption.history.H.future", (root + "/4", None, 404))
    test("caption.history.C.replay", (write, dict(reversed(first.items())), v1), (root, None, v3))
    test("caption.history.C.collision", (write, edit(3, "one", c), 409), (root, None, v3))
    test("caption.history.C.scope", ("/tracks/scene/edit", edit(0, "one", c), snap(1, c)),
         (root, None, v3))
    test("caption.player.H.trim-sort", (clip, None, sliced))
    test("caption.player.H.exclude", (root + "/3/clip?start=40&end=50", None, snap(3)))
    test("caption.player.H.offset", (root + "/3/clip?start=15&end=30", None,
                                    snap(3, cue("2", 0, 5), cue("1", 5, 15))))
    test("caption.player.H.invalid", (root + "/1/clip?start=5&end=5", None, 400))
    for key, changes, code in [
        ("duplicate", [x, x], 409), ("absent", [x, remove], 404),
        ("type", [cue("5", True, 8, "fr")], 400),
        ("bound", [cue("5", 80, 86400001)], 400),
        ("duration", [cue("5", 50, 50)], 400)]:
        test("caption.guards.H." + key, (write, edit(3, key, *changes), code), (root, None, v3))
    test("caption.guards.H.limit", ("/tracks/end/edit", edit(0, "ok", cue("z", 20, 86400000)),
                                    snap(1, cue("z", 20, 86400000))))
    race("caption.collaboration.C.simultaneous", "/tracks/race/edit",
         [(edit(0, t["id"], t), snap(1, t), snap(1, t)) for t in [a, c]], "/tracks/race")


def lots(pairs):
    return [dict(lot=k, grams=g) for k, g in pairs]


def run(key, inputs, **outputs):
    return dict(run=key, inputs=lots(inputs), outputs=lots(outputs.items()))


def ticket(key, remaining, **created):
    return dict(run=key, remaining=remaining, created=created)


def report(key, grams, *causes):
    return dict(lot=key, grams=grams, blockedBy=causes)


def stock(**items):
    return dict(stock=lots(items.items()))


def fiber(restarted):
    root = "/mills/N/"
    write, hold, clear, view, get = [root + s for s in ("run", "hold", "release", "stock", "lots/")]
    a, b, x = [{"lot": k} for k in "ABX"]
    split = run("2", [("A", 6), ("A", 4)], X=4, Y=6)
    receipt = ticket("2", {"A": 0}, X=4, Y=6)
    full = stock(B=2, X=1, Z=14)
    if restarted:
        test("fiber.recovery.C.causes", (get+"Z", None, report("Z", 14, "A", "B")),
             (view, None, stock()))
        test("fiber.recovery.C.retry", (write, split, receipt), (get+"X", None, report("X", 1, "A")))
        test("fiber.recovery.C.continue", (clear, a, report("A", 0)), (view, None, stock(X=1)),
             (clear, b, report("B", 2)), (view, None, full))
        test("fiber.recovery.C.reuse", (write, run("last", [], A=2), 409), (get+"A", None, report("A", 0)))
        return
    test("fiber.flow.H.supply", (write, run("1", [], B=7, A=10), ticket("1", {}, B=7, A=10)),
         (view, None, stock(A=10, B=7)))
    test("fiber.flow.C.split", (write, split, receipt), (get+"A", None, report("A", 0)))
    test("fiber.flow.C.merge", (write, run("3", [("Y", 6), ("B", 5), ("X", 3)], Z=14),
                                ticket("3", {"Y": 0, "B": 2, "X": 1}, Z=14)), (view, None, full))
    test("fiber.flow.C.replay", (write, dict(reversed(split.items())), receipt), (view, None, full))
    test("fiber.flow.C.collision", (write, run("2", [], T=2), 409), (view, None, full))
    test("fiber.flow.C.scope", ("/mills/n/run", run("1", [], A=8), ticket("1", {}, A=8)),
         (get+"A", None, report("A", 0)))
    for key, payload, status in [
        ("short", run("4", [("B", 1), ("B", 2)], T=3), 409),
        ("missing", run("4", [("B", 1), ("T", 2)], U=3), 404),
        ("imbalance", run("4", [("X", 1)], T=2), 409),
        ("spent", run("4", [("Z", 2)], T=1, Y=1), 409),
        ("type", run("4", [], T=True), 400),
        ("zero", run("4", [], T=0), 400),
        ("duplicate", dict(run="4", inputs=[], outputs=lots([("T", 1), ("T", 2)])), 409)]:
        test("fiber.guards.C." + key, (write, payload, status), (view, None, full), (get+"T", None, 404))
    test("fiber.recall.C.spent", (hold, a, report("A", 0, "A")),
         (get+"Z", None, report("Z", 14, "A")), (view, None, stock(B=2)))
    test("fiber.recall.C.multiple", (hold, b, report("B", 2, "B")),
         (hold, x, report("X", 1, "A", "X")), (get+"Z", None, report("Z", 14, "A", "B", "X")))
    test("fiber.recall.C.partial", (clear, x, report("X", 1, "A")), (clear, x, report("X", 1, "A")),
         (get+"Z", None, report("Z", 14, "A", "B")), (view, None, stock()))
    test("fiber.recall.C.denied", (write, run("4", [("Z", 1)], T=1), 409),
         (get+"Z", None, report("Z", 14, "A", "B")), (get+"T", None, 404))
    test("fiber.recall.C.scope", ("/mills/n/stock", None, stock(A=8)))
    test("fiber.recall.H.absent", (hold, {"lot":"unknown"}, 404))
    test("fiber.race.H.control", ("/mills/R/run", run("a", [], F=3), ticket("a", {}, F=3)))
    race("fiber.race.C.compete", "/mills/R/run",
         [(run(k, [("F", 2)], **{k:2}), ticket(k, {"F":1}, **{k:2}), stock(F=1, **{k:2}))
          for k in "PQ"], "/mills/R/stock")


def main(candidate, out):
    app = Path(candidate).resolve() / "app.py"
    digest = hashlib.sha256(app.read_bytes()).hexdigest()
    name = "trial-" + uuid.uuid4().hex
    docker("network", "create", name)
    try:
        docker("volume", "create", name)
        for restarted in (False, True):
            start(name, app)
            captions(restarted)
            fiber(restarted)
            docker("rm", "-f", name)
    finally:
        docker("rm", "-f", name, check=False)
        docker("volume", "rm", name, check=False)
        docker("network", "rm", name, check=False)
    assert digest == hashlib.sha256(app.read_bytes()).hexdigest()
    summary = {}
    for product in ("caption", "fiber"):
        group = [r for r in rows if r["product"] == product]
        journeys = {r["journey"] for r in group}
        complete = sorted(journeys - {r["journey"] for r in group if not r["ok"]})
        summary[product] = dict(passed=sum(r["ok"] for r in group), total=len(group),
                                critical_failed=sum(not r["ok"] and r["severity"] == "C" for r in group),
                                journeys=len(journeys), complete=complete)
    Path(out).write_text(json.dumps(dict(app_sha256=digest, image=IMAGE, summary=summary, rows=rows),
                                    indent=2), encoding="utf8")
    print(json.dumps(summary))


if __name__ == "__main__":
    main(*sys.argv[1:])
