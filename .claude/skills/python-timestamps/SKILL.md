---
name: python-timestamps
description: >
  Load when creating, parsing, storing, comparing, or formatting a timestamp, date-time, or time zone, or when code
  reaches for the standard-library datetime module. Covers Whenever ZonedDateTime values, the RFC 9557 text format,
  and an injected clock. Not for Ruff's datetime rules (python-code-style) or test fixtures (python-testing).
sources:
  - path: .reference/local/.agents/skills/python-timestamps
    date: 2026-12-22
---

# Python timestamps

Targets Python 3.14. Whenever (`whenever` on PyPI) has no version target: the forms below were run on the current
release on 2026-12-22, so check the documentation for the installed version. The decision is
`knowledge/decisions/2026-12-22-timestamps.md`.

## Rules

- A timestamp in project code is a `whenever.ZonedDateTime`. Do not use standard-library `datetime` for a timestamp,
  timezone-aware or not, and do not use `OffsetDateTime` or `Instant` as the stored or exchanged type: both drop the
  zone name.
- Written as text, a timestamp is what `format_iso()` produces: an offset and a bracketed IANA zone name, the
  RFC 9557 form. Every reader the project writes must accept it.

  ```text
  2026-12-22T09:30:15.123-09:00[America/Anchorage]
  ```

- Take the current time as a parameter. Code that calls `ZonedDateTime.now()` itself cannot be tested without
  patching.
- Convert to a standard-library `datetime` only in the adapter that calls a library requiring one
  (`value.to_stdlib()`), and convert back at once (`Instant(aware_datetime).to_tz(zone)`).

## The calls

```python
from collections.abc import Callable

from whenever import Instant, ZonedDateTime

type Clock = Callable[[], ZonedDateTime]


def utc_now() -> ZonedDateTime:
    return ZonedDateTime.now("UTC")


def is_expired(expires_at: ZonedDateTime, now: Clock = utc_now) -> bool:
    return now() >= expires_at


stamp = ZonedDateTime.parse_iso("2026-12-22T09:30:15.123-09:00[America/Anchorage]")
stamp.format_iso()  # the same string back
stamp.tz_id  # "America/Anchorage"
stamp.to_tz("Europe/Berlin") == stamp  # True: equality and ordering use the instant
stamp.add(hours=36)
stamp.to_instant()  # Instant("2026-12-22 18:30:15.123Z")
Instant.from_timestamp(1_797_964_215).to_tz("UTC")
```

## What goes wrong

- **`parse_iso()` is strict.** It raises `ValueError` for an offset with no bracketed zone
  (`2026-12-22T09:30:15-09:00`), for an offset that disagrees with the zone, and for a naive string. Catch it at the
  boundary and raise the domain error; `python-error-handling` has the pattern. What to do with outside input that
  carries no zone name is not decided: ask, do not guess a zone.
- **`datetime.fromisoformat()` rejects the bracketed suffix.** So do many general-purpose date parsers. Never make
  one the reader of project output.
- **The strings do not sort by time,** because offsets differ. Sort and compare the values, not the text. If a store
  can only order text, that is a design question to raise, not a reason to drop the zone.
- **JSON Schema's `date-time` means RFC 3339,** which has no bracketed zone. Do not declare these fields as
  `date-time`; how schemas describe them is not decided.
- **A local time can be skipped or repeated** at a daylight-saving change. Building a `ZonedDateTime` from wall-clock
  fields then emits `ImplicitDisambiguationWarning`, which the test configuration turns into an error. Pass
  `disambiguation="raise"`, `"earlier"`, `"later"`, or `"compatible"` when the fields come from outside.
- **Stale names.** `tz_id`, not `.tz`. `to_stdlib()`, not `py_datetime()`. `Instant.from_timestamp(...).to_tz(...)`,
  not `ZonedDateTime.from_timestamp(...)`.
- **Pydantic 2** accepts `ZonedDateTime` as a field type, validates strings with `parse_iso()`, and serializes with
  `format_iso()`. In a union, put `ZonedDateTime` before `Instant`, or the zone name is discarded.
- **Sub-second digits** are written only as far as they are non-zero, down to nanoseconds. Do not parse the string
  by position.

## In tests

Pass a fixed clock: `is_expired(deadline, now=lambda: ZonedDateTime.parse_iso("2026-01-01T00:00:00+00:00[UTC]"))`.
For code that cannot take one, `whenever.patch_current_time(instant, keep_ticking=False)` is a context manager that
fixes `now()` for Whenever types, and its handle has `shift(hours=2)`. It does not affect the standard library's
clock.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-error-handling` (`.claude/skills/python-error-handling/`): load when turning a parse failure into a domain
  error at a boundary.
- `python-testing` (`.claude/skills/python-testing/`): load when writing the fixtures and fakes around a clock.
- `python-code-style` (`.claude/skills/python-code-style/`): load when a `DTZ` lint rule fires or needs configuring.
- `python-architecture-patterns` (`.claude/skills/python-architecture-patterns/`): load when a timestamp is a field of
  a domain model or crosses a port.
