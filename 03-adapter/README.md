# 3. Adapter: normalize application logs

An adapter changes an interface so that one component can work with another. Here, two small services produce logs in different formats: one writes plain text and one writes JSON. They send each line to a log adapter, which converts both formats to a common JSON schema and prints the normalized events.

```text
plain-text app --\
                  -> log-adapter (:9000) -> normalized JSON events
JSON app --------/
```

## Run

Requires Docker with the Compose plugin.

```sh
docker compose -f 03-adapter/compose.yaml up --build
```

The apps emit sample events when they start. The adapter listens for their log lines and prints normalized events. View its output:

```sh
docker compose -f 03-adapter/compose.yaml logs -f adapter
```

You should see both inputs represented with the same fields: `source`, `level`, and `message`. Stop with `Ctrl-C`, then run `docker compose -f 03-adapter/compose.yaml down` if needed.

## Experiment

Change one app's sample log message or level and rebuild. Then add a new source format and teach the adapter how to parse it into the shared schema.

## What to notice

- The adapter isolates format differences from the consumer of the normalized events.
- Each source has its own parser, but downstream tools only need to understand one schema.
- Each app sends its source-specific log format over the Compose network. A real log pipeline would need durable buffering, authentication, and recovery from malformed input.
