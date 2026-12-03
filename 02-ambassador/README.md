# 2. Ambassador: route requests to shards

An ambassador is a proxy that handles network communication for an application. In this example, the client sends every request to one proxy. The proxy reads a `key` query parameter and routes the request to one of two backend instances. Each backend stores its own in-memory values.

```text
client -> ambassador (:8081) -> shard-0 or shard-1
```

The routing rule is `int(key) % 2`. The client does not need to know the backend addresses or implement the routing rule.

## Run

Requires Docker with the Compose plugin.

```sh
docker compose -f 02-ambassador/compose.yaml up --build
```

Store and read values through the ambassador:

```sh
curl -X PUT 'http://localhost:8081/items/color?key=7' -d 'blue'
curl 'http://localhost:8081/items/color?key=7'
curl 'http://localhost:8081/items/color?key=8'
```

The first two requests reach `shard-1`; the last reaches `shard-0`. The final request returns 404 because that shard has no `color` value. Use `docker compose ... logs -f ambassador` to see the route decisions.

Stop with `Ctrl-C`, then run `docker compose -f 02-ambassador/compose.yaml down` if needed.

## Experiment

Different values using keys 7 and 8, then read each value back. Restart the containers and observe that the values disappear: each shard stores data only in memory. What would need to change for this to hold durable data? (database or disk instead of pyhton dict)

## What to notice

- The ambassador centralizes routing, so clients use one endpoint.
- Every key always maps to the same shard while the number of shards and routing rule stay fixed.
- This simple modulo rule remaps many keys when you add or remove a shard. Consistent hashing is a better fit when shard membership changes.
