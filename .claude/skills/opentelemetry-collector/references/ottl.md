# OTTL: transform and filter rules

OTTL runs in the `transform` and `filter` processors, in `tail_sampling` (`ottl_condition`), and in the `routing`,
`count`, and `signal_to_metrics` connectors. The function list is the `ottlfuncs` README under `pkg/ottl` in the
contrib repository; check it for the installed release before using a function.

## Shape

Write a flat list of statements and prefix every path with its context. The processor infers the context.

```yaml
processors:
  filter/noise:
    error_mode: ignore
    trace_conditions:   # a span that matches any condition is dropped
      - IsMatch(span.attributes["url.path"], "^/(health|ready|live)$$")
    metric_conditions:
      - metric.name == "noisy.metric"
    log_conditions:
      - log.severity_number < SEVERITY_NUMBER_INFO

  transform/normalize:
    error_mode: ignore
    trace_statements:
      - set(span.attributes["http.request.method"], span.attributes["http_method"])
        where span.attributes["http.request.method"] == nil and span.attributes["http_method"] != nil
      - delete_key(span.attributes, "http_method")
      - replace_pattern(span.attributes["url.full"], "(token|apikey)=[^&]+", "$$1=REDACTED")
    log_statements:
      - merge_maps(log.attributes, ParseJSON(log.body), "upsert")
        where IsString(log.body) and IsMatch(log.body, "^\\{")
      - set(log.attributes["status"], Int(log.attributes["status"])) where log.attributes["status"] != nil
```

- Contexts: traces `resource`, `scope`, `span`, `spanevent`; metrics `resource`, `scope`, `metric`, `datapoint`;
  logs `resource`, `scope`, `log`. A path from another signal fails validation.
- A filter condition describes what to **drop**. The older `traces: {span: [...]}` layout with unprefixed paths
  still loads; write the `<signal>_conditions` form.

## Language rules that cause bugs

- **Editors are lowercase, Converters are uppercase.** `set`, `delete_key`, `keep_keys`, `replace_pattern`,
  `merge_maps`, `truncate_all`, and `limit` change data and start a statement. `Int`, `String`, `Concat`, `IsMatch`,
  `ParseJSON`, `Substring`, and `SHA256` return values and nest as arguments.
- **A missing key is `nil`,** and an ordering comparison with `nil` is false: `attributes["x"] >= 500` silently
  never matches when `x` is absent.
- **Types do not coerce.** `"200" == 200` is false with no error, so a rule written for a string never matches the
  integer an SDK emits. Convert with `Int()`, `String()`, or `Double()`. Mixing integers and floats in arithmetic is
  an error.
- **`IsMatch` is false for `nil`,** so `not IsMatch(attributes["x"], ...)` is true for every record that lacks `x`.
- **Most converters raise an error on `nil` or the wrong type.** `ParseJSON`, `ExtractPatterns`, and `Substring`
  need a string. Guard with `IsString(...)` or a `nil` check. A log body can be a string or a map.
- **Regular expressions use Go `regexp` syntax,** unanchored unless you write `^` and `$`. Inside a double-quoted
  OTTL string a backslash is doubled: `"\\d+"`.
- **Escape `$` as `$$` in the configuration file,** for an end anchor and for a capture group (`$$1`). The Collector
  reads `${1}` as an environment variable and refuses the file.
- **List arguments are list literals:** `keep_keys(span.attributes, ["a", "b"])` and `Concat([a, b], " ")`.
- **`ExtractPatterns` needs named groups** and returns a map:
  `ExtractPatterns(log.body, "level=(?P<level>\\w+)")["level"]`.
- **Enums are bare names** (`STATUS_CODE_ERROR`, `SPAN_KIND_SERVER`). A duration is
  `Milliseconds(span.end_time - span.start_time)`.
- **No environment function and no conditional expression.** Let the Collector substitute a value,
  `set(resource.attributes["deployment.environment.name"], "${env:DEPLOY_ENV}")`, and write one statement per case,
  each with its own `where`.
- These do not exist: `env()`, a value-returning `Truncate()` (use `Substring(value, 0, n)` or `truncate_all`),
  and a function call inside a replacement string.

## Error mode

`ignore` logs the error and continues with the next statement, `silent` does the same without logging, and
`propagate` returns the error so the whole payload is dropped. Set `error_mode` explicitly wherever OTTL runs, and
use `propagate` only while developing a rule. `ignore` hides a rule that never runs, so confirm the effect on real
data.

## Writes that corrupt data

- Changing `trace_id`, `span_id`, or `parent_span_id` parses, and orphans spans and their logs.
- Renaming a metric or deleting a datapoint attribute changes metric identity; series that become identical collide.
- Writing to `resource` or `scope` from a span, datapoint, or log value is last-writer-wins for every record that
  shares the resource.

## Performance and debugging

- Filter before transforming, and add a `where` clause so an expensive `replace_pattern` runs only where it can
  match.
- `service.telemetry.logs.level: debug` logs the record before and after each statement and whether each condition
  matched. It prints attribute values; use it briefly and never where real user data flows.
- No warning and no change means the condition did not match, usually a `nil` or a type mismatch.
