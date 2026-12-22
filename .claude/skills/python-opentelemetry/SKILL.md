---
name: python-opentelemetry
description: >
  Load when adding or reviewing OpenTelemetry in Python code: SDK setup, zero-code instrumentation, spans, metrics, log
  correlation, attribute names and cardinality, context propagation, GenAI spans and token metrics, or Claude Code
  telemetry settings. Covers application-side instrumentation. Not for Collector configuration
  (opentelemetry-collector).
sources:
  - path: .reference/skills.sh/.agents/skills/opentelemetry-skill
    date: 2026-12-22
    hash: d4affeb85d443e3f1d889276ac8e180e58fd03845970b532ede82f50d3b1d8a0
---

# OpenTelemetry in Python

Code targets Python 3.14. The project sets no version for the OpenTelemetry API, SDK, instrumentation packages, or
semantic conventions. Write for the current releases and check the documentation for the installed ones: the logs
API, the GenAI conventions, and most instrumentation packages are still unstable and change between releases.

## Decide first

1. **One owner initializes telemetry.** Either the `opentelemetry-instrument` launcher or one application function
   installs the providers, once per process. Both together produce duplicate spans or silently ignored providers.
2. **One owner per boundary.** An inbound HTTP request, an outbound call, or a model call is instrumented by exactly
   one layer. Check that a request yields one `SERVER` span, not two.
3. **Start with instrumentation libraries, then add manual spans** for business operations the libraries cannot see.
   Do not wrap every function.
4. **Export OTLP to a Collector,** not straight to a vendor. The endpoint, credentials, sampling ratio, and service
   name come from the environment, not from code.

## Zero-code setup with uv

```bash
uv add opentelemetry-distro opentelemetry-exporter-otlp
uv run opentelemetry-bootstrap -a requirements | uv add --requirement -
uv run opentelemetry-instrument python -m myapp
```

- `opentelemetry-bootstrap -a requirements` prints the instrumentation packages that match the installed libraries.
  Its `-a install` mode does not work with uv environments. Run it again after dependencies change.
- Configure with the standard variables:

  | Variable | Purpose |
  | -------- | ------- |
  | `OTEL_SERVICE_NAME` | service name; without it the service shows as `unknown_service` |
  | `OTEL_RESOURCE_ATTRIBUTES` | for example `deployment.environment.name=prod,service.version=<version>` |
  | `OTEL_EXPORTER_OTLP_ENDPOINT` | base URL, for example `http://otel-collector:4317` |
  | `OTEL_EXPORTER_OTLP_PROTOCOL` | `grpc` (port 4317) or `http/protobuf` (port 4318) |
  | `OTEL_EXPORTER_OTLP_HEADERS` | credentials as `key=value` pairs, from a secret, never from source |
  | `OTEL_TRACES_EXPORTER`, `OTEL_METRICS_EXPORTER`, `OTEL_LOGS_EXPORTER` | `otlp`, `console`, or `none` |
  | `OTEL_TRACES_SAMPLER`, `OTEL_TRACES_SAMPLER_ARG` | `parentbased_traceidratio` and a ratio such as `0.1` |

- A development reloader, such as Flask's, breaks the launcher. Disable the reloader when instrumenting.

Programmatic setup, the logging bridge, worker processes, shutdown, and tests are in `references/sdk-setup.md`.

## Rules for spans

- Get a tracer once per module with `trace.get_tracer("<package name>")`. Use
  `with tracer.start_as_current_span(...)`, which ends the span on every path. It also works as a decorator.
- **Names are low cardinality:** `process_order`, `GET /orders/{id}`, `SELECT orders`. Identifiers go in attributes.
- **Kinds:** `SERVER` and `CLIENT` for synchronous remote calls, `PRODUCER` and `CONSUMER` for messaging, `INTERNAL`
  (the default) for in-process work.
- **Status:** leave it unset on success. Set `StatusCode.ERROR` with a short description when the operation failed,
  and set `error.type` to the exception class name. On a `SERVER` span a 4xx response is not an error; on a `CLIENT`
  span it is.
- **Attributes** use semantic-convention names. Import constants from `opentelemetry.semconv.attributes.*`
  (stable) or `opentelemetry.semconv._incubating.attributes.*` (unstable, may change). Current HTTP names are
  `http.request.method`, `http.response.status_code`, `http.route`, `url.full`, `url.path`, and `server.address`;
  database names are `db.system.name`, `db.namespace`, `db.operation.name`, `db.collection.name`, and
  `db.query.text`. Not the older `http.method`, `http.status_code`, `http.url`, `db.system`, or `db.statement`.
