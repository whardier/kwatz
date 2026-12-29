---
name: python-timestamps
description: >
  Load when creating, parsing, storing, comparing, or formatting a timestamp, date-time, or time zone in Python.
  Covers the house preference: UTC Whenever ZonedDateTime values written as RFC 9557 strings. Not for lint settings
  (python-code-style).
---

# Python timestamps (house preference)

The decision is `knowledge/decisions/2026-12-22-timestamps.md`. This file does not restate it; it holds what code
needs to follow it.

- A timestamp held in code, stored, or indexed is a `whenever.ZonedDateTime` in the `"UTC"` zone. Standard-library
  `datetime` values are not used for timestamps, aware or naive.
- A source value with an offset is converted to UTC; its offset stays only in the raw payload. A value with no offset
  is read in a configured default zone, converted, and marked as inferred.
- A range query may name a time zone; its results are converted with `to_tz(zone)` on the way out. Without one they
  stay UTC. Whether a range bound with no offset is read in that zone is not decided.
- Text is what `ZonedDateTime.format_iso()` writes: an offset and a bracketed zone name,
  `2026-12-22T18:30:15.123+00:00[UTC]`. Project output is read with `ZonedDateTime.parse_iso()`, never with
  `datetime.fromisoformat()`, which rejects it.
- `Instant.parse_iso()` silently drops a bracketed zone, even one that disagrees with the offset, so a source string
  with a bracket goes to `ZonedDateTime.parse_iso()` first.
- UTC `format_iso()` strings, written with its default arguments, sort by time. Zone-converted strings do not.
- Code that needs the current time takes a clock as a parameter, so tests pass a fixed one.
- Convert to a standard-library `datetime` only at the call into a library that requires one.
- Ruff's `DTZ` rules flag naive standard-library datetimes. A hit usually means the code should have used Whenever.
