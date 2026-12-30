import json
import os
import re
import sqlite3
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PATHS = json.loads(Path(__file__).with_name("openapi.json").read_bytes())["paths"]
ID = re.compile("[a-z][a-z0-9-]{0,31}")


class Conflict(Exception):
    pass


def require(ok, message):
    if not ok:
        raise Conflict(message)


def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError
    return data


def validate(value, schema):
    kind = schema["type"]
    if kind == "integer":
        if type(value) is not int or not schema["minimum"] <= value <= schema["maximum"]:
            raise ValueError
    elif kind == "string":
        if not isinstance(value, str):
            raise ValueError
        if "pattern" in schema:
            if not ID.fullmatch(value):
                raise ValueError
        elif not value.isprintable() or not value.strip() or len(value) > schema["maxLength"]:
            raise ValueError
    elif not isinstance(value, dict):
        raise ValueError
    elif "properties" in schema:
        if set(value) != set(schema["required"]):
            raise ValueError
        for key, item in value.items():
            validate(item, schema["properties"][key])
    else:
        if not schema["minProperties"] <= len(value) <= schema["maxProperties"]:
            raise ValueError
        for key, item in value.items():
            if not ID.fullmatch(key):
                raise ValueError
            validate(item, schema["additionalProperties"])


def balances(state):
    stock = {key: dict(free=b["units"], reserved=0, used=0)
             for key, b in state["bins"].items() if b["status"] == "ready"}
    for panel in state["panels"].values():
        for line in panel["lines"]:
            balance = stock[line["bin"]]
            field = "used" if panel["status"] == "closed" else "reserved"
            qty = line["net"] if field == "used" else line["pick"]
            balance[field] += qty
            balance["free"] -= qty
    return stock


def allocate(state, design):
    stock = balances(state)
    lines = []
    for color, count in sorted(design["pattern"].items()):
        net = count * design["copies"]
        need = net + (net * design["spare_pct"] + 99) // 100
        runs = {}
        for key, balance in stock.items():
            b = state["bins"][key]
            if b["color"] == color and balance["free"]:
                runs.setdefault(b["firing"], []).append((key, balance["free"]))
        for firing, candidates in runs.items():
            if sum(q for _, q in candidates) < need:
                continue
            for key, free in candidates:
                pick = min(free, need)
                lines.append(dict(bin=key, color=color, firing=firing, pick=pick, net=min(net, pick)))
                need -= pick
                net -= min(net, pick)
                if not need:
                    break
            break
        else:
            raise Conflict(f"{color} needs {need} free tiles from one firing")
    return lines


def inventory(state, path, data):
    bins = state["bins"]
    stock = balances(state)

    def available(key):
        require(key in stock and not stock[key]["reserved"] and not stock[key]["used"],
                "Choose a ready bin without reservations or installed tiles")
        return bins[key]

    def create(key, units, source, parents):
        require(key not in bins, "Bin ID already issued")
        bins[key] = dict(units=units, color=source["color"], firing=source["firing"],
                         status="ready", parents=parents, sequence=len(bins) + 1)

    if path == "/receive":
        create(data["bin"], data["units"], data, [])
    elif path == "/merge":
        left, right = data["left"], data["right"]
        a, b = available(left), available(right)
        require(left != right and (a["color"], a["firing"]) == (b["color"], b["firing"]),
                "Choose distinct bins with matching color and firing")
        create(data["output"], a["units"] + b["units"], a, [left, right])
        a["status"] = b["status"] = "retired"
    elif path == "/clear":
        b = bins.get(data["bin"])
        require(b and b["status"] == "held", "Bin is not held")
        b["status"] = "ready"
    else:
        key = data["bin"]
        b = available(key)
        if path == "/hold":
            b["status"] = "held"
        else:
            require(data["units"] < b["units"], "Leave at least one tile in each bin")
            create(data["first"], data["units"], b, [key])
            create(data["second"], b["units"] - data["units"], b, [key])
            b["status"] = "retired"


