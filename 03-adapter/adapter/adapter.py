import json
import re
from socketserver import StreamRequestHandler, ThreadingTCPServer


PLAIN_LOG = re.compile(r"^(INFO|WARN|ERROR) ([^:]+): (.+)$")


def normalize(source, line):
    if source == "plain-app":
        match = PLAIN_LOG.match(line)
        if not match:
            return None
        level, service, message = match.groups()
        return {"source": service, "level": level.lower(), "message": message}

    try:
        event = json.loads(line)
    except json.JSONDecodeError:
        return None
    level = event.get("severity", "unknown").lower()
    if level == "warning":
        level = "warn"
    return {
        "source": event.get("service", source),
        "level": level,
        "message": event.get("message", ""),
    }


class AdapterHandler(StreamRequestHandler):
    def handle(self):
        for raw_line in self.rfile:
            line = raw_line.decode(errors="replace").strip()
            if not line:
                continue
            source = "plain-app" if PLAIN_LOG.match(line) else "json-app"
            event = normalize(source, line)
            if event:
                print(json.dumps(event), flush=True)
            else:
                print(json.dumps({"source": source, "level": "error", "message": "unrecognized log line", "raw": line}), flush=True)


class ReusableThreadingTCPServer(ThreadingTCPServer):
    allow_reuse_address = True


with ReusableThreadingTCPServer(("0.0.0.0", 9000), AdapterHandler) as server:
    server.serve_forever()
