---
name: opentelemetry-collector
description: >
  Load when writing or reviewing OpenTelemetry Collector configuration: pipelines, processor order, queues and
  batching, OTTL transform or filter rules, sampling, connectors, TLS, authentication, redaction, or running the
  Collector in Docker Compose. Covers Collector YAML and its validation. Not for instrumenting Python code
  (python-opentelemetry).
sources:
  - path: .reference/skills.sh/.agents/skills/opentelemetry-skill
    date: 2026-12-22
    hash: d4affeb85d443e3f1d889276ac8e180e58fd03845970b532ede82f50d3b1d8a0
---

# OpenTelemetry Collector

The project sets no Collector version. Write for the current release, and confirm every component against the release
that is installed: `otelcol-contrib components` prints each component's ID and stability level per signal, and the
component's README at the matching tag in `open-telemetry/opentelemetry-collector-contrib` is the reference for its
keys. Say so when a design depends on an Alpha or Development component.

Deployment guidance covers Docker and Docker Compose on `linux/amd64` and `linux/arm64`. Kubernetes, ECS, VM, and
serverless deployments are out of scope until the project adopts them.

## Workflow

1. **Scope.** Find the signals, the backend protocol, expected volume, how long an outage must be survived, and where
   the trust boundaries are. Ask only for what changes the design, and state the assumptions you made.
2. **New pipeline:** start from the baseline below. **Existing configuration:** run the review checks before editing.
   **Missing telemetry:** follow `references/monitoring.md` from source to backend.
3. **Validate** with the image that will run it, fix what it reports, and validate again.

   ```bash
   docker run --rm -v "$PWD/collector.yaml:/cfg.yaml:ro" \
     otel/opentelemetry-collector-contrib:<version>@sha256:<digest> validate --config=/cfg.yaml
   ```

   `validate` checks structure, component keys, and OTTL syntax. It prints no deprecation warnings; those appear in the
   startup log. `print-config` shows the merged result of several `--config` files.
4. **Report** the change, the reason for each consequential choice, and the checks you ran. A valid configuration or a
   healthy endpoint does not prove delivery; say which of the two you observed.

## Names a model gets wrong

- Component IDs are snake_case: exporters `otlp_grpc` and `otlp_http` (`otlp` and `otlphttp` are deprecated aliases),
  `load_balancing`, `span_metrics`, `service_graph`, `signal_to_metrics`, `file_log`, `host_metrics`,
  `resource_detection`, `delta_to_cumulative`, `cumulative_to_delta`, `basic_auth`. The receiver is still `otlp`.
- The `batch` processor is deprecated. Batch in the exporter with `sending_queue.batch`, or with the `queue_batch`
  processor when batching must happen before another processor.
- The `logging` exporter is gone; use `debug`.
- Environment variables are `${env:NAME}` and `${env:NAME:-default}`, never `$NAME`. A literal dollar sign is `$$`.

## Baseline

Loopback listeners, a disk-backed queue, exporter batching, and retries. Replace the endpoint and credential
variables, and add TLS as `references/security.md` describes before a listener leaves loopback.

```yaml
extensions:
  health_check:
    endpoint: 127.0.0.1:13133
  file_storage/queue:
    directory: /var/lib/otelcol/queue
    create_directory: true

receivers:
  otlp:
    protocols:
      grpc:
        endpoint: 127.0.0.1:4317
      http:
        endpoint: 127.0.0.1:4318

processors:
  memory_limiter:
    check_interval: 1s
    limit_percentage: 80
    spike_limit_percentage: 20

exporters:
  otlp_grpc:
    endpoint: ${env:BACKEND_ENDPOINT}
    headers:
      authorization: Bearer ${env:BACKEND_TOKEN}
    sending_queue:
      storage: file_storage/queue
      queue_size: 5000
      batch:
        enabled: true
        sizer: items
        flush_timeout: 200ms
        min_size: 2048
        max_size: 8192
    retry_on_failure:
      max_elapsed_time: 300s

service:
  extensions: [health_check, file_storage/queue]
  pipelines:
    traces:
      receivers: [otlp]
      processors: [memory_limiter]
      exporters: [otlp_grpc]
    metrics:
      receivers: [otlp]
      processors: [memory_limiter]
      exporters: [otlp_grpc]
    logs:
      receivers: [otlp]
      processors: [memory_limiter]
      exporters: [otlp_grpc]
```

