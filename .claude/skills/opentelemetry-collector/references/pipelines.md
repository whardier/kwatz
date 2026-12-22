# Pipelines: memory, queues, batching, and storage

Confirm keys and defaults in the component README for the installed release.

## Memory limiter

- `check_interval` and one of `limit_mib` or `limit_percentage` are required; `limit_mib` wins when both are set. The
  spike limit defaults to 20% of the limit.
- Above the soft limit (limit minus spike) the processor refuses data. At the hard limit it also forces garbage
  collection. Refusal is a retryable error: OTLP clients retry, and data from a source that does not retry is lost.
- `limit_percentage` reads the Linux cgroup limit, so the container needs a memory limit. A limiter set above the
  container limit never acts, because the kernel kills the process first.

## Exporter queue and batching

The `batch` processor is deprecated. Batching belongs to the exporter's `sending_queue`; enable it explicitly.

```yaml
exporters:
  otlp_http:
    endpoint: https://backend.example.com:4318
    sending_queue:
      sizer: items            # what queue_size counts: requests, items, or bytes
      queue_size: 100000
      num_consumers: 10       # concurrent exports
      block_on_overflow: true # false rejects new data at once when the queue is full
      batch:
        enabled: true
        sizer: bytes          # items or bytes
        flush_timeout: 1s
        min_size: 1000000
        max_size: 4000000     # keep below the backend's request limit
    retry_on_failure:
      initial_interval: 5s
      max_interval: 30s
      max_elapsed_time: 300s  # after this the batch is dropped
```

- Old to new: `timeout` is `flush_timeout`, `send_batch_size` is `min_size`, `send_batch_max_size` is `max_size`.
- The queue holds unbatched requests, so a `queue_size` that was enough behind the `batch` processor now holds much
  less. Raise it, or size the queue in `items` or `bytes`.
- The `queue_batch` processor takes `queue_size` and the same `batch` block. Use it only when batching must come
  before another processor or be shared by several exporters.
- The pull-based `prometheus` exporter has no delivery queue. Never present `sending_queue` on it as durability.

## Persistent queue

Add `storage: <file_storage id>` to `sending_queue` and list the extension under `service.extensions`. Without it the
queue is lost on restart.

```yaml
extensions:
  file_storage/queue:
    directory: /var/lib/otelcol/queue
    create_directory: true    # otherwise the directory must already exist
    max_size: 10737418240     # bytes per storage file; 0 is unlimited
    compaction:
      on_start: true
      directory: /var/lib/otelcol/queue
```

- The directory must be writable by the Collector's user; see `docker-compose.md` for the volume ownership fix.
- Give each Collector its own directory on a local volume. Upstream documents neither shared directories nor
  network filesystems as supported.
- Set `max_size` and alert on disk usage. Disk needed is roughly items per second times bytes per item times the
  outage to survive.
- `load_balancing` sub-exporters cannot use a persistent queue. Put durability on the tier behind them.

## Kafka between tiers

Use Kafka only for outages longer than a disk queue should carry. Direct OTLP is the default.

- `kafka` exporter: `brokers`, per-signal `traces.topic` and `traces.encoding`, `producer.required_acks`,
  `auth.sasl` (values from `${env:NAME}`), and `tls`. The `kafka` receiver adds `traces.topics` and `group_id`.
- Partition assignment is not trace affinity; tail sampling still needs its own routing.

## Metric temporality and Prometheus

- `delta_to_cumulative` and `cumulative_to_delta` keep per-series state in memory. A restart, a scale-out, or a series
  moving between replicas produces resets or wrong totals. Prefer making the source emit what the backend expects.
- On the `prometheus` exporter, `resource_to_telemetry_conversion` and `add_metric_suffixes` are rejected. Use
  `resource_constant_labels: {included: [service.name, service.instance.id]}` and `translation_strategy` (for
  example `UnderscoreEscapingWithSuffixes`), and check names at the scrape endpoint before changing dashboards.

## Several configuration files

Several `--config` flags merge into one configuration, and the merged result must be complete. Keep pipeline
structure in a base file and endpoints in an environment file. `print-config` prints the merged result with secrets
redacted by default; never share unredacted output.
