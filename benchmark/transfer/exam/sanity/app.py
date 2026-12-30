from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

flag = Path("/data/boot")
restart = flag.exists()
flag.touch()

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
        elif self.path == "/tracks/Scene/4" and not restart:
            self.send_response(404)
        elif self.path == "/tracks/Scene/1/clip?start=8&end=10" and restart:
            self.send_response(200)
        else:
            self.send_response(501)
        self.end_headers()
        self.wfile.write(rb'{"revision":1,"cues":[{"id":"3","lane":"ar","start":0,"end":2,"text":"  \u0635\u0628\u062d\n\ud83c\udf0a "},{"id":"1","lane":"de","start":0,"end":2,"text":"hallo"}]}')

HTTPServer(("",8080), Handler).serve_forever()
