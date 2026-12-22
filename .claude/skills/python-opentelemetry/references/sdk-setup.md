# SDK setup, logging, workers, shutdown, and tests

Use programmatic setup when the application owns initialization. Do not combine it with the
`opentelemetry-instrument` launcher. Add the packages with `uv add opentelemetry-sdk opentelemetry-exporter-otlp`.

## Providers

```python
from collections.abc import Callable

from opentelemetry import metrics, trace
from opentelemetry.exporter.otlp.proto.grpc.log_exporter import OTLPLogExporter
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.logs import set_logger_provider
from opentelemetry.sdk.logs import LoggerProvider
from opentelemetry.sdk.logs.export import BatchLogRecordProcessor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.metrics.view import View
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.trace.sampling import ParentBasedTraceIdRatio


def configure_telemetry(service_name: str, sample_ratio: float = 1.0) -> Callable[[], None]:
    """Install the global providers once per process and return the shutdown function."""
    resource = Resource.create({"service.name": service_name})

    tracer_provider = TracerProvider(resource=resource, sampler=ParentBasedTraceIdRatio(sample_ratio))
    tracer_provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
    trace.set_tracer_provider(tracer_provider)

    meter_provider = MeterProvider(
        resource=resource,
        metric_readers=[PeriodicExportingMetricReader(OTLPMetricExporter())],
        views=[
            View(
                instrument_name="orders.processed",
                attribute_keys={"order.channel", "outcome"},  # every other attribute is dropped
            )
        ],
    )
    metrics.set_meter_provider(meter_provider)

    logger_provider = LoggerProvider(resource=resource)
    logger_provider.add_log_record_processor(BatchLogRecordProcessor(OTLPLogExporter()))
    set_logger_provider(logger_provider)

    def shutdown() -> None:
        tracer_provider.shutdown()
        meter_provider.shutdown()
        logger_provider.shutdown()

    return shutdown
```

- Call it once, from the entry point, before the code that creates spans runs. A library never calls it. Tracers
  and meters obtained earlier are proxies and start working once the providers are set.
- The exporters take their endpoint, headers, TLS files, and timeout from the `OTEL_EXPORTER_OTLP_*` variables. Keep
  them out of code, so the same build runs in every environment and no credential is committed.
- These imports are the gRPC exporters. The HTTP ones live in `opentelemetry.exporter.otlp.proto.http.*` with the same
  class names. When an HTTP exporter is given `endpoint=` in code, the value must be the full signal URL, such as
  `http://otel-collector:4318/v1/traces`; the environment variable takes the base URL and appends the path.
- `Resource.create` merges `OTEL_RESOURCE_ATTRIBUTES` and `OTEL_SERVICE_NAME`. Always set `service.name`, and set
  `service.version` and `deployment.environment.name` where they are known.
- `ParentBasedTraceIdRatio` honors the caller's sampling decision and samples new traces at the ratio. A sampler
  that ignores the parent breaks traces into fragments. Tail sampling belongs to the Collector.
- `BatchSpanProcessor` and `BatchLogRecordProcessor` export in a background thread and drop data when their queue is
  full. `SimpleSpanProcessor` exports inline on the request path and is for tests only.
- The logs module paths have changed more than once. `opentelemetry.sdk.logs`, `opentelemetry.sdk.logs.export`, and
  the `log_exporter` modules are the current ones, not the underscore-prefixed `_logs` and `_log_exporter`.
- A YAML configuration file selected with `OTEL_CONFIG_FILE` can replace this function. That support is
  experimental; if you use it, confirm the effective resource and exporters from telemetry the process emits, not
  from the file.

Using the providers:

```python
from opentelemetry import metrics, trace
from opentelemetry.logs import LogRecord, get_logger
from opentelemetry.semconv.attributes.error_attributes import ERROR_TYPE
from opentelemetry.trace import StatusCode

tracer = trace.get_tracer("orders")
meter = metrics.get_meter("orders")
events = get_logger("orders")
orders_processed = meter.create_counter("orders.processed", unit="{order}")


def process_order(order_id: str, channel: str) -> None:
    with tracer.start_as_current_span("process_order", record_exception=False, set_status_on_exception=False) as span:
        span.set_attribute("order.id", order_id)  # high cardinality: spans and logs only
        try:
            charge(order_id)
        except Exception as exc:
            span.set_status(StatusCode.ERROR, type(exc).__name__)
            span.set_attribute(ERROR_TYPE, type(exc).__qualname__)
            orders_processed.add(1, {"order.channel": channel, "outcome": "failed"})
            raise
        orders_processed.add(1, {"order.channel": channel, "outcome": "ok"})
        events.emit(LogRecord(event_name="order.processed", attributes={"order.channel": channel}))


def charge(order_id: str) -> None:
    if order_id == "bad":
        raise ValueError("card declined for 4111-1111-1111-1111")
```

