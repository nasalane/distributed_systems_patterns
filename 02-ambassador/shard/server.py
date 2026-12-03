import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote


SHARD_NAME = os.environ.get("SHARD_NAME", "unnamed-shard")
values = {}


class ShardHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        key = unquote(self.path.removeprefix("/items/"))
        if key not in values:
            self.respond(404, f"{SHARD_NAME}: key not found\n".encode())
            return
        self.respond(200, f"{SHARD_NAME}: {values[key]}\n".encode())

    def do_PUT(self):
        key = unquote(self.path.removeprefix("/items/"))
        body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
        values[key] = body.decode()
        self.respond(200, f"{SHARD_NAME}: stored {key}\n".encode())

    def respond(self, status, body):
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass


ThreadingHTTPServer(("0.0.0.0", 3000), ShardHandler).serve_forever()
