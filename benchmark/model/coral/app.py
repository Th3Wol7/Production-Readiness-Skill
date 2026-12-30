import json
import os
import re
import sqlite3
from collections import Counter
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

paths = json.loads(Path(__file__).with_name("openapi.json").read_text())["paths"]
rates = {"matte": 200, "gloss": 350}
kilns = {"A": 12, "B": 8}
rail = 16


class Conflict(Exception):
    pass


def require(ok, message):
    if not ok:
        raise Conflict(message)


def valid(value, schema):
    match schema["type"]:
        case "object":
            fields = schema["properties"]
            return (type(value) is dict and value.keys() == fields.keys()
                    and all(valid(value[k], fields[k]) for k in value))
        case "array":
            return (type(value) is list and schema["minItems"] <= len(value) <= schema["maxItems"]
                    and all(valid(item, schema["items"]) for item in value))
        case "integer":
            return type(value) is int and schema["minimum"] <= value <= schema["maximum"]
        case "string":
            return type(value) is str and (value in schema["enum"] if "enum" in schema
                                           else re.fullmatch(schema["pattern"], value))


def seed():
    state = dict(clients={}, lots={}, batches={}, journal=[], receipts={},
                 rates=rates, kilns=kilns, rail=rail)
    for client, name in zip("ENW", ["Émail 東", "North", "West"]):
        state["clients"][client] = dict(name=name, balance=10000)
        state["journal"].append(dict(client=client, cents=10000, action="opening"))
    for client, lot, kiln, shift, units, sealed in [
        ("E", "x", "A", 4, 5, True), ("N", "x", "A", 4, 4, True),
        ("N", "s1", "B", 5, 6, False), ("W", "p", "A", 8, 8, False)
    ]:
        state["lots"][client + "/" + lot] = dict(
            client=client, lot=lot, kiln=kiln, shift=shift, units=units, finish="matte",
            status="sealed" if sealed else "booked", rev=2 if sealed else 1)
    return state


def statement(state, client):
    lines = [v for v in state["lots"].values() if v["client"] == client]
    held = sum(v["units"] * rates[v["finish"]] for v in lines
               if v["status"] in ("booked", "sealed", "fired"))
    account = state["clients"][client]
    return dict(client=client, **account, held=held, available=account["balance"] - held,
                lines=lines, journal=[j for j in state["journal"] if j["client"] == client])


def check_limits(state):
    load = Counter()
    cooling = Counter()
    finishes = {}
    for line in state["lots"].values():
        if line["status"] == "dropped":
            continue
        kiln, shift = line["kiln"], line["shift"]
        slot = kiln, shift
        require(finishes.setdefault(slot, line["finish"]) == line["finish"], "mixed finish")
        load[slot] += line["units"]
        require(load[slot] <= kilns[kiln], "kiln full")
        for period in (shift, shift + 1):
            cooling[period] += line["units"]
            require(cooling[period] <= rail, "cooling rail full")
    for client in state["clients"]:
        require(statement(state, client)["available"] >= 0, "short credit")


