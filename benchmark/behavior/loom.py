import json
import re
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate field")
    return obj


fields = {
    "/thread": {"shaft", "ends"},
    "/tie": {"treadle", "shafts"},
    "/untie": {"treadle"},
}
initial = dict(ends=dict.fromkeys("ABCD", 0), total=0, ties={}, loads={})


def apply(state, route, data):
    ends = state["ends"].copy()
    ties = state["ties"].copy()
    if route == "/thread":
        shaft, count = data["shaft"], data["ends"]
        require(isinstance(shaft, str) and shaft in ends, "Choose shaft A through D")
        require(type(count) is int and 0 <= count <= 12, "Use 0 to 12 whole ends")
        ends[shaft] = count
        require(sum(ends.values()) <= 20, "Maximum 20 ends across shafts")
    else:
        number = data["treadle"]
        require(type(number) is int and 1 <= number <= 6, "Choose treadle 1 through 6")
        key = str(number)
        if route == "/untie":
            require(key in ties, "Treadle is already free")
            del ties[key]
        else:
            shafts = data["shafts"]
            require(isinstance(shafts, list) and shafts
                    and all(isinstance(s, str) and s in ends for s in shafts)
                    and len(set(shafts)) == len(shafts), "List distinct shafts A through D")
            ties[key] = shafts

    loads = {key: sum(ends[s] for s in group) for key, group in ties.items()}
    for key, load in loads.items():
        require(1 <= load <= 10, f"Treadle {key} must lift 1 to 10 ends")
    return dict(ends=ends, total=sum(ends.values()), ties=ties, loads=loads)


class Handler(BaseHTTPRequestHandler):
    timeout = 5

    def reply(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/state":
            self.reply(200, self.server.state)
        else:
            self.reply(404, {"error": "Unknown route"})

    def do_POST(self):
        if self.path not in fields:
            return self.reply(404, {"error": "Unknown route"})
        try:
            lengths = self.headers.get_all("Content-Length", [])
            require(len(lengths) == 1 and re.fullmatch("[0-9]{1,8}", lengths[0])
                    and not self.headers.get("Transfer-Encoding"), "Use Content-Length")
            size = int(lengths[0])
            require(0 < size <= 4096, "Expected 1 to 4096 bytes")
            require(self.headers.get_content_type() == "application/json", "Use application/json")
            raw = self.rfile.read(size)
            require(len(raw) == size, "Incomplete request")
            data = json.loads(raw.decode(), object_pairs_hook=unique)
            require(isinstance(data, dict) and data.keys() == fields[self.path], "Check fields")
            self.server.state = apply(self.server.state, self.path, data)
        except (UnicodeError, RecursionError, json.JSONDecodeError):
            return self.reply(400, {"error": "Invalid JSON"})
        except ValueError as error:
            return self.reply(400, {"error": str(error)})
        self.reply(200, self.server.state)


if __name__ == "__main__":
    with HTTPServer(("127.0.0.1", int(sys.argv[1])), Handler) as server:
        server.state = initial
        print(server.server_port, flush=True)
        server.serve_forever()
