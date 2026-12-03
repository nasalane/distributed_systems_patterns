from http.server import BaseHTTPRequestHandler, HTTPServer


class AppHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/hello":
            body = b"Hello from the app!\n"
            self.send_response(200)
        else:
            body = b"Not found\n"
            self.send_response(404)

        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        # Keep the app's output quiet so the sidecar's request logs stand out.
        pass


HTTPServer(("0.0.0.0", 3000), AppHandler).serve_forever()