- Custom attributes take a namespace of your own, such as `order.channel`. Never invent names under `otel.*` or an
  existing convention's namespace.
- **Never put secrets or personal data in attributes, span names, or exception messages:** tokens, passwords, emails,
  full query strings, SQL with literal values, request bodies, prompts. Redact in the application first; the
  Collector is the second line.
- A finished span is immutable. A span processor's `on_end` receives a read-only span, so it cannot scrub
  attributes. Redact before calling `set_attribute`.

## Rules for metrics

- Create instruments once, at module level, from `metrics.get_meter("<package name>")`. Counter for things that
  only go up, up-down counter for values that rise and fall, histogram for distributions such as durations, and
  observable instruments for values read on demand.
- Names are dotted lowercase (`orders.processed`), with a UCUM unit (`s`, `By`, `{order}`). Durations are seconds.
- **Every attribute multiplies series.** An attribute with unbounded values, such as a user ID, session ID, request
  ID, email, or raw URL path, does not belong on a metric. Put it on the span or log. As a working limit, question
  any metric attribute with more than about 100 values.
- Use a `View` with `attribute_keys` to drop attributes that a library adds. The SDK caps each instrument at 2000
  attribute sets by default and folds the excess into one series marked `otel.metric.overflow=true`; seeing that
  attribute means a cardinality problem, not a fix.

## Rules for logs and events

- Keep using the standard-library `logging` module. Bridge it to OpenTelemetry so records carry the active trace and
  span IDs; do not hand-format IDs into messages.
- For a new event or a recorded exception, emit a log record with an `event_name` through the Logs API instead of
  `span.add_event()` or `span.record_exception()`. The span-event API is being phased out in favor of log-based
  events. Existing calls keep working and need no urgent rewrite.
- By default `start_as_current_span` records an escaping exception on the span, with its message and stack trace.
  Pass `record_exception=False` where messages may hold sensitive data or the exception is already logged.

## Context propagation

- Instrumentation libraries propagate W3C `traceparent` for HTTP and gRPC. Do it by hand only for transports they do
  not cover, such as a queue message: `opentelemetry.propagate.inject(carrier)` when sending and
  `context = propagate.extract(carrier)` then `start_as_current_span(name, context=context)` when receiving.
- Context lives in `contextvars`, so it follows `asyncio` tasks and `asyncio.to_thread`. It does not follow work
  submitted to an executor or another process; pass a carrier and extract it there.
- Baggage travels to every downstream service in headers. Never put secrets or personal data in it.

## Review checks

1. Providers are set once, and nothing calls `set_tracer_provider` at import time in a library.
2. Batch processors in production; `SimpleSpanProcessor` only in tests.
3. Shutdown flushes every provider.
4. No unbounded metric attributes; span names contain no identifiers.
5. No credentials or personal data in attributes, and none in OTLP headers written in code.
6. One span per boundary, with attribute names from the current conventions.
7. Telemetry failures never break the request path: no exceptions raised from instrumentation code.

## References

- `references/sdk-setup.md`: read when writing programmatic SDK setup, the logging bridge, worker or pre-fork
  initialization, shutdown, or tests that assert on telemetry.
- `references/genai.md`: read when instrumenting model calls, tools, or agents, or reviewing token metrics and
  prompt capture.
- `references/claude-code.md`: read when enabling or reviewing Claude Code's own telemetry export.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `opentelemetry-collector` (`.claude/skills/opentelemetry-collector/`): load when configuring the Collector that
  receives this telemetry: pipelines, sampling, redaction, or its Docker Compose service.
- `python-langchain` (`.claude/skills/python-langchain/`): load when building the LangChain or LangGraph agent whose
  calls are being instrumented.
- `python-fastapi` (`.claude/skills/python-fastapi/`): load when wiring telemetry into a FastAPI application factory or
  lifespan.
- `python-uv` (`.claude/skills/python-uv/`): load when adding the OpenTelemetry packages or changing the lockfile.
- `python-testing` (`.claude/skills/python-testing/`): load when writing the pytest fixtures around telemetry
  assertions.
