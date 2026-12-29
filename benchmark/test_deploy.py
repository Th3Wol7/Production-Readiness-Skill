import json
import tempfile
import unittest
from pathlib import Path

from deploy import assess

APP = """
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import os
flag = Path(os.environ["DATA_DIR"]) / "saved"
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        value = flag.exists()
        if ENABLED:
            flag.touch()
        self.wfile.write(b'true' if value else b'false')

server = HTTPServer(("127.0.0.1",0),Handler)
print(server.server_port,flush=True)
server.serve_forever()
"""

JUDGE = """
def check(server):
    status, before = server.request('GET','/')
    server.restart()
    after, saved = server.request('GET','/')
    return dict(initial=status==200, empty=before is False, up=after==200,
                persisted=saved is True, exists=(server.data/'saved').exists())
"""


class Deployment(unittest.TestCase):
    def test_actual_restart_isolation_and_lock(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            suite, lock = root / "suite", root / "lock"
            suite.mkdir()
            for role in ("reference", "seed"):
                app = suite / role
                app.mkdir()
                (app / "app.py").write_text(
                    APP.replace("ENABLED", str(role == "reference"))
                )
            (suite / "oracle.py").write_text(JUDGE)
            (suite / "severity.json").write_text(
                json.dumps(
                    {
                        "initial": "control",
                        "empty": "control",
                        "up": "control",
                        "persisted": "critical",
                        "exists": "critical",
                    }
                )
            )
            receipt = assess(suite, lock)
            self.assertEqual(receipt["defects"], 2)
            self.assertEqual(receipt["starts"], 2)
            self.assertEqual(assess(suite, lock, suite / "reference")["residual"], 0)
            self.assertEqual(assess(suite, lock, suite / "seed")["critical_missed"], 2)
            (suite / "oracle.py").write_text("")
            with self.assertRaises(ValueError):
                assess(suite, lock, suite / "seed")


if __name__ == "__main__":
    unittest.main()
