---
name: python-timestamps
description: >
  Load when creating, parsing, storing, comparing, or formatting a timestamp, date-time, or time zone in Python.
  Covers the house preference: Whenever ZonedDateTime values written as RFC 9557 strings. Not for lint settings
  (python-code-style).
---

# Python timestamps (house preference)

The decision is `knowledge/decisions/2026-12-22-timestamps.md`. This file does not restate it; it holds what code
needs to follow it.

- A timestamp in project code is a `whenever.ZonedDateTime`. Standard-library `datetime` values are not used for
  timestamps, aware or naive.
- Text is what `ZonedDateTime.format_iso()` writes and `ZonedDateTime.parse_iso()` reads: an offset and a bracketed
  IANA zone name, `2026-12-22T09:30:15.123-09:00[America/Anchorage]`.
- Every reader the project writes accepts that format. `datetime.fromisoformat()` rejects it, so it is never the
  parser.
- `parse_iso()` rejects an offset with no bracketed zone. What to do with outside input that has no zone name is not
  decided: ask, do not guess a zone.
- The strings do not sort by time, because offsets differ. Sort and compare the values.
- Code that needs the current time takes a clock as a parameter, so tests pass a fixed one.
- Convert to a standard-library `datetime` only at the call into a library that requires one.
- Ruff's `DTZ` rules flag naive standard-library datetimes. A hit usually means the code should have used Whenever.
