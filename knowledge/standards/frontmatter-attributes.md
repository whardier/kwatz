---
type: Standard
title: Frontmatter attributes
description: >-
  The attributes the project adds to OKF frontmatter, in the x-adr and x-arc42 namespaces, with their values and the
  record that defines each.
tags: [standards, okf, decisions, architecture]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T19:39:18Z" }
---

# Frontmatter attributes

OKF defines the frontmatter fields every concept may carry, and asks that any other key start with `x-`. The
project adds its own attributes in two namespaces. The [ADR status](../decisions/2026-12-22-adr-status.md) decision
sets the rules.

| Namespace | Belongs on | For |
| --------- | ---------- | --- |
| `x-adr-*` | `type: Decision` files in `decisions/` | What an architecture decision record carries that OKF has no field for |
| `x-arc42-*` | `type: Architecture Chapter` files in `architecture/` | What an arc42 chapter carries that OKF has no field for |

## Registered attributes

| Attribute | On | Required | Values | Defined by |
| --------- | -- | -------- | ------ | ---------- |
| `x-adr-status` | Decision | Yes | `draft`, `provisional`, `adopted`, `divesting`, `deprecated` | [ADR status](../decisions/2026-12-22-adr-status.md) |

No `x-arc42-*` attribute is registered yet.

## Adding an attribute

1. Check that OKF has no field for it. `status`, `superseded_by`, `stale_after`, `tags`, `sources`, `generated`,
   and `verified` keep their OKF meaning and are never replaced by an attribute here.
2. Record the decision that needs it, or name the existing one.
3. Add a row to the table above, and the same entry to `ATTRIBUTES` in `scripts/check-knowledge-attributes.py`.
   The script rejects an `x-adr-*` or `x-arc42-*` key that is not registered, that sits on the wrong type, or that
   holds a value outside its list.

The integration registrations use `x-custodian`, `x-subscribers`, `x-usage`, `x-interface`, `x-registration`, and
`x-duration`. They are defined by the
[integration control registrations](../decisions/2026-12-22-integration-control-registrations.md) decision and are
outside these two namespaces.
