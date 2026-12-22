# GenAI spans, token metrics, and content capture

The GenAI semantic conventions have Development status and live in the
`open-telemetry/semantic-conventions-genai` repository. Names have changed between releases and will change again.
Read the release that the installed instrumentation implements before writing queries, dashboards, or manual spans,
and treat every name below as current, not permanent.

## Prefer an instrumentation package

Instrument a model client with its OpenTelemetry package when one exists, and write manual spans only for what it
does not cover. Packages exist for the OpenAI, Anthropic, and Google GenAI clients, LangChain, and the OpenAI Agents
SDK, under names that start with `opentelemetry-instrumentation-`. Search the package index for the exact name, and
note that all of them are pre-release.

- One owner per model call. A framework instrumentor and a client instrumentor together can each emit an inference
  span for the same request. Check a trace before enabling both.
- An instrumentor implements one convention release. Mixing packages that implement different releases gives
  attributes that do not line up.

## Spans

| Operation | Span name | Kind |
| --------- | --------- | ---- |
| Model inference | `{gen_ai.operation.name} {gen_ai.request.model}`, for example `chat <model>` | `CLIENT`; `INTERNAL` when the model runs in-process |
| Tool execution | `execute_tool {gen_ai.tool.name}` | `INTERNAL` |
| Agent invocation | `invoke_agent {gen_ai.agent.name}` | `INTERNAL` in-process; `CLIENT` for a remote agent |

- Required on inference spans: `gen_ai.operation.name` and `gen_ai.provider.name`. Add `error.type` when it failed.
- Set when known: `gen_ai.request.model`, `gen_ai.response.model`, `gen_ai.response.id`,
  `gen_ai.response.finish_reasons`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`,
  `gen_ai.conversation.id`, and `gen_ai.request.stream` (only when the request streams).
- Cached and reasoning tokens are subsets of the totals: `gen_ai.usage.cache_read.input_tokens`,
  `gen_ai.usage.cache_write.input_tokens`, and `gen_ai.usage.reasoning.output_tokens`. Never add them to the totals.
- Tool spans carry `gen_ai.tool.name` and `gen_ai.tool.call.id`. Agent spans carry `gen_ai.agent.name`.
- Stale names that current conventions do not define: `gen_ai.system` (now `gen_ai.provider.name`),
  `gen_ai.token.type`, `gen_ai.usage.cache_creation.input_tokens`, and the metric `gen_ai.client.token.usage`.
- Model names, response IDs, and conversation IDs are fine on spans. On metrics, keep only the model and operation.
- An unknown token count is not zero. Leave the span attribute unset when the provider did not report usage.
- Token attributes appear on inference spans and may also be rolled up on agent spans. Filter by
  `gen_ai.operation.name` before summing them, or totals are counted twice.

## Metrics

| Metric | Type | Use |
| ------ | ---- | --- |
| `gen_ai.client.inference.usage.input_tokens`, `...output_tokens` | counter, unit `{token}` | totals and cost |
| `gen_ai.client.inference.usage.cache_read.input_tokens`, `...cache_write.input_tokens`, `...reasoning.output_tokens` | counter | subsets of the totals |
| `gen_ai.client.inference.operation.input_tokens`, `...output_tokens` | histogram | distribution per call |
| `gen_ai.client.inference.duration`, `gen_ai.execute_tool.duration`, `gen_ai.invoke_agent.duration` | histogram, unit `s` | latency |

- The usage counters carry `gen_ai.token.modality`. Record only strictly positive amounts, and use `unknown` when
  the modality is not reported.
- The per-operation histograms are for percentiles, not totals. Record one value per call, including failed calls,
  and record `0` when no usage came back. Use the bucket boundaries 1, 4, 16, and so on by powers of four up to
  67108864.
- Sum the counters for spend. Do not derive totals from the histograms or from span attributes.

## Content capture

Prompts, completions, system instructions, and tool arguments and results are not captured by default, and that
default is the correct one. They hold user data, secrets pasted into prompts, and retrieved documents.

- Instrumentations that follow the conventions read `OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT`: `NO_CONTENT`
  (default), `SPAN_ONLY`, `EVENT_ONLY`, or `SPAN_AND_EVENT`. It governs `gen_ai.input.messages`,
  `gen_ai.output.messages`, `gen_ai.system_instructions`, `gen_ai.tool.call.arguments`, and
  `gen_ai.tool.call.result`. Confirm the variable and its values in the installed package's documentation.
- Turning capture on is a data-handling decision for the user, not an implementation detail. Ask first, record who
  can read the telemetry backend and how long it retains data, and never enable it by default in shared
  configuration.
- When content is captured, redact in the application before it is recorded, and again in the Collector.
- Manual spans follow the same rule: no prompt text, completion text, tool arguments, or retrieved documents in
  attributes unless capture was explicitly approved.

## Manual instrumentation

Use this only where no instrumentation package covers the call.

```python
from collections.abc import Iterator
from contextlib import contextmanager

