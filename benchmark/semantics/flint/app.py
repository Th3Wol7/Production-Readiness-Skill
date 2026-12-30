"""Local allocation desk. One transaction covers the register and all promotions."""
import json
import os
import re
import sqlite3
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = {"fen": 36, "reef": 30, "vale": 24}
RATE = {"arc": 3, "echo": 2, "drift": 1}
LINES = {"arc": 2, "echo": 1, "drift": 1}
PATHS = json.loads(Path(__file__).with_name("openapi.json").read_bytes())["paths"]
DB = "flint.db"


class Conflict(Exception):
    pass


def require(ok, message):
    if not ok:
        raise Conflict(message)


def seed():
    state = dict(cycle=1, slot=2, base=BASE, rates=RATE, lines=LINES,
                 carry=dict.fromkeys(BASE, 0), paused=[], runs={}, tickets={},
                 grants={}, history={})
    for name, lab in [("C0", "reef"), ("A1", "fen"), ("B2", "vale"), ("W3", "reef")]:
        first = name == "C0"
        state["runs"][name] = dict(cycle=1, weights={lab: 1}, station="echo" if first else "arc",
                                   start=0 if first else 4, length=2 if first else 4,
                                   status="reserved" if first or name == "A1" else "waiting")
    state["tickets"]["M1"] = dict(cycle=1, station="drift", start=26, end=30, open=True)
    return state


