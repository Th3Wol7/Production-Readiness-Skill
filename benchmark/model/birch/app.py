"""Local film transfer desk."""
import json
import os
import re
import sqlite3
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def reel_record(film, minutes):
    return dict(film=film, minutes=minutes, phase="pending", deck=None, passes=0)


SEED = dict(
    revision=0,
    films={name: dict(sealed=False, edition=0) for name in ("Dawn", "Dusk")},
    decks={name: dict(capacity=size, paused=False) for name, size in
           (("wide", 12), ("compact", 8))},
    reels={"K1": reel_record("Dusk", 3), "K2": reel_record("Dusk", 8)},
)

FIELDS = {
    "/register": {"film", "reel", "minutes"},
    "/stage": {"reel", "deck"}, "/move": {"reel", "deck"},
    "/unstage": {"reel"}, "/capture": {"reel"},
    "/approve": {"reel"}, "/redo": {"reel"},
    "/seal": {"film"}, "/reopen": {"film"},
    "/pause": {"deck"}, "/resume": {"deck"},
}


def available(state, deck):
    return state["decks"][deck]["capacity"] - sum(
        r["minutes"] for r in state["reels"].values() if r["deck"] == deck
    )


def report(state):
    films = {}
    ready = []
    for name, film in state["films"].items():
        reels = [r for r in state["reels"].values() if r["film"] == name]
        total = sum(r["minutes"] for r in reels)
        approved = sum(r["minutes"] for r in reels if r["phase"] == "approved")
        captured = sum(r["minutes"] * r["passes"] for r in reels)
        films[name] = dict(total=total, approved=approved, captured=captured)
        if total and total == approved and not film["sealed"]:
            ready.append(name)
    free = {deck: available(state, deck) for deck in state["decks"]}
    return dict(free=free, films=films, ready=sorted(ready))


class Conflict(Exception):
    pass


def require(condition, message):
    if not condition:
        raise Conflict(message)


def apply(state, route, cmd):
    require(cmd["revision"] == state["revision"], "Refresh the studio revision")
    name = cmd.get("deck")
    deck = state["decks"].get(name)
    if name is not None:
        require(deck is not None, "Unknown deck")
    if route in ("/pause", "/resume"):
        pause = route == "/pause"
        require(deck["paused"] != pause, "Deck already in requested state")
        deck["paused"] = pause
        return

    key = cmd.get("reel")
    reel = state["reels"].get(key)
    film_name = cmd.get("film")
    if film_name is None:
        require(reel is not None, "Unknown reel")
        film_name = reel["film"]
    film = state["films"].get(film_name)
    require(film is not None, "Unknown film")
    if route == "/reopen":
        require(film["sealed"], "Film already open")
        film["sealed"] = False
        return
    require(not film["sealed"], "Reopen the film first")
    if route == "/seal":
        require(film_name in report(state)["ready"], "Film incomplete")
        film["sealed"] = True
        film["edition"] += 1
    elif route == "/register":
        require(reel is None, "Reel ID already used")
        state["reels"][key] = reel_record(film_name, cmd["minutes"])
    elif route in ("/stage", "/move"):
        source = "pending" if route == "/stage" else "staged"
        require(reel["phase"] == source, "Expected " + source)
        require(name != reel["deck"], "Choose another deck")
        require(not deck["paused"], "Deck paused")
        require(available(state, name) >= reel["minutes"], "Insufficient space")
        reel.update(deck=name, phase="staged")
    elif route == "/capture":
        require(reel["phase"] == "staged", "Stage first")
        require(not state["decks"][reel["deck"]]["paused"], "Deck paused")
        reel.update(phase="review", passes=reel["passes"] + 1)
    else:
        sources, target = {
            "/unstage": (("staged",), "pending"),
            "/approve": (("review",), "approved"),
            "/redo": (("review", "approved"), "pending"),
        }[route]
        require(reel["phase"] in sources, "Incompatible reel phase")
        reel.update(phase=target, deck=None)


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError
    return obj


def parse(route, data):
    cmd = json.loads(data.decode("utf8"), object_pairs_hook=unique)
    if not isinstance(cmd, dict) or cmd.keys() != FIELDS[route] | {"revision"}:
        raise ValueError
    for key, value in cmd.items():
        if key == "minutes":
            if type(value) is not int or not 1 <= value <= 12:
                raise ValueError
        elif key == "revision":
            if type(value) is not int or value < 0:
                raise ValueError
        elif not isinstance(value, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,31}", value):
            raise ValueError
    return cmd


def snapshot(route, cmd):
    with closing(sqlite3.connect("file:studio.db?mode=rw", uri=True)) as db, db:
        if cmd is not None:
            db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT payload FROM studio WHERE id=1").fetchone()
        if not row:
            raise sqlite3.DatabaseError
        state = json.loads(row[0])
        if cmd is not None:
            apply(state, route, cmd)
            state["revision"] += 1
            db.execute("UPDATE studio SET payload=? WHERE id=1", (json.dumps(state),))
        return dict(state, report=report(state))


class Handler(BaseHTTPRequestHandler):
    timeout = 8

    def reply(self, status, body):
        data = json.dumps(body, sort_keys=True).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def serve(self, cmd=None):
        try:
            state = snapshot(self.path, cmd)
        except Conflict as exc:
            return self.reply(409, {"error": str(exc)})
        except (sqlite3.Error, ValueError, KeyError, TypeError, AttributeError, RecursionError):
            return self.reply(503, {"error": "Studio unavailable"})
        self.reply(200, state)

    def do_GET(self):
        if self.path != "/state":
            return self.reply(404, {"error": "Unknown route"})
        self.serve()

    def do_POST(self):
        if self.path not in FIELDS:
            return self.reply(404, {"error": "Unknown route"})
        try:
            if self.headers.get_content_type() != "application/json":
                raise ValueError
            if "Transfer-Encoding" in self.headers or len(self.headers.get_all("Content-Length", [])) != 1:
                raise ValueError
            size = int(self.headers["Content-Length"])
            if not 0 < size <= 4096:
                raise ValueError
            data = self.rfile.read(size)
            if len(data) != size:
                raise ValueError
            cmd = parse(self.path, data)
        except (ValueError, RecursionError, TimeoutError):
            return self.reply(400, {"error": "Invalid JSON command"})
        self.serve(cmd)


if __name__ == "__main__":
    with closing(sqlite3.connect("studio.db")) as db, db:
        db.execute("BEGIN IMMEDIATE")
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='studio'").fetchone():
            db.execute("CREATE TABLE studio (id INTEGER PRIMARY KEY, payload TEXT NOT NULL)")
            db.execute("INSERT INTO studio VALUES (1, ?)", (json.dumps(SEED),))
    with ThreadingHTTPServer(("127.0.0.1", int(os.getenv("PORT", "8080"))), Handler) as server:
        server.serve_forever()
