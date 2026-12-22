# Claude Code telemetry

Claude Code can export its own usage metrics, events, and traces over OTLP. The reference is
<https://code.claude.com/docs/en/monitoring-usage>; variable names and defaults change, so read it before relying on
any of them.

## Enable

```bash
export CLAUDE_CODE_ENABLE_TELEMETRY=1
export OTEL_METRICS_EXPORTER=otlp          # console, otlp, prometheus, or none
export OTEL_LOGS_EXPORTER=otlp             # console, otlp, or none; events travel as logs
export OTEL_EXPORTER_OTLP_PROTOCOL=grpc    # grpc, http/json, or http/protobuf
export OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4317
```

- Nothing is exported until `CLAUDE_CODE_ENABLE_TELEMETRY=1` and at least one exporter are set.
- Traces are a beta feature and need two more variables: `CLAUDE_CODE_ENHANCED_TELEMETRY_BETA=1` and
  `OTEL_TRACES_EXPORTER=otlp`.
- Metrics export every 60 seconds and logs every 5 seconds by default (`OTEL_METRIC_EXPORT_INTERVAL` and
  `OTEL_LOGS_EXPORT_INTERVAL`, in milliseconds). Shorten them only while testing.
- Metric temporality is delta by default. Set `OTEL_EXPORTER_OTLP_METRICS_TEMPORALITY_PREFERENCE=cumulative` for a
  backend that needs cumulative data, instead of converting in the Collector.
- Authenticate with `OTEL_EXPORTER_OTLP_HEADERS`, taken from a secret. For tokens that expire, the `otelHeadersHelper`
  setting names a script that prints headers. It applies to the HTTP protocols only, and when the script fails
  nothing is exported until it works again.

## Where the settings live

- For an organization, set the variables in the `env` object of the managed settings file. Endpoint variables set
  there replace conflicting ones a developer sets. Set the exporter selectors (`OTEL_METRICS_EXPORTER` and the like)
  there too, or a developer can still switch a signal off.
- A repository's `.claude/settings.json` or `.claude/settings.local.json` cannot enable export, choose its
  destination, or turn on content capture. Claude Code ignores the exporter variables there.
- `OTEL_*` variables are not passed to the subprocesses Claude Code starts, such as shell commands, hooks, and MCP
  servers. An application run from a Claude Code session needs its own telemetry configuration.

## Content and privacy

Content is off by default. Each of these turns on a distinct category, and each sends user or repository data to the
telemetry backend:

| Variable | Adds |
| -------- | ---- |
| `OTEL_LOG_USER_PROMPTS` | prompt text |
| `OTEL_LOG_ASSISTANT_RESPONSES` | response text; when unset it follows `OTEL_LOG_USER_PROMPTS` |
| `OTEL_LOG_TOOL_DETAILS` | tool parameters: shell commands, MCP server and tool names, skill names, tool input |
| `OTEL_LOG_TOOL_CONTENT` | tool output content on spans; requires tracing |
| `OTEL_LOG_RAW_API_BODIES` | full API request and response bodies, which can hold the whole conversation |

Leave all of them unset unless the user has decided otherwise, and treat any of them as a data-handling decision:
who can read the backend, how long it retains data, and whether secrets can appear in prompts or tool output.

## Cardinality

These control which attributes metrics carry:

| Variable | Default |
| -------- | ------- |
| `OTEL_METRICS_INCLUDE_SESSION_ID` | `true` |
| `OTEL_METRICS_INCLUDE_ACCOUNT_UUID` | `true` |
| `OTEL_METRICS_INCLUDE_VERSION` | `false` |
| `OTEL_METRICS_INCLUDE_ENTRYPOINT` | `false` |

The session ID creates a new series per session. Set `OTEL_METRICS_INCLUDE_SESSION_ID=false` for a metrics backend
that bills or degrades by series count, and keep per-session detail in events.

## What arrives

- **Metrics:** `claude_code.session.count`, `claude_code.token.usage` (attribute `type` is `input`, `output`,
  `cacheRead`, or `cacheCreation`), `claude_code.cost.usage` (USD), `claude_code.lines_of_code.count`,
  `claude_code.commit.count`, `claude_code.pull_request.count`, `claude_code.code_edit_tool.decision`, and
  `claude_code.active_time.total` (seconds).
- **Events (as log records):** `claude_code.user_prompt`, `claude_code.api_request`, `claude_code.api_error`,
  `claude_code.tool_result`, and `claude_code.tool_decision`. The `prompt.id` attribute ties together the events of
  one prompt.
- These names are Claude Code's own, not the OpenTelemetry GenAI conventions. Do not join them to `gen_ai.*` data by
  name; map them explicitly if one dashboard must show both.

## Verify and debug

1. Set `OTEL_METRICS_EXPORTER=console` and a short export interval, start a session, and look for
   `claude_code.session.count`.
2. Switch to `otlp` and confirm the Collector's `otelcol_receiver_accepted_metric_points` rises.
3. If nothing arrives, run `claude --debug-file <path>` and search the file for `[3P telemetry]`.
4. Check the protocol and port pair, and that the endpoint is reachable from where Claude Code runs.

## Collector side

Receive on the ordinary OTLP receiver. Keep the listener on loopback for a single machine, and require TLS and
authentication for a shared gateway. Redact prompt and tool content in the Collector as well when any content
variable is on. Pipeline and redaction configuration is in the `opentelemetry-collector` skill.
