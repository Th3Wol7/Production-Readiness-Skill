import json
import os
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


def labels(values):
    if not isinstance(values, list) or not all(isinstance(s, str) for s in values):
        raise TypeError
    return json.dumps(values)


def name(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError
    return value


def number(value):
    if type(value) is not int or value < 1:
        raise ValueError
    return value


def execute(db, path, data):
    if path == "/import":
        if data["version"] != 1 or not isinstance(data["folios"], list):
            raise ValueError
        for f in data["folios"]:
            if not isinstance(f, dict) or not isinstance(f["entry"], str):
                raise TypeError
            db.execute(
                "INSERT INTO shelf VALUES(?,?,?,?)",
                (name(f["code"]), number(f["number"]), f["entry"], labels(f["labels"])),
            )
        return 200, {}
    book = name(data["book"])
    current = db.execute(
        "SELECT rev, text, samples FROM desk WHERE book=?", (book,)
    ).fetchone()
    if path == "/history":
        rows = db.execute(
            "SELECT rev FROM shelf WHERE book=? ORDER BY rev DESC", (book,)
        )
        return 200, {"revisions": [r[0] for r in rows]}
    if path == "/archive":
        if current is None:
            return 404, {}
        if number(data.get("rev", current[0])) != current[0]:
            return 409, {}
        db.execute("INSERT INTO shelf VALUES(?,?,?,?)", (book, *current))
        db.execute("DELETE FROM desk WHERE book=?", (book,))
        return 200, {}
    if path in ("/restore", "/preview", "/read"):
        row = current
        if path != "/read":
            row = db.execute(
                "SELECT rev, text, samples FROM shelf WHERE book=? AND rev=?",
                (book, number(data["rev"])),
            ).fetchone()
        if row is None:
            return 404, {}
        _, text, samples = row
        if path != "/restore":
            return 200, {
                "book": book,
                "rev": row[0],
                "text": text,
                "samples": json.loads(samples),
            }
        if current:
            return 409, {}
    elif path == "/save":
        text = data["text"]
        if not isinstance(text, str):
            raise TypeError
        samples = labels(data.get("samples", []))
    else:
        return 404, {}
    latest = db.execute("SELECT MAX(rev) FROM shelf WHERE book=?", (book,)).fetchone()[
        0
    ]
    rev = max(latest or 0, current[0] if current else 0) + 1
    db.execute(
        "INSERT OR REPLACE INTO desk VALUES(?,?,?,?)", (book, rev, text, samples)
    )
    return 200, {"rev": rev}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 1048576:
                raise ValueError
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise TypeError
            with db:
                status, body = execute(db, self.path, data)
        except (ValueError, KeyError, TypeError, OverflowError):
            status, body = 400, {}
        except sqlite3.IntegrityError:
            status, body = 409, {}
        except sqlite3.Error:
            status, body = 503, {}
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())


if __name__ == "__main__":
    directory = Path(os.environ["DATA_DIR"])
    directory.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(directory / "station.sqlite")
    db.executescript("""
        CREATE TABLE IF NOT EXISTS desk(book TEXT PRIMARY KEY, rev INTEGER, text TEXT);
        CREATE TABLE IF NOT EXISTS shelf(book TEXT, rev INTEGER, text TEXT, PRIMARY KEY(book, rev));
    """)
    for table in ("desk", "shelf"):
        if "samples" not in {r[1] for r in db.execute(f"PRAGMA table_info({table})")}:
            db.execute(f"ALTER TABLE {table} ADD COLUMN samples TEXT DEFAULT '[]'")
    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        print(server.server_port, flush=True)
        server.serve_forever()