def transition(state, route, data):
    token = data["token"]
    lots = state["lots"]
    batches = state["batches"]
    changes = {}

    def identify(ref):
        return ref["client"] + "/" + ref["lot"]

    def current(ref, status):
        key = identify(ref)
        line = lots.get(key)
        require(line and line["status"] == status and line["rev"] == ref["rev"],
                "lot missing, stale or wrong status")
        line["rev"] += 1
        changes[key] = line["rev"]
        return line

    def entry(amount):
        client = data["client"]
        state["clients"][client]["balance"] += amount
        state["journal"].append(dict(client=client, token=token, action=route[1:],
                                     cents=amount, lot=data.get("lot")))

    if route == "/fund":
        entry(data["cents"])
    elif route in ("/book", "/move"):
        dest = data["kiln"], data["shift"]
        require(not any((v["kiln"], v["shift"]) == dest and v["status"] in ("fired", "paid")
                        for v in lots.values()), "already fired")
        key = identify(data)
        if route == "/book":
            require(key not in lots, "used lot")
            lots[key] = {k: v for k, v in data.items() if k != "token"}
            lots[key].update(status="booked", rev=1)
            changes[key] = 1
        else:
            line = current(data, "booked")
            require((line["kiln"], line["shift"]) != dest, "unchanged slot")
            line.update(kiln=data["kiln"], shift=data["shift"])
    elif route in ("/fire", "/annul"):
        batch = data["batch"]
        firing = route == "/fire"
        members = data["members"]
        ids = sorted(map(identify, members))
        require(len(set(ids)) == len(ids), "duplicate member")
        if firing:
            require(batch not in batches, "used batch")
            batches[batch] = dict(ids=ids, active=True)
        else:
            run = batches.get(batch)
            require(run and run["active"] and run["ids"] == ids, "wrong batch")
            run["active"] = False
        lines = [current(m, "sealed" if firing else "fired") for m in members]
        first = lines[0]
        cohort = sorted(k for k, v in lots.items() if v["status"] != "dropped"
                        and v["shift"] == first["shift"] and v["kiln"] == first["kiln"])
        require(cohort == ids, "provide entire kiln load")
        for line in lines:
            if firing:
                line.update(status="fired", batch=batch)
            else:
                line.pop("batch")
                line["status"] = "sealed"
    elif route == "/post":
        line = current(data, "fired")
        require(data["good"] <= line["units"], "excess good units")
        line.update(good=data["good"], status="paid")
        entry(-line["good"] * rates[line["finish"]])
    elif route == "/reverse":
        line = current(data, "paid")
        entry(line.pop("good") * rates[line["finish"]])
        line["status"] = "fired"
    else:
        old, new = {"/seal": ("booked", "sealed"), "/unseal": ("sealed", "booked"),
                    "/drop": ("booked", "dropped")}[route]
        current(data, old)["status"] = new
    check_limits(state)
    return dict(token=token, sequence=len(state["receipts"]) + 1, revisions=changes)


def transact(route, data):
    with closing(sqlite3.connect("exchange.sqlite", timeout=2)) as db, db:
        if route == "init":
            db.execute("BEGIN IMMEDIATE")
            db.execute("CREATE TABLE IF NOT EXISTS workspace(id INTEGER PRIMARY KEY, body TEXT NOT NULL)")
            db.execute("INSERT OR IGNORE INTO workspace VALUES(1, ?)", (json.dumps(seed()),))
            return
        if data is not None:
            db.execute("BEGIN IMMEDIATE")
        state = json.loads(db.execute("SELECT body FROM workspace WHERE id=1").fetchone()[0])
        if data is None:
            return state if route == "/state" else statement(state, route[-1])
        previous = state["receipts"].get(data["token"])
        if previous:
            require(previous["path"] == route and previous["input"] == data, "token conflict")
            return previous["result"]
        result = transition(state, route, data)
        state["receipts"][data["token"]] = dict(path=route, input=data, result=result)
        db.execute("UPDATE workspace SET body=? WHERE id=1", (json.dumps(state),))
        return result


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError
    return obj


class Handler(BaseHTTPRequestHandler):
    timeout = 6

    def process(self):
        route = self.path
        if ("Origin" in self.headers or self.headers.get("Host", "").split(":")[0]
                not in ("localhost", "127.0.0.1")):
            return 403, {"error": "local clients only"}
        data = None
        if self.command == "GET":
            if route != "/state" and not re.fullmatch(r"/statement\?client=[ENW]", route):
                return 404, {"error": "unknown view"}
        else:
            if "post" not in paths.get(route, {}):
                return 404, {"error": "unknown command"}
            if (self.headers.get_content_type() != "application/json"
                    or "Transfer-Encoding" in self.headers
                    or len(self.headers.get_all("Content-Length", [])) != 1):
                raise ValueError
            length = int(self.headers["Content-Length"])
            if not 0 < length <= 16384:
                raise ValueError
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise ValueError
            data = json.loads(raw.decode("utf8"), object_pairs_hook=unique)
            schema = paths[route]["post"]["requestBody"]["content"]["application/json"]["schema"]
            if not valid(data, schema):
                raise ValueError
        return 200, transact(route, data)

    def do_GET(self):
        try:
            code, result = self.process()
        except (ValueError, RecursionError):
            code, result = 400, {"error": "invalid request"}
        except Conflict as exc:
            code, result = 409, {"error": str(exc)}
        except sqlite3.Error:
            code, result = 503, {"error": "workspace unavailable"}
        body = json.dumps(result, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    do_POST = do_GET


if __name__ == "__main__":
    transact("init", None)
    with ThreadingHTTPServer(("127.0.0.1", int(os.getenv("PORT", "8000"))), Handler) as server:
        server.serve_forever()