def studio(state, path, data):
    key = data["panel"]
    panels = state["panels"]
    if path == "/draw":
        require(key not in panels, "Panel already exists")
        panels[key] = dict(status="draft", revisions=[], lines=[])
    panel = panels.get(key)
    required = {"/release": "reserved", "/close": "reserved", "/reopen": "closed"}.get(path, "draft")
    require(panel and panel["status"] == required, f"Choose a {required} panel")
    if path in ("/draw", "/revise"):
        panel["revisions"].append({k: data[k] for k in ("title", "pattern", "spare_pct", "copies")})
    elif path == "/reserve":
        panel["lines"] = allocate(state, panel["revisions"][-1])
        panel["status"] = "reserved"
    elif path == "/close":
        state["slips"].append(dict(panel=key, revision=len(panel["revisions"]),
                                   version=state["version"], lines=panel["lines"]))
        panel["status"] = "closed"
    else:
        panel.update(status="draft", lines=[])


def seed():
    state = dict(version=0, bins={}, panels={}, slips=[], journal=[])
    for key, color, firing, qty in [
        ("a1", "ink", "dawn", 20), ("a2", "ink", "dawn", 40),
        ("a3", "ink", "night", 115), ("b1", "foam", "dawn", 80),
        ("b2", "foam", "dawn", 22), ("c1", "rose", "night", 42)
    ]:
        inventory(state, "/receive", dict(bin=key, color=color, firing=firing, units=qty))
    inventory(state, "/hold", dict(bin="c1"))
    for key, pattern in [("reef", {"foam": 4, "ink": 5}), ("wave", {"ink": 21}), ("bud", {"rose": 6})]:
        studio(state, "/draw", dict(panel=key, title=key.title(), pattern=pattern, copies=2, spare_pct=10))
    studio(state, "/reserve", dict(panel="reef"))
    return state


def transact(path, command=None):
    with closing(sqlite3.connect("studio.db", timeout=1)) as db, db:
        if command is not None:
            db.execute("BEGIN IMMEDIATE")
        state = json.loads(db.execute("SELECT body FROM workspace").fetchone()[0])
        if command is not None:
            require(command["version"] == state["version"], "Read the current version before writing")
            state["version"] += 1
            (studio if "panel" in command else inventory)(state, path, command)
            state["journal"].append(dict(path=path, request=command))
            db.execute("UPDATE workspace SET body=?", (json.dumps(state),))
        state["stock"] = balances(state)
        state["picklist"] = {k: p["lines"] for k, p in state["panels"].items() if p["status"] == "reserved"}
        if command is not None or path == "/state":
            return state
        return {"version": state["version"], path[1:]: state[path[1:]]}


class Handler(BaseHTTPRequestHandler):
    timeout = 5

    def reply(self, code, data):
        raw = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def dispatch(self):
        if self.headers.get("Host") not in (f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"):
            return self.reply(403, {"error": "Use the local endpoint"})
        route = PATHS.get(self.path, {}).get(self.command.lower())
        if not route:
            return self.reply(404, {"error": "Unknown operation"})
        command = None
        if self.command == "POST":
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 65536 or self.headers.get_content_type() != "application/json":
                    raise ValueError
                if "Transfer-Encoding" in self.headers or len(self.headers.get_all("Content-Length")) != 1:
                    raise ValueError
                command = json.loads(self.rfile.read(size).decode(), object_pairs_hook=unique)
                validate(command, route["requestBody"]["content"]["application/json"]["schema"])
            except (ValueError, RecursionError):
                return self.reply(400, {"error": "Expected JSON matching the operation schema"})
        try:
            result = transact(self.path, command)
        except Conflict as exc:
            return self.reply(409, {"error": str(exc)})
        except (sqlite3.Error, ValueError, TypeError, KeyError):
            return self.reply(503, {"error": "Workspace unavailable"})
        self.reply(200, result)

    do_GET = do_POST = dispatch


if __name__ == "__main__":
    with closing(sqlite3.connect("studio.db")) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        if not conn.execute("SELECT 1 FROM sqlite_master WHERE name='workspace'").fetchone():
            conn.execute("CREATE TABLE workspace (body TEXT NOT NULL)")
            conn.execute("INSERT INTO workspace VALUES (?)", (json.dumps(seed()),))
    ThreadingHTTPServer(("127.0.0.1", int(os.environ.get("PORT", "8080"))), Handler).serve_forever()
