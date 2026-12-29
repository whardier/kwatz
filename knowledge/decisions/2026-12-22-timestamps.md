---
type: Decision
title: Timestamps. UTC throughout, RFC 9557 text, and a time zone offered on queries
description: >-
  Every timestamp Kwatz holds, stores, and indexes is in UTC, text uses the RFC 9557 format, and a range query may name
  a time zone to get its results back in that zone.
x-adr-status: adopted
tags: [python, timestamps, storage, interchange]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-23T19:53:12Z" }
---

# Timestamps. UTC throughout, RFC 9557 text, and a time zone offered on queries

## Context

**Derivation.** Origin: the project owner's own statements. On 2026-12-22 they asked for the zoned timestamp of the
Whenever library, its RFC, and parsers that understand the format (00:54 UTC), and then chose UTC for storage and
indexes with conversion on output (20:35 and 21:01 UTC). Those were two records. On 2026-12-23 they asked for one, and
simplified it: "all timestamps simply need to be UTC", and a query offers a time zone on a range request and gets
"zoned and offset timestamps via RFC 9557" back. The Whenever type is carried over from the two earlier records; the
owner did not restate it. Sources: the Claude Code sessions of 2026-12-22 and 2026-12-23; RFC 9557; Whenever's
documentation; `.planning/REQUIREMENTS.md` (`TIME-02`, `CONF-04`, `QRY-05`, `API-02`).

Kwatz mirrors sources that report times in several forms: instants, offsets, and values with no offset at all. One
rule inside the system keeps ordering and range queries simple. A reader of a query still wants local time.

## Decision

1. **UTC inside.** Every timestamp that Kwatz holds in code, stores, or indexes is in UTC.
2. **The type.** A timestamp in project code is a `ZonedDateTime` from the
   [Whenever](https://whenever.readthedocs.io) library (`whenever` on PyPI), in the UTC zone.
3. **The text format.** A timestamp written anywhere as text uses the format of
   [RFC 9557](https://www.rfc-editor.org/rfc/rfc9557), "Date and Time on the Internet: Timestamps with Additional
   Information", which adds a bracketed time zone name to RFC 3339. A stored value reads:

   ```text
   2026-12-22T18:30:15.123+00:00[UTC]
   ```

4. **Parsers.** Every parser in the project that reads a timestamp understands this format, bracketed time zone
   included.
5. **Values from a source.** A value with an offset is converted to UTC. The original offset is not kept in a
   normalized record and remains only in the raw payload. A value with no offset is read in a configured default time
   zone, and then converted.
6. **Queries.** A range request may name a time zone. The results then carry their timestamps converted to that zone,
   in the RFC 9557 format with the offset and the zone name:

   ```text
   2026-12-22T09:30:15.123-09:00[America/Anchorage]
   ```

   Without a time zone the results are in UTC. This holds for every query interface: the HTTP API, the MCP tools, and
   the CLI read commands.

## Observed behavior

Checked on 2026-12-22 by running Whenever 0.11.1 on Python 3.14. Whenever's own documentation describes the format as
"an ISO 8601 string with a bracketed time zone ID"; that it conforms to RFC 9557 in every detail was not checked.

- `ZonedDateTime.format_iso()` writes the format and `ZonedDateTime.parse_iso()` reads it.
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

- **Keeping each source's zone or offset** in normalized records. Not chosen by the project owner.
- **A plain UTC instant in place of `ZonedDateTime`.** Considered on 2026-12-22 and not taken.
- **Standard-library `datetime` values,** and RFC 3339 strings with an offset and no zone name. Excluded by the choice
  of Whenever and RFC 9557.

## Consequences

- A reader of a normalized record cannot tell what local time the author saw without the raw payload.
- A source value with no offset is stored with an inferred time, and should be marked as inferred.
- Whether a range bound that carries no offset is read in the time zone the request names is not decided.
- JSON Schema's `date-time` format means RFC 3339, so a schema or MCP tool definition cannot use it for these values
  unchanged. How schemas describe the format is not decided.
- Anything that parses project output with a general-purpose date parser has to be checked against the bracketed
  suffix. Many reject it.
- Whenever has no entry in the [version targets](../standards/version-targets.md). It is below 1.0, so its minor is
  the breaking unit; a target should be set before it is pinned.
- The `python-timestamps` skill teaches zoned values without the UTC rule. It follows this record at the next skill
  sync.
