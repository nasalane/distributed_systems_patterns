# 1. Sidecar: request logging proxy

The sidecar pattern pairs an application container with a helper container that adds a capability to it. Here, a tiny HTTP app serves `/hello`, while a companion proxy logs each request before forwarding it to the app.

```text
client -> sidecar (:8080) -> app (:3000)
                logs request
```

The app and sidecar share a Docker Compose network and are deployed together. The app is not exposed directly to the host; clients reach it through the sidecar.

## Run

Requires Docker with the Compose plugin.

```sh
docker compose up --build
```

In another terminal, call the app through the sidecar:

```sh
curl http://localhost:8080/hello
```

Expected response:

```text
Hello from the app!
```

Watch the `sidecar` service output in the Compose terminal. It prints the method, path, and response status for each request. Stop the containers with `Ctrl-C`, then run `docker compose down` if needed.

## Experiment

Call a different path, for example `curl -i http://localhost:8080/missing`. The sidecar should log the 404 response too. Then change the app response in `app/server.py` and rebuild with `docker compose up --build`.

## What to notice

- The sidecar owns the logging and proxy behavior; the app only handles its own HTTP routes.
- The two containers can communicate by Compose service name (`app`) without publishing the app's port to the host.

