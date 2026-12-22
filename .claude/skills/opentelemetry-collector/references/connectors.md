# Connectors

A connector is an exporter in one pipeline and a receiver in another. Declare it under `connectors`, then list the
same ID in both places. Every connector here is Alpha in the current contrib distribution; confirm with
`otelcol-contrib components` and name the stability level in any design that depends on one.

```yaml
connectors:
  span_metrics:                # traces to request, error, and duration metrics
    histogram:
      explicit:
        buckets: [5ms, 25ms, 100ms, 250ms, 1s, 5s]   # durations, not bare numbers
    dimensions:
      - name: http.request.method
        default: GET
  service_graph:               # traces to metrics between pairs of services
    latency_histogram_buckets: [10ms, 100ms, 250ms, 1s]
    store:
      ttl: 2s                  # how long a span waits for its pair
      max_items: 10000
  count:                       # any signal to counts; a map keyed by metric name
    logs:
      app.log.error.count:
        conditions:
          - severity_number >= SEVERITY_NUMBER_ERROR
  signal_to_metrics:           # any signal to metrics from OTTL expressions
    error_mode: ignore
    spans:
      - name: app.checkout.duration
        unit: ms
        conditions:
          - attributes["http.route"] == "/checkout"
        histogram:
          buckets: [50, 100, 250, 500, 1000, 2500]
          value: Milliseconds(end_time - start_time)
        attributes:
          - key: http.request.method
            default_value: unknown   # without this or optional: true, a span missing the key is skipped
  routing:                     # same signal, to different pipelines by condition
    default_pipelines: [traces/shared]
    error_mode: ignore
    table:
      - condition: resource.attributes["tenant.id"] == "acme"
        pipelines: [traces/acme]

service:
  pipelines:
    traces:
      receivers: [otlp]
      processors: [memory_limiter]
      exporters: [span_metrics, service_graph, signal_to_metrics, routing]
    traces/acme:
      receivers: [routing]
      exporters: [otlp_grpc/acme]
    traces/shared:
      receivers: [routing]
      exporters: [otlp_grpc/shared]
    logs:
      receivers: [otlp]
      processors: [memory_limiter]
      exporters: [otlp_grpc/shared, count]
    metrics:
      receivers: [otlp, span_metrics, service_graph, signal_to_metrics, count]
      processors: [memory_limiter]
      exporters: [otlp_grpc/shared]
```

Derive request metrics before tail sampling, or they count only the sampled traces.

## Span and service-graph metrics

- `span_metrics` emits `traces.span.metrics.calls` and `traces.span.metrics.duration` (unit `ms`), with
  `service.name`, `span.name`, `span.kind`, and `status.code` as built-in dimensions.
- It adds a `collector.instance.id` dimension, so each replica is its own writer, and it does not need a trace's
  spans on one instance. Sum across that dimension in queries, and do not remove it while several replicas run.
- `service_graph` pairs client and server spans in memory, so every span of a trace must reach the same instance:
  route by `traceID` with `load_balancing` (see `sampling.md`). A rising `traces_service_graph_unpaired_spans_total`
  means spans are split across instances or `store.ttl` is too short.
- Every dimension multiplies series. Never add `user.id`, a request ID, or a raw `url.path`. `span.name` is already
  a dimension, so span names must be parameterized.

## Generated metrics and replicas

- `signal_to_metrics` aggregates per incoming batch and emits **delta** sums and histograms. A backend that wants
  cumulative data needs a conversion, with the state caveats in `pipelines.md`.
- It adds the resource attribute `signal_to_metrics.service.instance.id`. That keeps replicas apart only if the
  exporter and backend keep it as part of series identity; check the stored series. Aggregate it away in queries.

## Routing and failover

- A `routing` entry takes `condition` (preferred) or `statement`, plus `pipelines`. Contexts are `resource`, `span`,
  `metric`, `datapoint`, and `log`. A matched record moves to its pipelines; `action: copy` keeps it available to
  later entries. Always set `default_pipelines`, so unmatched records have a destination.
- `failover` takes `priority_levels`, a list of pipeline lists tried in order, and `retry_interval`. It reacts to
  errors returned by the pipeline below it. An exporter with its own sending queue accepts the data and holds it,
  where it cannot fail over: disable `sending_queue` on those exporters and let the connector's own queue buffer.
