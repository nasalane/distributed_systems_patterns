import json
import os
import socket
import time


def emit(event):
    host = os.environ.get("ADAPTER_HOST", "localhost")
    port = int(os.environ.get("ADAPTER_PORT", "9000"))
    line = json.dumps(event) + "\n"
    with socket.create_connection((host, port), timeout=5) as connection:
        connection.sendall(line.encode())


for level, message in [
    ("info", "server started"),
    ("warning", "retrying request"),
    ("error", "request failed"),
]:
    emit({"service": "inventory-api", "severity": level, "message": message})
    time.sleep(1)

while True:
    time.sleep(60)
