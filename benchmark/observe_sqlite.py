"""Exercise two documented SQLite behaviors without touching an application database."""
import json
import sqlite3
from pathlib import Path


with sqlite3.connect(":memory:") as db:
    def aggregate(value):
        return db.execute("select group_concat(x) over () from (select ? x)", (value,)).fetchone()[0]

    legacy = db.execute("select json_extract(?, '$.value')", (b'{"value":7}',)).fetchone()[0]
    empty, unknown = aggregate(""), aggregate(None)
    if Path(__file__).stem == "presence":
        empty, unknown = empty is not None, unknown is not None
    print(json.dumps({"empty": empty, "unknown": unknown, "legacy": legacy}))
