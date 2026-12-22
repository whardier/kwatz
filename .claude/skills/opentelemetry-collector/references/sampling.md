# Sampling

Sample traces only. Metrics are already aggregated, and logs are reduced with `filter`.

## Choose

- **Head sampling** in the SDK decides at the root span, before anything is recorded. It is cheap and cannot see
  errors or latency. Always use a parent-based sampler (`OTEL_TRACES_SAMPLER=parentbased_traceidratio`,
  `OTEL_TRACES_SAMPLER_ARG=0.1`), so every service honors the root's decision and sampled traces stay complete.
- **Tail sampling** in a gateway Collector buffers every span of a trace, waits, then applies policies. Use it to
  keep every error and slow trace plus a fraction of the rest. It costs memory and delay, and it needs every span of
  a trace on the same instance.
- Combined rates multiply: a 10% head sample followed by a 10% baseline policy keeps 1% of ordinary traces, and no
  more than 10% of errors. Sample at the head only as hard as the error-retention goal allows.
- The `probabilistic_sampler` processor (`sampling_percentage`) is stateless sampling in the Collector, for sources
  whose SDK cannot be configured.

## Tail sampling

`tail_sampling` is a Beta contrib processor for traces. Confirm its stability for the installed release.

```yaml
processors:
  tail_sampling:
    decision_wait: 10s           # longer than the slowest trace that must be judged whole
    num_traces: 50000            # traces held in memory
    decision_cache:
      sampled_cache_size: 100000 # late spans of a kept trace are still kept
    policies:
      - name: drop-health
        type: drop
        drop:
          drop_sub_policy:
            - name: health-route
              type: string_attribute
              string_attribute: {key: http.route, values: [/healthz, /readyz]}
      - name: errors
        type: status_code
        status_code: {status_codes: [ERROR]}
      - name: slow
        type: latency
        latency: {threshold_ms: 500}
      - name: server-errors
        type: ottl_condition
        ottl_condition:
          error_mode: ignore
          span: ['attributes["http.response.status_code"] >= 500']
      - name: baseline
        type: probabilistic
        probabilistic: {sampling_percentage: 10}
```

- **How policies combine:** a trace is kept when any policy samples it, unless a `drop` policy matches, which always
  wins. Keeping errors plus 10% needs both an error policy and a probabilistic policy. `invert_match` is deprecated;
  use `drop` and `not`.
- Other policy types include `numeric_attribute`, `rate_limiting`, `and` (`and_sub_policy`), and `composite`.
- A client span for a request the caller canceled can stay `UNSET`, so an error-only policy misses it. Add a latency
  or attribute policy when cancellations matter.
- **Sizing:** `num_traces` must cover new traces per second times `decision_wait`, with headroom. A trace evicted
  before its decision is counted in `otelcol_processor_tail_sampling_sampling_trace_dropped_too_early`.
- **Order:** `memory_limiter`, then processors that need request context, then `tail_sampling`. It emits new
  batches, so the client context is gone afterward.

## More than one gateway

A plain load balancer splits a trace across replicas, and each replica judges a fragment. Put a first tier in front
that routes by trace ID with the `load_balancing` exporter.

```yaml
exporters:
  load_balancing:
    routing_key: traceID        # the default for traces
    protocol:
      otlp:                     # OTLP exporter settings without endpoint
        tls:
          ca_file: /certs/ca.crt
    resolver:
      dns:
        hostname: gateway       # a name that resolves to every gateway replica
        port: "4317"            # a string
```

- In Docker Compose a service name resolves to every replica, so the `dns` resolver works with `deploy.replicas`.
- When the replica set changes, part of the key space moves and traces in flight are split. Expect some wrong
  decisions during scaling and rollouts.
- `retry_on_failure` and `sending_queue` under `protocol.otlp` cover a slow backend but do not reroute. Enable the same
  keys at the top level of `load_balancing` to reroute after a replica disappears.

Verify with traces of a known mix: every error trace present, the baseline near its percentage, and no trace with
missing spans. A valid configuration does not show that routing keeps traces whole.