## Standard-library logging

Run `uv add opentelemetry-instrumentation-logging`, then attach its handler to the root logger. The handler that
older examples import from `opentelemetry.sdk` no longer exists.

```python
import logging

from opentelemetry.instrumentation.logging.handler import LoggingHandler
from opentelemetry.sdk.logs import LoggerProvider


def bridge_stdlib_logging(logger_provider: LoggerProvider) -> None:
    """Send stdlib log records to OpenTelemetry with the active trace and span IDs."""
    logging.getLogger().addHandler(LoggingHandler(level=logging.INFO, logger_provider=logger_provider))
```

- Each record is exported with the trace and span IDs of the span that was current when it was logged.
- Log with lazy `%s` arguments, not f-strings, so the message template stays stable.
- `LoggingInstrumentor().instrument()` from the same package installs this handler and can also add
  `otelTraceID` and `otelSpanID` to the console format, for logs collected from stdout.
- Use one path per record. Exporting through the handler and also collecting the same lines from stdout duplicates
  them.

## Web frameworks and workers

- Instrument a framework once. FastAPI can emit OpenTelemetry itself through its `telemetry` argument; when that
  is on, do not also install `opentelemetry-instrumentation-fastapi`, and the reverse. Confirm with one request that
  exactly one `SERVER` span appears.
- Tie setup and shutdown to the application lifespan:

  ```python
  from collections.abc import AsyncGenerator
  from contextlib import asynccontextmanager

  from telemetry import configure_telemetry


  @asynccontextmanager
  async def lifespan(app: object) -> AsyncGenerator[None]:
      shutdown = configure_telemetry("orders")
      try:
          yield
      finally:
          shutdown()
  ```

- **Forking servers.** Background export threads and gRPC channels do not survive `fork`. Initialize in each worker,
  after the fork, never in the parent before it. With the launcher's packages under Gunicorn, in `gunicorn.conf.py`:

  ```python
  from opentelemetry.instrumentation.auto_instrumentation import initialize


  def post_fork(server: object, worker: object) -> None:
      """Start telemetry in each worker; threads and connections do not survive a fork."""
      initialize()
  ```

  With programmatic setup, call `configure_telemetry` from the same hook. When the application imports FastAPI, call
  the initializer before that import.
- Each worker is a separate metrics writer. Export OTLP push, and do not use a Prometheus scrape reader with forking
  workers.

## Shutdown

- Call `shutdown()` on every provider at exit. It flushes the batch processors; without it the last batch of a
  short-lived process is lost.
- A script, job, or CLI command has no lifespan hook. Wrap the work in `try` and `finally`, or register the returned
  function with `atexit`.
- `force_flush()` flushes without shutting down. Use it at the end of a job step.
- Shutdown waits for the exporter. Keep exporter timeouts short enough that a dead Collector cannot hold the process
  past its termination grace period.

## Tests

Assert on telemetry with the in-memory exporters and a provider built for the test. Do not set the global provider
in a test; it can be set only once per process.

```python
import pytest
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import StatusCode


@pytest.fixture
def spans() -> tuple[TracerProvider, InMemorySpanExporter]:
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    return provider, exporter


def test_failed_charge_marks_the_span(spans: tuple[TracerProvider, InMemorySpanExporter]) -> None:
    provider, exporter = spans
    tracer = provider.get_tracer("test")

    with pytest.raises(ValueError), tracer.start_as_current_span("charge", record_exception=False) as span:
        span.set_attribute("error.type", "ValueError")
        raise ValueError("declined")

    (finished,) = exporter.get_finished_spans()
    assert finished.status.status_code is StatusCode.ERROR
    assert finished.attributes["error.type"] == "ValueError"
    assert not finished.events
```

- Metrics: `InMemoryMetricReader` from `opentelemetry.sdk.metrics.export`, passed in `metric_readers`, then
  `reader.get_metrics_data()`.
- Logs: `InMemoryLogRecordExporter` with `SimpleLogRecordProcessor` from `opentelemetry.sdk.logs.export`.
- Pass the tracer or provider into the code under test, or have it call `trace.get_tracer` at call time, so the test
  provider is the one used.

## When nothing arrives

1. Set `OTEL_TRACES_EXPORTER=console` and confirm spans are created at all.
2. Check the protocol and port pair: `grpc` with 4317, `http/protobuf` with 4318.
3. Read the process's own log for exporter errors; the SDK logs export failures through `logging`.
4. For gRPC, set `GRPC_VERBOSITY=debug` and `GRPC_TRACE=http,call_error,connectivity_state`.
5. Then follow the Collector checks in the `opentelemetry-collector` skill.
