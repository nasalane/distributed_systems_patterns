import os
import socket
import time


def emit(message):
    host = os.environ.get("ADAPTER_HOST", "localhost")
    port = int(os.environ.get("ADAPTER_PORT", "9000"))
    with socket.create_connection((host, port), timeout=5) as connection:
        connection.sendall((message + "\n").encode())


emit("INFO payment-api: server started")
time.sleep(1)
emit("WARN payment-api: retrying request")
time.sleep(1)
emit("ERROR payment-api: request failed")
while True:
    time.sleep(60)
