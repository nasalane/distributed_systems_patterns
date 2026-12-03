import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


APP_URL = os.environ.get("APP_URL", "http://app:3000")


class ProxyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        request = Request(f"{APP_URL}{self.path}", method="GET")
        try:
            with urlopen(request, timeout=5) as response:
                status = response.status
                body = response.read()
                content_type = response.headers.get("Content-Type", "text/plain")
        except HTTPError as error:
            status = error.code
            body = error.read()
            content_type = error.headers.get("Content-Type", "text/plain")
        except (TimeoutError, URLError) as error:
            status = 502
            body = b"App unavailable\n"
            content_type = "text/plain; charset=utf-8"
            print(f"upstream error: {error}", flush=True)

        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        print(f"{self.command} {self.path} -> {status}", flush=True)

    def log_message(self, format, *args):
        pass


ThreadingHTTPServer(("0.0.0.0", 8080), ProxyHandler).serve_forever()
