---
type: Decision
title: Decision status. One status with five values
description: >-
  Every decision record states its status in the frontmatter as draft, provisional, adopted, divesting, or deprecated,
  which is more values than OKF defines.
status: deprecated
superseded_by: /decisions/2026-12-22-adr-status.md
x-adr-status: deprecated
tags: [knowledge, okf, decisions]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T19:07:11Z" }
---

# Decision status. One status with five values

## Builds on

[Record knowledge in OKF](2026-12-21-record-knowledge-in-okf.md) says a record is `status: draft` until the project
owner agrees to it, and that the decisions index shows each record's status. This record changes the values a
decision's `status` takes, and says the line is always present.

## Context

**Derivation.** Origin: the project owner's own statement. On 2026-12-22 (18:42 to 18:45 UTC, and 19:04 to 19:05 UTC)
they asked for the approval status in frontmatter, for more ADR statuses, and for one status field with five values.
They reversed the last point the same day (19:37 UTC), which is why this record is deprecated. Sources: the Claude Code
session of 2026-12-22.

Until now, adopting a decision meant removing its `status: draft` line. OKF reads a missing `status` as `stable`, so
that was valid, but the only place an adopted record's status was written down was its line in the decisions index.

On 2026-12-22 the project owner said: "all decisions should have their approval status in the frontmatter still..
it's weird that it shifted specifically to the body and not just stayed as an attribute." They then asked for more
states than OKF has: "there should be other adr statuses as well like divesting to inform that we want to move away
from and may ultimately deprecate", and chose the list: "I would prefer draft, provisional, adopted, divesting,
deprecated over the shorter set."

OKF's `status` allows only `draft`, `stable`, and `deprecated`. Its validator warns on any other value, and its
reading rules treat another value as not current. The agent therefore first kept `status` to OKF's values and put
the five in a second attribute, `x-stage` and then `stage`. The project owner rejected two attributes: "this needs
to be just a single status that relates to traditional ADR stages." Told what a five-valued `status` costs, they
decided: "set things up to allow for the five values in status.. and adjust the skill validator using the skill
plan."

## Decision

Every decision file has a `status` line in its frontmatter, with one of five values. It is never left out, and
there is no second attribute.

| `status` | Meaning | Usual ADR word |
| -------- | ------- | -------------- |
| `draft` | Proposed, not yet agreed by the project owner | Proposed |
| `provisional` | Agreed, but not yet validated in working code | Accepted |
| `adopted` | Agreed and in force | Accepted |
| `divesting` | Still in force, but the project intends to move away and may deprecate it; build nothing new on it | Accepted |
| `deprecated` | No longer in force; `superseded_by` names a replacement | Deprecated or Superseded |

- A decision does not use OKF's `stable`. Other concept types are unchanged.
- `provisional`, `adopted`, and `divesting` are current, as `stable` is. A decision at any of the three is an
  authority that skills and code follow. A skill built on a `divesting` decision adds nothing new on it and says the
  project is moving away. A `draft` changes no skill, and a `deprecated` decision is taken out of skills.
- The decisions index ends each line with the same word, as `**Status: adopted.**`.
- `scripts/check-decision-status.py` checks that each file's status is one of the five and that its index line
  agrees. It runs as a commit hook.
- The OKF validator and scan script that the project runs are adjusted to accept the three added values, through
  the skill sync process.
- A record is not edited after it leaves `draft`, apart from a change of status.

The fifteen records agreed before this one were given `status: adopted` on 2026-12-22. Nothing else in them
changed. None was marked `provisional` or `divesting`; that is for the project owner to say.

## Alternatives considered

- **OKF's three values alone,** which map onto Proposed, Accepted, and Deprecated. Agreed briefly on the same day,
  then replaced when the project owner preferred the five.
- **A second attribute for the five values,** with `status` kept to OKF's three. Built, then rejected by the project
  owner, who wants a single status.
- **A single `stage` attribute and no `status`.** Not chosen: OKF reads a missing status as stable, so a draft
  would look agreed.
- **Leaving the line out for an adopted record,** as before. Not chosen: the project owner wants it to be an
  attribute of the file.

## Consequences

- Where a decision stands can be read from one line of the file, and searched for.
- The bundle is no longer plain OKF v0.3 in this one field. An unmodified OKF tool warns about `provisional`,
  `adopted`, and `divesting`, and treats those records as not current. This is an accepted limitation.
- The project's copies of the OKF skills differ from upstream in this respect, as
  [Record knowledge in OKF](2026-12-21-record-knowledge-in-okf.md) allows. The difference is recorded in a patch
  and reapplied each time those skills are copied through again.
- Until the validator is adjusted, it reports a warning for each record at one of the three added values.
- This applies to decision records. Standards, architecture chapters, and integration registrations were not
  discussed.
- The skills that write decision records, `documentation-and-adrs` and `arc42-documentation`, must use these five
  values. Any skill added later that writes or reads decision records must do the same.
