---
name: python-timestamps
description: >
  Load when creating, parsing, storing, comparing, or formatting a timestamp, date-time, or time zone, or when code
  reaches for the standard-library datetime module. Covers UTC Whenever ZonedDateTime values, RFC 9557 text, query
  time zones, and an injected clock. Not for Ruff's datetime rules (python-code-style) or test fixtures
  (python-testing).
sources:
  - path: .reference/local/.agents/skills/python-timestamps
    date: 2026-12-22
  - path: .reference/local/.agents/skills/python-timestamps
    date: 2026-12-29
---

# Python timestamps

Targets Python 3.14. Whenever (`whenever` on PyPI) has no version target: the forms below were run on 0.11.1 on
2026-12-29, so check the documentation for the installed version. The decision is
`knowledge/decisions/2026-12-22-timestamps.md`.

## Rules

- **UTC inside.** A timestamp that is held in code, stored, or indexed is a `whenever.ZonedDateTime` in the `"UTC"`
  zone. Do not use standard-library `datetime` (aware or naive), `OffsetDateTime`, or `Instant` as the stored or
  exchanged type.
- **Convert where a value comes in.** A source value with an offset or zone is converted to UTC; its original offset
  is not kept in a normalized record and remains only in the raw payload. A value with no offset is read in a
  configured default zone, then converted; mark it as inferred.
- **A query may name a zone.** A range request (HTTP API, MCP tool, or CLI read command) may name a time zone, and
  its results are then converted with `to_tz(zone)` on the way out. Without one they stay UTC. Whether a range bound
  with no offset is read in that zone is not decided: ask.
- Text is what `format_iso()` writes, the RFC 9557 form. Every reader the project writes must accept it.

  ```text
  2026-12-22T18:30:15.123+00:00[UTC]           # stored, and query output with no zone
  2026-12-22T09:30:15.123-09:00[America/Anchorage]   # query output in a named zone
  ```

- Take the current time as a parameter. Code that calls `ZonedDateTime.now()` itself cannot be tested without
  patching.
- Convert to a standard-library `datetime` only in the adapter that calls a library requiring one
  (`value.to_stdlib()`), and convert back at once (`Instant(aware_datetime).to_tz("UTC")`).

## The calls

```python
from collections.abc import Callable

from whenever import Instant, PlainDateTime, ZonedDateTime

type Clock = Callable[[], ZonedDateTime]


def utc_now() -> ZonedDateTime:
    return ZonedDateTime.now("UTC")


def parse_source(value: str, default_tz: str) -> tuple[ZonedDateTime, bool]:
    """Return the UTC value and whether the zone was inferred."""
    if "[" in value:  # first: Instant.parse_iso ignores the bracket
        return ZonedDateTime.parse_iso(value, disambiguation="compatible").to_tz("UTC"), False
    try:
        return Instant.parse_iso(value).to_tz("UTC"), False  # has an offset or Z
    except ValueError:
        local = PlainDateTime.parse_iso(value)  # no offset
    return local.assume_tz(default_tz, disambiguation="compatible").to_tz("UTC"), True


stamp = ZonedDateTime.parse_iso("2026-12-22T18:30:15.123+00:00[UTC]")  # project output
stamp.to_tz("America/Anchorage")  # query output; == stamp, since comparison uses the instant
stamp.add(hours=36)
Instant.from_timestamp(1_797_964_215).to_tz("UTC")
```

## What goes wrong

- **Parsers differ.** `ZonedDateTime.parse_iso()` rejects a string with no bracketed zone, and an offset that
  disagrees with the zone. `Instant.parse_iso()` accepts an offset with no bracket, but also accepts a disagreeing
  bracket and silently drops it. So project output is read with `ZonedDateTime.parse_iso()` only.
- **Errors are `ValueError`s,** including a bad string, an unknown zone (`TimeZoneNotFoundError`), and a UTC result
  out of range. Catch them where source data or a client's zone name comes in and raise the domain error;
  `python-error-handling` has the pattern.
- **`datetime.fromisoformat()` rejects the bracketed suffix.** So do many general-purpose date parsers. Never make
  one the reader of project output.
- **Text order is time order only for UTC.** `format_iso()` strings of UTC values, written with its default
  arguments, sort by time in code point (byte) order, so a store may order and range-filter them as text; write
  range bounds the same way. Strings with a `Z`, other offsets, or zone-converted output do not sort.
- **JSON Schema's `date-time` means RFC 3339,** which has no bracketed zone. Do not declare these fields as
  `date-time`; how schemas describe them is not decided.
- **A local time can be skipped or repeated** at a daylight-saving change. Building from wall-clock fields without
  `disambiguation=` then emits `ImplicitDisambiguationWarning`, which the test configuration turns into an error.
  Pass `"raise"`, `"earlier"`, `"later"`, or `"compatible"`. No decision says which a source value gets;
  `"compatible"` above is the library's default behavior.
- **Stale names.** `tz_id`, not `.tz`. `to_stdlib()`, not `py_datetime()`. `Instant.from_timestamp(...).to_tz(...)`,
  not `ZonedDateTime.from_timestamp(...)`.
- **Pydantic 2** accepts `ZonedDateTime` as a field type, parses with `parse_iso()`, and serializes with
  `format_iso()`. It does not force UTC: call `to_tz("UTC")` on input. In a union, put `ZonedDateTime` before
  `Instant`, or the zone name is discarded.
- **Sub-second digits** are written only as far as they are non-zero, down to nanoseconds. Do not parse the string
  by position.

## In tests

Pass a fixed clock: `lambda: ZonedDateTime.parse_iso("2026-01-01T00:00:00+00:00[UTC]")`. For code that cannot take
one, `whenever.patch_current_time(instant, keep_ticking=False)` is a context manager that fixes `now()` for Whenever
types, and its handle has `shift(hours=2)`. It does not affect the standard library's clock.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-error-handling` (`.claude/skills/python-error-handling/`): load when turning a parse failure into a domain
  error at a boundary.
- `python-configuration` (`.claude/skills/python-configuration/`): load when adding the default time zone setting.
- `python-testing` (`.claude/skills/python-testing/`): load when writing the fixtures and fakes around a clock.
- `python-code-style` (`.claude/skills/python-code-style/`): load when a `DTZ` lint rule fires or needs configuring.
- `python-architecture-patterns` (`.claude/skills/python-architecture-patterns/`): load when a timestamp is a field of
  a domain model or crosses a port.
