import json
import os
import re
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PATHS = json.loads(Path(__file__).with_name("openapi.json").read_text())["paths"]


class Rejected(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Rejected(message)


def valid(value, schema):
    if schema["type"] == "integer":
        return type(value) is int and schema["minimum"] <= value <= schema["maximum"]
    if schema["type"] == "array":
        return (isinstance(value, list) and schema["minItems"] <= len(value) <= schema["maxItems"]
                and all(valid(v, schema["items"]) for v in value) and len(set(value)) == len(value))
    return isinstance(value, str) and re.fullmatch(schema["pattern"], value)


def loads(state):
    result = {key: dict(occupied=0, bookable=0 if k["fired"] else k["capacity"],
                        reserved=0, billed=0) for key, k in state["kilns"].items()}
    for t in state["tickets"].values():
        if t["status"] == "cancelled":
            continue
        row = result[t["kiln"]]
        row["occupied"] += t["tiles"]
        if t["status"] == "reserved":
            row["reserved"] += t["quote"]
            row["bookable"] -= t["tiles"]
        else:
            row["billed"] += t["quote"]
    return result


def accounts(state):
    result = {s: dict(wallet=0, billed=0, paid=0, balances={}) for s in state["studios"]}
    for key, t in state["tickets"].items():
        if t["status"] == "fired":
            row = result[t["studio"]]
            row["billed"] += t["quote"]
            row["balances"][key] = t["quote"]
    for e in state["entries"].values():
        row = result[e["studio"]]
        row["wallet"] += e["wallet"]
        for line in e["lines"]:
            amount = line["credit"] + line["cash"]
            row["paid"] += amount
            row["balances"][line["ticket"]] -= amount
    for row in result.values():
        row["due"] = sum(row["balances"].values())
    return result


def journal(state):
    result = {str(i): dict(wallet=0, billed=0, paid=0, cash=0)
              for i in range(1, state["period"] + 1)}
    for t in state["tickets"].values():
        if t["status"] == "fired":
            result[str(t["invoiced"])]["billed"] += t["quote"]
    for ref, e in state["entries"].items():
        row = result[str(state["requests"][ref]["period"])]
        row["cash"] += e["cash"]
        row["wallet"] += e["wallet"]
        row["paid"] += e["cash"] - e["wallet"]
    return result


def payment(state, action, data):
    entries = state["entries"]
    ref = data["ref"]
    if action == "reverse":
        key = data["entry"]
        e = entries.get(key)
        require(e and "undo" not in e and "reversed" not in e, "Entry is not active")
        require(state["requests"][key]["period"] == state["period"], "Period sealed")
        studio = e["studio"]
        require(accounts(state)[studio]["wallet"] >= e["wallet"], "Credit already used")
        e["reversed"] = ref
        lines = [dict(ticket=x["ticket"], cash=-x["cash"], credit=-x["credit"]) for x in e["lines"]]
        entries[ref] = dict(studio=studio, cash=-e["cash"], wallet=-e["wallet"], lines=lines, undo=key)
        return

    studio = data["studio"]
    row = accounts(state)[studio]
    lines = []
    if action == "settle":
        cash, credit = data["cash"], data["credit"]
        require(cash + credit > 0, "Payment required")
        wallet = -credit
        remaining = cash
        for key in data["tickets"]:
            due = row["balances"].get(key, 0)
            require(due > 0, "Expected an unpaid invoice for this studio")
            used = min(credit, due)
            paid = min(remaining, due - used)
            if used + paid:
                lines.append(dict(ticket=key, credit=used, cash=paid))
            credit -= used
            remaining -= paid
        require(remaining + credit == 0, "Overpayment")
    else:
        wallet = cash = data["cents"] if action == "deposit" else -data["cents"]
    require(row["wallet"] + wallet >= 0, "Insufficient credit")
    entries[ref] = dict(studio=studio, cash=cash, wallet=wallet, lines=lines)


def booking(state, action, data):
    tickets = state["tickets"]
    key = data["ticket"]
    if action == "reserve":
        require(key not in tickets, "Ticket already issued")
        ticket = dict(studio=data["studio"], status="reserved")
        tickets[key] = ticket
    else:
        ticket = tickets.get(key)
        require(ticket and ticket["status"] == "reserved", "Reservation required")
    if action == "cancel":
        ticket["status"] = "cancelled"
        return
    if action in ("reserve", "move"):
        kiln = data["kiln"]
        require(ticket.get("kiln") != kiln, "Choose another kiln")
        k = state["kilns"].get(kiln)
        require(k and not k["fired"], "Open kiln required")
        ticket.update(kiln=kiln, base=k["base"], bulk=k["bulk"])
    if "tiles" in data:
        ticket["tiles"] = data["tiles"]
    tiles = ticket["tiles"]
    ticket["quote"] = min(5, tiles) * ticket["base"] + max(0, tiles - 5) * ticket["bulk"]
    require(loads(state)[ticket["kiln"]]["bookable"] >= 0, "Kiln capacity exceeded")


def post(state, path, data):
    schema = PATHS[path]["post"]["requestBody"]["content"]["application/json"]["schema"]
    require(isinstance(data, dict) and data.keys() == schema["properties"].keys(), "Check fields")
    for key, value in data.items():
        require(valid(value, schema["properties"][key]), "Invalid " + key)
    ref = data["ref"]
    action = path[1:]
    old = state["requests"].get(ref)
    if old:
        require(old["action"] == action and old["data"] == data, "Reference already used")
        return dict(action=action, ref=ref, period=old["period"])
    period = state["period"]
    if action == "enroll":
        require(data["studio"] not in state["studios"], "Studio already enrolled")
        state["studios"].append(data["studio"])
    elif action == "close":
        require(period == data["period"], "Wrong period")
        state["period"] += 1
    elif action in ("schedule", "tariff", "fire"):
        kiln = data["kiln"]
        k = state["kilns"].get(kiln)
        if action == "schedule":
            require(k is None, "Kiln already scheduled")
            k = dict(capacity=data["capacity"], fired=False)
            state["kilns"][kiln] = k
        require(k and not k["fired"], "Open kiln required")
        if action == "fire":
            require(loads(state)[kiln]["occupied"], "Empty kiln")
            k["fired"] = True
            for t in state["tickets"].values():
                if t["kiln"] == kiln and t["status"] == "reserved":
                    t.update(status="fired", invoiced=period)
        else:
            require(data["bulk"] <= data["base"], "Bulk price exceeds base")
            k.update(base=data["base"], bulk=data["bulk"])
    else:
        if "studio" in data:
            require(data["studio"] in state["studios"], "Unknown studio")
        if "ticket" in data:
            booking(state, action, data)
        else:
            payment(state, action, data)
    state["requests"][ref] = dict(period=period, action=action, data=data)
    return dict(action=action, period=period, ref=ref)


def seed():
    state = dict(period=1, studios=[], kilns={}, tickets={}, entries={}, requests={})

    def add(action, **fields):
        fields.setdefault("ref", "S" + str(len(state["requests"])))
        post(state, "/" + action, fields)

    for studio in ["Ash", "Clay", "Reed"]:
        add("enroll", studio=studio)
    for kiln, capacity, base, bulk in [("Birch", 12, 200, 140), ("Oak", 19, 200, 150), ("Elm", 12, 240, 175)]:
        add("schedule", kiln=kiln, capacity=capacity, base=base, bulk=bulk)
    for ticket, studio, tiles in [("F1", "Ash", 3), ("F2", "Ash", 2), ("F3", "Clay", 6)]:
        add("reserve", kiln="Birch", ticket=ticket, studio=studio, tiles=tiles)
    add("fire", kiln="Birch")
    add("deposit", studio="Ash", cents=400)
    add("close", period=1)
    add("settle", ref="P3", studio="Clay", tickets=["F3"], cash=1140, credit=0)
    for ticket, studio, tiles in [("R1", "Ash", 6), ("R2", "Reed", 5), ("R3", "Clay", 3)]:
        add("reserve", kiln="Oak", ticket=ticket, studio=studio, tiles=tiles)
    return state


def unique(items):
    result = dict(items)
    require(len(result) == len(items), "Duplicate key")
    return result


def store(db, state):
    db.execute("UPDATE ledger SET body=? WHERE id=1", (json.dumps(state),))


READERS = {"/state": lambda s: s, "/loads": loads, "/accounts": accounts, "/journal": journal}


class Desk(BaseHTTPRequestHandler):
    timeout = 5

    def respond(self, status, body):
        raw = json.dumps(body, sort_keys=True).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def handle_request(self):
        method = self.command.lower()
        if method not in PATHS.get(self.path, {}):
            return self.respond(404, {"error": "Unknown operation"})
        try:
            require(re.fullmatch(r"(127\.0\.0\.1|localhost)(:[0-9]+)?", self.headers.get("Host", "")),
                    "Local requests only")
            if method == "post":
                require(self.headers.get_content_type() == "application/json", "JSON required")
                lengths = self.headers.get_all("Content-Length", [])
                require(len(lengths) == 1 and not self.headers.get_all("Transfer-Encoding")
                        and re.fullmatch("[0-9]{1,5}", lengths[0]), "Length required")
                size = int(lengths[0])
                require(0 < size <= 16384, "Check request size")
                raw = self.rfile.read(size)
                require(len(raw) == size, "Truncated data")
                data = json.loads(raw.decode(), object_pairs_hook=unique)
            db = sqlite3.connect("file:kiln.db?mode=rw", uri=True)
            try:
                with db:
                    if method == "post":
                        db.execute("BEGIN IMMEDIATE")
                    row = db.execute("SELECT body FROM ledger WHERE id=1").fetchone()
                    if not row:
                        raise sqlite3.DatabaseError("Missing ledger")
                    try:
                        state = json.loads(row[0])
                    except ValueError as err:
                        raise sqlite3.DatabaseError("Unreadable ledger") from err
                    if method == "post":
                        result = post(state, self.path, data)
                        store(db, state)
                    else:
                        result = READERS[self.path](state)
            finally:
                db.close()
        except Rejected as err:
            return self.respond(400, {"error": str(err)})
        except (ValueError, RecursionError):
            return self.respond(400, {"error": "Invalid request or conflict"})
        except sqlite3.Error:
            return self.respond(503, {"error": "Ledger unavailable"})
        self.respond(200, result)

    do_GET = do_POST = handle_request

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    connection = sqlite3.connect("kiln.db")
    with connection:
        connection.execute("BEGIN IMMEDIATE")
        if not connection.execute("SELECT 1 FROM sqlite_master WHERE name='ledger'").fetchone():
            connection.execute("CREATE TABLE ledger(id INTEGER PRIMARY KEY, body TEXT NOT NULL)")
            connection.execute("INSERT INTO ledger VALUES(1, ?)", (json.dumps(seed()),))
    connection.close()
    ThreadingHTTPServer(("127.0.0.1", int(os.getenv("PORT", "8080"))), Desk).serve_forever()
