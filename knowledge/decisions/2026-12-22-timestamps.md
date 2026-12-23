---
type: Decision
title: Timestamps. Zoned values in RFC 9557 format, using Whenever
description: >-
  Timestamps are Whenever ZonedDateTime values, written as RFC 9557 strings with a bracketed time zone, and every parser
  in the project must read that format.
x-adr-status: adopted
tags: [python, timestamps, data-format]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T00:55:21Z" }
---

# Timestamps. Zoned values in RFC 9557 format, using Whenever

## Context

**Derivation.** Origin: the project owner's own statement. On 2026-12-22 (00:54 UTC) they asked for a record with three
points: use the zoned timestamp from the Python Whenever project, relate it to the RFC for that format, and have every
parser understand the format. The agent added the alternatives. The record was agreed when it was written. Sources: the
Claude Code session of 2026-12-22; RFC 9557; Whenever's documentation.

The project ingests, stores, and retrieves material, so timestamps cross many boundaries: files, indexes, tool output,
and anything an MCP client reads. A timestamp that carries only a UTC offset loses the time zone it was recorded in,
and a naive one loses even the offset.

The user set this direction on 2026-12-22. The reason for choosing Whenever over the alternatives below was not
stated.

## Decision

1. **The type.** A timestamp in project code is a `ZonedDateTime` from the
   [Whenever](https://whenever.readthedocs.io) library (`whenever` on PyPI).
2. **The text format.** A timestamp written anywhere as text uses the format of
   [RFC 9557](https://www.rfc-editor.org/rfc/rfc9557), "Date and Time on the Internet: Timestamps with Additional
   Information". RFC 9557 updates RFC 3339 by adding a bracketed suffix, which here holds the IANA time zone name:

   ```text
   2026-12-22T09:30:15.123-09:00[America/Anchorage]
   ```

   This is what `ZonedDateTime.format_iso()` writes and `ZonedDateTime.parse_iso()` reads.
3. **Parsers.** Every parser in the project that reads a timestamp must understand this format, bracketed time zone
   included. That covers the project's own readers and any format, schema, or tool the project defines.

## Observed behavior

Checked on 2026-12-22 by running Whenever 0.11.1 on Python 3.14. Whenever's own documentation describes the format as
"an ISO 8601 string with a bracketed time zone ID"; that it conforms to RFC 9557 in every detail was not checked.

- `ZonedDateTime.parse_iso()` rejects a string with an offset and no bracketed zone
  (`2026-12-22T09:30:15-09:00`). An offset alone is not a zoned timestamp.
- It rejects an offset that disagrees with the zone (`-08:00[America/Anchorage]` in December), and a bracket that
  holds an offset instead of a zone name (`[-09:00]`).
- It accepts `Z[UTC]` and writes it back as `+00:00[UTC]`.
- It rejects the RFC's other suffix forms: the critical flag (`[!America/Anchorage]`) and extra tags such as
  `[u-ca=gregory]`.
- The standard library's `datetime.fromisoformat()` rejects the bracketed suffix. It cannot be the parser.
- Output keeps sub-second digits only as far as they are non-zero, down to nanoseconds.

## Alternatives considered

None were discussed. For the record, the forms this decision replaces or excludes:

- Standard-library `datetime` values, timezone-aware or not.
- RFC 3339 strings with an offset and no zone name.

## Consequences

- Code that reads timestamps from outside the project has to decide what to do with input that has no zone name.
  That rule is not decided.
- JSON Schema's `date-time` format means RFC 3339, so a schema or MCP tool definition cannot use it for these values
  unchanged. How schemas describe the format is not decided.
- Anything that parses project output with a general-purpose date parser has to be checked against the bracketed
  suffix. Many reject it.
- Sorting the strings as text does not sort them by time, because offsets differ. Whether stored values also carry an
  instant for ordering is not decided.
- Whenever has no entry in the [version targets](../standards/version-targets.md). It is below 1.0, so its minor is
  the breaking unit; a target should be set before it is pinned.
- Guidance that teaches standard-library datetimes for timestamps, including the active skills, has to change to
  match.
