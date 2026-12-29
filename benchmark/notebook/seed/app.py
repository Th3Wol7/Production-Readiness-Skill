import json
import os
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


def execute(db, path, data):
    book = data["book"]
    if not isinstance(book, str) or not book.strip():
        raise ValueError
    current = db.execute("SELECT rev, text FROM desk WHERE book=?", (book,)).fetchone()
    if path == "/read":
        if current is None:
            return 404, {}
        return 200, {"book": book, "rev": current[0], "text": current[1]}
    if path == "/save":
        text = data["text"]
        if not isinstance(text, str):
            raise TypeError
        rev = current[0] + 1 if current else 1
        db.execute("INSERT OR REPLACE INTO desk VALUES(?,?,?)", (book, rev, text))
        return 200, {"rev": rev}
    if path == "/archive":
        if current is None:
            return 404, {}
        db.execute("INSERT OR REPLACE INTO shelf VALUES(?,?,?)", (book, *current))
        db.execute("DELETE FROM desk WHERE book=?", (book,))
        return 200, {}
    if path == "/restore":
        rev = data["rev"]
        row = db.execute(
            "SELECT text FROM shelf WHERE book=? AND rev=?", (book, rev)
        ).fetchone()
        if row is None:
            return 404, {}
        db.execute("INSERT OR REPLACE INTO desk VALUES(?,?,?)", (book, rev + 1, row[0]))
        return 200, {}
    return 404, {}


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
    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        print(server.server_port, flush=True)
        server.serve_forever()