from opentelemetry import metrics, trace
from opentelemetry.trace import Span, SpanKind, StatusCode

tracer = trace.get_tracer("assistant")
meter = metrics.get_meter("assistant")
TOKEN_BUCKETS = [4**n for n in range(14)]  # 1, 4, 16, ... 67108864
operation_tokens = {
    direction: meter.create_histogram(
        f"gen_ai.client.inference.operation.{direction}_tokens",
        unit="{token}",
        explicit_bucket_boundaries_advisory=TOKEN_BUCKETS,
    )
    for direction in ("input", "output")
}
usage_tokens = {
    direction: meter.create_counter(f"gen_ai.client.inference.usage.{direction}_tokens", unit="{token}")
    for direction in ("input", "output")
}


@contextmanager
def inference_span(provider: str, model: str, operation: str = "chat") -> Iterator[Span]:
    """Wrap one model call. Keep it open until a streamed response is fully consumed."""
    attributes = {
        "gen_ai.operation.name": operation,
        "gen_ai.provider.name": provider,
        "gen_ai.request.model": model,
    }
    with tracer.start_as_current_span(
        f"{operation} {model}",
        kind=SpanKind.CLIENT,
        attributes=attributes,
        record_exception=False,
        set_status_on_exception=False,
    ) as span:
        try:
            yield span
        except Exception as exc:
            span.set_status(StatusCode.ERROR, type(exc).__name__)
            span.set_attribute("error.type", type(exc).__qualname__)
            raise


def record_usage(span: Span, provider: str, model: str, input_tokens: int | None, output_tokens: int | None) -> None:
    """Call once per inference, after the response or stream is complete."""
    attributes = {
        "gen_ai.operation.name": "chat",
        "gen_ai.provider.name": provider,
        "gen_ai.request.model": model,
    }
    for direction, count in (("input", input_tokens), ("output", output_tokens)):
        operation_tokens[direction].record(count or 0, attributes)
        if count is None:
            continue  # unknown usage is not zero: leave the span attribute unset
        span.set_attribute(f"gen_ai.usage.{direction}_tokens", count)
        if count > 0:
            usage_tokens[direction].add(count, {**attributes, "gen_ai.token.modality": "unknown"})
```

Streaming:

```python
from collections.abc import AsyncIterator

from genai import inference_span, record_usage


async def stream_chat(provider: str, model: str, chunks: AsyncIterator[str]) -> AsyncIterator[str]:
    """Yield chunks while the inference span stays open, then record usage once."""
    with inference_span(provider, model) as span:
        span.set_attribute("gen_ai.request.stream", True)
        async for chunk in chunks:
            yield chunk
        record_usage(span, provider, model, input_tokens=None, output_tokens=None)
```

- Keep the span open until the stream is consumed or abandoned, so its duration covers the whole response and usage
  that arrives in the final chunk is recorded. The conventions do not yet specify streaming chunks; this is the
  conservative choice.
- A generator that is never fully consumed still leaves the `with` block when it is closed, and the span ends then.
- Wrap each tool call in an `execute_tool` span and each agent run in an `invoke_agent` span, started while the
  caller's span is current, so the trace shows the agent, its model calls, and its tools as one tree.
- Pass context explicitly across process boundaries, such as a subprocess or a remote tool server. Separate
  processes that do not propagate `traceparent` produce separate traces.

## Review checks

1. One inference span per model call, named by operation and model, with the provider set.
2. Token totals come from the usage counters. Cache and reasoning tokens are not added on top.
3. No prompt or completion content unless capture was approved, and it is off in defaults.
4. Metric attributes are limited to operation, provider, model, and modality. No user, session, or conversation ID.
5. Failed calls end their span with `error.type` set.
