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
    "/cut": {"name", "reel", "start", "end"},
    "/drop": {"name"},
    "/move": {"name", "index"},
}
initial = dict(cuts=[], starts=[], seconds=0, unused={"X": 60, "Y": 60})


def apply(state, route, data):
    cuts = state["cuts"].copy()
    name = data["name"]
    require(isinstance(name, str) and re.fullmatch("[A-Za-z0-9_-]{1,24}", name),
            "Choose a short cut name")
    names = [c["name"] for c in cuts]
    if route == "/cut":
        require(name not in names, "Name already in use")
        reel, start, end = data["reel"], data["start"], data["end"]
        require(reel in ("X", "Y"), "Choose reel X or Y")
        require(type(start) is int and type(end) is int and 0 <= start < end <= 60,
                "Choose whole seconds with 0 <= start < end <= 60")
        for c in cuts:
            if c["reel"] == reel:
                require(end <= c["start"] or start >= c["end"], "Source already used")
        cuts.append(data)
    else:
        require(name in names, "Unknown cut")
        cut = cuts.pop(names.index(name))
        if route == "/move":
            index = data["index"]
            require(type(index) is int and 0 <= index <= len(cuts), "Invalid final index")
            cuts.insert(index, cut)

    fades = [0] + [2 if a["reel"] != b["reel"] else 0
                   for a, b in zip(cuts, cuts[1:])] + [0]
    starts = []
    seconds = 0
    unused = {"X": 60, "Y": 60}
    for i, c in enumerate(cuts):
        duration = c["end"] - c["start"]
        require(fades[i] + fades[i + 1] <= duration, f"Cut {c['name']} too short for fades")
        starts.append(seconds - fades[i])
        seconds = starts[-1] + duration
        unused[c["reel"]] -= duration
    return dict(cuts=cuts, starts=starts, seconds=seconds, unused=unused)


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