def split(run, length, caps=None):
    weights = run["weights"]
    total = sum(weights.values())
    start = run["start"]
    peak = max(0, min(start + length, 32) - max(start, 16))
    units = RATE[run["station"]] * length + peak
    order = sorted(weights, key=lambda lab: (-(units * weights[lab] % total), lab))
    amounts = {lab: units * w // total for lab, w in weights.items()}
    for lab in order[:units - sum(amounts.values())]:
        amounts[lab] += 1
    if caps:
        amounts = {lab: min(n, caps[lab]) for lab, n in amounts.items()}
        remaining = units - sum(amounts.values())
        while remaining:
            for lab in order:
                if remaining and amounts[lab] < caps[lab]:
                    amounts[lab] += 1
                    remaining -= 1
    return amounts


def publications(s):
    return {key: dict(cycle=r["cycle"], labs=sorted(r["weights"]), overdue=r["cycle"] < s["cycle"])
            for key, r in s["runs"].items() if r.get("used") and "accession" not in r}


def balances(s):
    blocked = set(s["paused"])
    for item in publications(s).values():
        if item["overdue"]:
            blocked.update(item["labs"])
    rows = {lab: dict(base=n, carry=s["carry"][lab], net=0, held=0, charged=0,
                      eligible=lab not in blocked) for lab, n in BASE.items()}
    for g in s["grants"].values():
        if g["cycle"] == s["cycle"]:
            rows[g["donor"]]["net"] -= g["units"]
            rows[g["recipient"]]["net"] += g["units"]
    for r in s["runs"].values():
        if r["cycle"] != s["cycle"]:
            continue
        held = r["status"] == "reserved"
        shares = split(r, r["length"]) if held else r.get("charges", {})
        for lab, n in shares.items():
            rows[lab]["held" if held else "charged"] += n
    for row in rows.values():
        row["free"] = row["base"] + row["carry"] + row["net"] - row["held"] - row["charged"]
    return rows


def end(r):
    return r["start"] + r["length"]


def schedule(s):
    stations = {k: [] for k in RATE}
    for key, r in s["runs"].items():
        if r["status"] in ("waiting", "displaced", "reserved"):
            stations[r["station"]].append(dict(run=key, start=r["start"], end=end(r), status=r["status"]))
    for key, t in s["tickets"].items():
        if t["open"]:
            stations[t["station"]].append(dict(ticket=key, start=t["start"], end=t["end"]))
    for events in stations.values():
        events.sort(key=lambda event: event["start"])
    return stations


def promote(s, priority=None):
    rows = balances(s)
    busy = {k: set() for k in RATE}
    load = [0] * 48
    for t in s["tickets"].values():
        if t["open"]:
            busy[t["station"]].update(range(t["start"], t["end"]))

    def occupy(r):
        station = r["station"]
        for slot in range(r["start"], end(r)):
            busy[station].add(slot)
            load[slot] += LINES[station]

    queue = []
    for run in s["runs"].values():
        if run["status"] == "reserved":
            occupy(run)
        elif run["status"] in ("displaced", "waiting"):
            if run["start"] <= s["slot"]:
                run["status"] = "expired"
            else:
                queue.append(run)
    # Stable sort preserves submission order inside each tier.
    queue.sort(key=lambda r: (r is not priority, r["status"] == "waiting"))
    for r in queue:
        cost = split(r, r["length"])
        station = r["station"]
        if any(not rows[k]["eligible"] or n > rows[k]["free"] for k, n in cost.items()):
            continue
        if any(i in busy[station] or load[i] + LINES[station] > 3
               for i in range(r["start"], end(r))):
            continue
        occupy(r)
        r["status"] = "reserved"
        for lab, n in cost.items():
            rows[lab]["free"] -= n
    require(priority is None or priority["status"] == "reserved", "Replacement cannot fit")


def operate(s, op, data):
    now, cycle = s["slot"], s["cycle"]
    runs = s["runs"]
    key = data.pop("run", None)
    r = runs.get(key)
    priority = None
    if op == "/request":
        require(not r, "Run already exists")
        runs[key] = r = dict(data, cycle=cycle, status="waiting")
    elif key:
        require(r, "Unknown run")
        future = r["start"] > now
        reserved = r["status"] == "reserved"
        queued = r["status"] in ("waiting", "displaced")
        if op in ("/move", "/share", "/extend"):
            require(queued or (reserved and r["start"] > now + 2), "Run locked")
            if op == "/extend":
                require(data["length"] > r["length"], "Increase length")
            if reserved:
                priority = r
                r["status"] = "waiting"
            r.update(data)
        elif op == "/withdraw":
            require(queued, "Run is not waiting")
            r["status"] = "withdrawn"
        elif op in ("/cancel", "/record"):
            require(reserved, "Reservation required")
            if op == "/cancel":
                require(future, "Already started")
                length = int(r["start"] <= now + 2)
                r["status"] = "cancelled"
            else:
                require(end(r) <= now and data["used"] <= r["length"], "Check end and usage")
                r["used"] = data["used"]
                length = max(1, r["used"])
                r["status"] = "recorded"
            r["charges"] = split(r, length, split(r, r["length"]))
        elif op == "/publish":
            require(key in publications(s), "No deposit due")
            require(all(x.get("accession") != data["accession"] for x in runs.values()), "Duplicate accession")
            r.update(data)
    elif op == "/advance":
        require(data["slot"] > now, "Clock must advance")
        s.update(data)
    elif op == "/transfer":
        grant = data.pop("grant")
        a, b = data["donor"], data["recipient"]
        rows = balances(s)
        require(grant not in s["grants"] and a != b, "Check grant and labs")
        require(rows[a]["eligible"] and rows[b]["eligible"], "Lab ineligible")
        require(rows[a]["free"] >= data["units"], "Quota too low")
        s["grants"][grant] = dict(data, cycle=cycle)
    elif op in ("/pause", "/resume"):
        lab = data["lab"]
        paused = s["paused"]
        require((lab in paused) == (op == "/resume"), "No change")
        if op == "/pause":
            paused.append(lab)
        else:
            paused.remove(lab)
    elif op == "/outage":
        ticket = data.pop("ticket")
        station, a, b = data["station"], data["start"], data["end"]
        require(ticket not in s["tickets"] and now <= a < b, "Check ticket and interval")
        for event in schedule(s)[station]:
            if event["start"] >= b or event["end"] <= a:
                continue
            require("ticket" not in event, "Outage overlap")
            if event["status"] == "reserved":
                require(event["start"] > now, "Run underway")
                runs[event["run"]]["status"] = "displaced"
        s["tickets"][ticket] = dict(data, cycle=cycle, open=True)
    elif op == "/restore":
        ticket = s["tickets"].get(data["ticket"])
        require(ticket and ticket["open"], "Open ticket required")
        ticket["open"] = False
    elif op == "/close":
        require(cycle == data["cycle"] < 999999 and now == 48, "Check cycle and clock")
        require(all(x["status"] != "reserved" for x in runs.values()), "Record all runs")
        ledger = balances(s)
        s["history"][str(cycle)] = ledger
        for t in s["tickets"].values():
            t["open"] = False
        s.update(cycle=cycle + 1, slot=0,
                 carry={k: min(8, max(0, v["free"] - v["carry"])) for k, v in ledger.items()})
    if op in ("/request", "/move", "/extend"):
        require(now < r["start"] and end(r) <= 48, "Check future interval")
    promote(s, priority)


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError
    return obj


def validate(path, raw):
    data = json.loads(raw.decode(), object_pairs_hook=unique)
    fields = PATHS[path]["post"]["requestBody"]["content"]["application/json"]["schema"]["properties"]
    if not isinstance(data, dict) or data.keys() != fields.keys():
        raise ValueError
    for key, spec in fields.items():
        value = data[key]
        if key == "weights":
            ok = isinstance(value, dict) and value and all(
                lab in BASE and type(n) is int and 1 <= n <= 9 for lab, n in value.items())
        elif spec["type"] == "integer":
            ok = type(value) is int and spec["minimum"] <= value <= spec["maximum"]
        elif "enum" in spec:
            ok = value in spec["enum"]
        else:
            ok = isinstance(value, str) and re.fullmatch(spec["pattern"], value)
        if not ok:
            raise ValueError
    return data


class Desk(BaseHTTPRequestHandler):
    timeout = 8

    def reply(self, code, value):
        body = json.dumps(value, separators=(",", ":")).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def handle_request(self):
        post = self.command == "POST"
        if self.command.lower() not in PATHS.get(self.path, {}):
            return self.reply(404, {"error": "Unknown route"})
        try:
            if post:
                size = int(self.headers.get("Content-Length", "0"))
                if (self.headers.get_content_type() != "application/json" or
                        len(self.headers.get_all("Content-Length", [])) != 1 or
                        "Transfer-Encoding" in self.headers or not 0 < size <= 8192):
                    raise ValueError
                raw = self.rfile.read(size)
                if len(raw) != size:
                    raise ValueError
                data = validate(self.path, raw)
        except (ValueError, RecursionError):
            return self.reply(400, {"error": "Check JSON fields and limits"})
        try:
            with closing(sqlite3.connect(DB)) as db, db:
                if post:
                    db.execute("BEGIN IMMEDIATE")
                state = json.loads(db.execute("SELECT body FROM desk WHERE id=1").fetchone()[0])
                if post:
                    operate(state, self.path, data)
                    db.execute("UPDATE desk SET body=? WHERE id=1", (json.dumps(state),))
        except Conflict as exc:
            return self.reply(409, {"error": str(exc)})
        except (sqlite3.Error, ValueError, TypeError):
            return self.reply(503, {"error": "Register unavailable"})
        reader = {"/balances": balances, "/publications": publications, "/schedule": schedule}
        self.reply(200, reader[self.path](state) if self.path in reader else state)

    do_GET = do_POST = handle_request


if __name__ == "__main__":
    with closing(sqlite3.connect(DB)) as connection, connection:
        connection.execute("CREATE TABLE IF NOT EXISTS desk(id INTEGER PRIMARY KEY, body TEXT NOT NULL)")
        connection.execute("INSERT OR IGNORE INTO desk VALUES(1,?)", (json.dumps(seed()),))
    with ThreadingHTTPServer(("127.0.0.1", int(os.getenv("PORT", "8080"))), Desk) as server:
        server.serve_forever()
