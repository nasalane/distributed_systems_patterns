import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlsplit
from urllib.request import Request, urlopen


SHARDS = [os.environ["SHARD_0_URL"], os.environ["SHARD_1_URL"]]


class AmbassadorHandler(BaseHTTPRequestHandler):
    def handle_request(self):
        parsed = urlsplit(self.path)
        params = parse_qs(parsed.query)
        if not parsed.path.startswith("/items/") or "key" not in params:
            self.respond(400, b"Use /items/<name>?key=<integer>\n")
            return

        try:
            shard_index = int(params["key"][0]) % len(SHARDS)
        except ValueError:
            self.respond(400, b"key must be an integer\n")
            return

        upstream_url = f"{SHARDS[shard_index]}{parsed.path}"
        body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
        request = Request(
            upstream_url,
            data=body if self.command == "PUT" else None,
            method=self.command,
        )
        try:
            with urlopen(request, timeout=5) as response:
                self.respond(response.status, response.read())
        except HTTPError as error:
            self.respond(error.code, error.read())
        except (TimeoutError, URLError) as error:
            print(f"upstream error: {error}", flush=True)
            self.respond(502, b"Shard unavailable\n")

        print(f"{self.command} {parsed.path} key={params['key'][0]} -> shard-{shard_index}", flush=True)

    do_GET = handle_request
    do_PUT = handle_request

    def respond(self, status, body):
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass


ThreadingHTTPServer(("0.0.0.0", 8081), AmbassadorHandler).serve_forever()
