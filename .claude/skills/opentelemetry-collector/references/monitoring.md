# Monitoring and troubleshooting the Collector

## Internal telemetry

The Collector serves its own metrics in Prometheus format on `http://127.0.0.1:8888/metrics` by default and writes
logs to stderr. Configure both under `service.telemetry`:

```yaml
service:
  telemetry:
    logs:
      level: info            # debug prints telemetry content; use it briefly
    metrics:
      level: normal          # none, basic, normal (default), detailed
      readers:
        - pull:
            exporter:
              prometheus:
                host: otel-collector   # only when another container scrapes it; default is loopback
                port: 8888
        - periodic:
            exporter:
              otlp:
                protocol: http/protobuf
                endpoint: https://metrics.example.com:4318
```

- `service.telemetry.metrics.address` is rejected. The listener is set through `readers`.
- Push internal metrics to a backend that does not depend on this Collector's own pipelines, or scrape over the
  Compose network. Do not publish port 8888.

## Metrics and alerts

Names are shown as the default endpoint serves them, without a `_total` or unit suffix. Read the endpoint of the
installed release before writing an alert. Each `spans` metric has `metric_points` and `log_records` siblings.

| Metric | Meaning | Alert when |
| ------ | ------- | ---------- |
| `otelcol_receiver_accepted_spans` | items taken in | flat while senders are active |
| `otelcol_receiver_refused_spans` | items rejected, usually by `memory_limiter` | rate above zero for minutes |
| `otelcol_exporter_sent_spans` | items delivered | |
| `otelcol_exporter_send_failed_spans` | items that failed after retries | rate above zero |
| `otelcol_exporter_enqueue_failed_spans` | items dropped because the queue was full | rate above zero |
| `otelcol_exporter_queue_size`, `otelcol_exporter_queue_capacity` | queue fill and limit | ratio above 0.8 |
| `otelcol_processor_incoming_items`, `otelcol_processor_outgoing_items` | per-processor flow | unexpected gap |
| `otelcol_process_memory_rss` | process memory | above 80% of the container limit |

- A failure counter may not exist until the first failure. Treat a missing series as zero; do not alert on absence.
- Brief refusals during a burst are the limiter working. Sustained refusals mean it is undersized.
- Alert when the scrape target is down.

## Health endpoint

`health_check` on port 13133 reports that the process is up and ready, not that exporters reach the backend. Leave
`check_collector_pipeline` off; upstream documents it as not working as expected.

## Finding missing telemetry

Work from the source toward the backend and stop at the first stage where the data disappears.

1. **Running the intended configuration?** Read the startup log and `print-config`. Check that the component is in
   a pipeline and the pipeline is under `service`.
2. **Does data arrive?** `otelcol_receiver_accepted_*` should rise. If not: wrong endpoint or port, gRPC against the
   HTTP port, TLS mismatch, rejected credentials, a listener bound to loopback inside a container, or an SDK that is
   not exporting. Read the SDK's own error log.
3. **Is it refused?** `otelcol_receiver_refused_*` rising means `memory_limiter` is pushing back.
4. **Is a processor dropping it?** Compare incoming and outgoing items per processor. Suspects: a `filter`
   condition that matches too much, sampling, or an OTTL statement under `error_mode: propagate`.
5. **Does it leave?** Compare `otelcol_exporter_sent_*` with `send_failed_*` and `enqueue_failed_*`, and read the
   exporter's log lines for the status the backend returned.
6. **Accepted but invisible?** Check the backend for rejected payloads, wrong temporality, a different
   `service.name` or tenant, and attributes removed by redaction.

To see the data, add a `debug` exporter with `verbosity: detailed`, send one known record, and remove it.

## Other symptoms

- **Killed for memory:** limiter above the container limit, `GOMEMLIMIT` unset, or a large in-memory queue.
- **Startup fails:** a storage directory not writable by UID 10001, or a component ID that is not in this
  distribution or uses an old name.
- **Wrong metric totals:** several replicas writing one series, or a missing instance dimension.
