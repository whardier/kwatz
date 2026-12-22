---
type: Decision
title: Timestamps in storage. UTC, with no original offset kept
description: Stored timestamps are in UTC and normalized records do not keep the original offset. A configured zone is used only for a value with no offset, and an API may convert to a named zone on output.
status: draft
x-adr-status: draft
tags: [timestamps, storage]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T21:13:40Z" }
---

# Timestamps in storage. UTC, with no original offset kept

## Builds on

This record adds to [Timestamps](2026-12-22-timestamps.md) and changes nothing in it. That record's type and text
format still apply; this one fixes the zone of a stored value to UTC.

## Context

`.planning/PROJECT.md` lists this under Key Decisions. It was stated by the project owner while the project was being defined on 2026-12-22. The project owner first leaned toward dropping the named-zone requirement, and then decided: "persist in UTC
without retaining original offsets and always conform indexing to UTC for range queries.. in the API timestamps
should have the option of being conformed to a properly supported timezone and handed off in the composite
timestamp format if possible."

The research noted that a value in UTC already satisfies the timestamps record, which accepts `+00:00[UTC]`.

## Decision

1. Timestamps are persisted in UTC.
2. Normalized records do not keep the source's original offset. It remains only in the raw payload.
3. Indexes are in UTC, for range queries.
4. A configured default time zone is used only to interpret a source value that carries no offset.
5. An API may return timestamps converted to a named time zone, in the RFC 9557 format.

## Alternatives considered

- **Dropping the `ZonedDateTime` type** for a plain UTC instant. Considered; this record does not do it.
- **Keeping each source's zone or offset** in normalized records. Not chosen by the project owner.

## Consequences

- A reader of a normalized record cannot tell what local time the author saw without the raw payload.
- A source value with no offset is stored with an inferred time, and should be marked as inferred.