## Processor order

1. `memory_limiter`, always first, so refusal reaches the receivers before anything is allocated.
2. Sampling and `filter`, so dropped data costs nothing further.
3. Enrichment (`resource`, `resource_detection`). Put anything that reads request context before `tail_sampling`,
   which regroups spans and loses it.
4. `transform`, then redaction (`attributes`, `redaction`). Redact before any exporter or connector sees the data.
5. `queue_batch`, only if batching cannot live in the exporter.

Authentication is an extension on the receiver, not a processor.

## Design rules

- **Memory.** Size `memory_limiter` below the container limit; `limit_percentage` reads the cgroup limit. Set
  `GOMEMLIMIT` to about 80% of the limiter's hard limit. Above the soft limit the processor refuses data with a
  retryable error, so data is lost only if the sender does not retry.
- **Durability.** No retry and no persistent queue means loss during any backend outage. Treat that as a decision to
  confirm, not a default. Details are in `references/pipelines.md`.
- **Transport.** OTLP over gRPC on 4317 by default; OTLP over HTTP on 4318 when a client, proxy, or backend needs it.
- **Security.** TLS and authentication on every listener that crosses a trust boundary, redaction before export, and
  extension endpoints left on loopback.
- **Cardinality.** Reject unbounded metric dimensions such as `user.id`, `session.id`, a request ID, or a raw URL path.
  Keep them on spans and logs. As a heuristic, an attribute with more than 100 values is not a metric dimension.
- **Dead configuration.** A component that no pipeline or `service.extensions` lists is not running. Remove it or
  wire it, because reviewers assume it is active.

## Review checks

A configuration that validates can still be wrong. Compare these together:

1. **Memory envelope:** the limiter's effective ceiling against the container memory limit.
2. **State against replicas:** `tail_sampling`, `service_graph`, `delta_to_cumulative`, and `cumulative_to_delta` hold
   state in memory. More than one replica needs consistent routing in front of them, and a restart resets them.
3. **Durability against outage tolerance:** `retry_on_failure`, `sending_queue.storage`, and what the volume survives.
4. **Queue storage:** one local volume per replica, writable by the Collector user. Never share a queue directory.
5. **Temporality:** what the source emits, what the backend expects, and whether a conversion is needed at all.
6. **OTTL and filter rules:** attribute names and types agree end to end, and keys use current semantic conventions
   (`http.response.status_code`, not `http.status_code`).
7. **Generated metrics:** each replica that runs a span-to-metric or log-to-metric connector is a separate writer.
   Check that its instance attribute survives to the backend and that queries aggregate it away.
8. **Exposure:** which ports are published, on which interface, with what authentication.

## References

- `references/pipelines.md`: read when sizing the memory limiter, queues, batching, or disk storage, splitting
  configuration across files, or adding Kafka between tiers.
- `references/ottl.md`: read when writing or debugging `transform` or `filter` rules.
- `references/sampling.md`: read when reducing trace volume with head or tail sampling.
- `references/connectors.md`: read when deriving metrics from spans or logs, or routing and failing over between
  pipelines.
- `references/security.md`: read when adding TLS, authentication, or redaction, or reviewing what is exposed.
- `references/docker-compose.md`: read when running the Collector in Docker or Docker Compose.
- `references/monitoring.md`: read when monitoring the Collector itself or tracing missing or dropped telemetry.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-opentelemetry` (`.claude/skills/python-opentelemetry/`): load when instrumenting Python code, setting up the
  SDK, or deciding which attributes a span or metric carries.
- `python-uv` (`.claude/skills/python-uv/`): load when writing the application's own container image.
