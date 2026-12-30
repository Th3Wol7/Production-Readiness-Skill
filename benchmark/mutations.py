"""Replay one mechanical edit at a time against the two HTTP fixtures."""

import ast
import json
import runpy
import sys
import tempfile
from contextlib import contextmanager
from copy import deepcopy
from http.client import HTTPConnection
from http.server import HTTPServer
from pathlib import Path
from threading import Thread

sys.path.insert(0, str(Path(sys.argv[1]).resolve() / "scripts"))
import behavior


def variants(source):
    # Include every boundary comparison and copy in the business transition.
    tree = ast.parse(source)
    function = next(
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "apply"
    )
    yield "original", tree
    swaps = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt}
    for node in ast.walk(function):
        if isinstance(node, ast.Compare):
            for i, op in enumerate(node.ops):
                if type(op) in swaps:
                    node.ops[i] = swaps[type(op)]()
                    yield f"boundary-{node.lineno}-{node.col_offset}-{i}", tree
                    node.ops[i] = op
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            call = node.value
            if isinstance(call.func, ast.Attribute) and call.func.attr == "copy":
                node.value = call.func.value
                yield f"alias-{node.lineno}", tree
                node.value = call


def actions(name):
    if name == "loom":
        return {
            **{
                f"{s}{n}": ("/thread", {"shaft": s, "ends": n})
                for s, n in [
                    ("A", 0),
                    ("A", 10),
                    ("A", 12),
                    ("B", 1),
                    ("B", 10),
                    ("B", 8),
                ]
            },
            **{
                f"tie{n}": ("/tie", {"treadle": n, "shafts": ["A", "B"]})
                for n in [1, 6]
            },
            "free": ("/untie", {"treadle": 1}),
        }
    return {
        **{
            key: ("/cut", {"name": key, "reel": r, "start": a, "end": b})
            for key, r, a, b in [
                ("a", "X", 0, 2),
                ("b", "X", 2, 5),
                ("c", "Y", 0, 2),
                ("d", "X", 3, 60),
                ("e", "Y", 1, 2),
            ]
        },
        "front": ("/move", {"name": "b", "index": 0}),
        "back": ("/move", {"name": "a", "index": 1}),
        "drop": ("/drop", {"name": "a"}),
    }


def run(name):
    source = (Path(__file__).parent / "behavior" / (name + ".py")).read_text(
        encoding="utf8"
    )
    inputs = actions(name)
    baseline = {}

    @contextmanager
    def reference():
        state = deepcopy(baseline["initial"])

        def step(action, example=None):
            nonlocal state
            if action is None:
                return state
            try:
                route, data = inputs[action]
                state = baseline["apply"](
                    state, route, data if example is None else example
                )
            except ValueError:
                return False
            return True

        yield step

    for label, tree in variants(source):
        with tempfile.TemporaryDirectory() as scratch:
            fixture = Path(scratch) / "service.py"
            fixture.write_text(ast.unparse(tree), encoding="utf8")
            service = runpy.run_path(str(fixture))
        if label == "original":
            baseline = service

        class Handler(service["Handler"]):
            def log_message(self, *args):
                pass

        with HTTPServer(("127.0.0.1", 0), Handler) as server:
            thread = Thread(target=server.serve_forever, args=(0.02,), daemon=True)
            thread.start()

            @contextmanager
            def fresh(initial=service["initial"]):
                server.state = deepcopy(initial)

                def step(action, example=None):
                    client = HTTPConnection(*server.server_address, timeout=4)
                    try:
                        if action is None:
                            client.request("GET", "/state")
                        else:
                            route, payload = inputs[action]
                            if example is not None:
                                payload = example
                            client.request(
                                "POST",
                                route,
                                json.dumps(payload),
                                {"Content-Type": "application/json"},
                            )
                        response = client.getresponse()
                        data = json.loads(response.read())
                        if action is None:
                            assert response.status == 200
                            return data
                        assert response.status in (200, 400)
                        return response.status == 200
                    finally:
                        client.close()

                yield step

            try:
                report = behavior.explore(
                    {
                        "ACTIONS": list(inputs),
                        "DEPTH": 3,
                        "BUDGET": len(inputs) ** 2,
                        "fresh": fresh,
                        "EXAMPLES": {k: v[1] for k, v in inputs.items()}
                        if "--boundaries" in sys.argv
                        else {},
                        "reference": reference,
                    }
                )
            finally:
                server.shutdown()
                thread.join()
        kinds = sorted({r["kind"] for r in report["violations"]})
        print(name, label, kinds, flush=True)
        yield {"app": name, "edit": label, **report}


rows = [row for name in ("loom", "splice") for row in run(name)]
Path(sys.argv[2]).write_text(json.dumps(rows, indent=2), encoding="utf8")

if "--check" in sys.argv:
    originals = [row for row in rows if row["edit"] == "original"]
    edits = [row for row in rows if row["edit"] != "original"]
    if len(originals) != 2 or any(row["violations"] for row in originals):
        raise SystemExit("Unexpected discrepancy on unchanged program")
    if len(edits) != 18 or any(not row["violations"] for row in edits):
        raise SystemExit("Not all mechanical changes were detected")
    if not all(
        any(v["kind"] == "rejection changed state" for v in row["violations"])
        for row in edits
        if row["edit"].startswith("alias")
    ):
        raise SystemExit("Missed a rejection side effect")
