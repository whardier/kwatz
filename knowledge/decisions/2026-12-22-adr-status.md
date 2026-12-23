---
type: Decision
title: ADR status. An x-adr-status attribute beside the OKF status
description: >-
  Every decision record states its ADR status in x-adr-status as draft, provisional, adopted, divesting, or deprecated,
  and its status keeps to the values OKF defines.
x-adr-status: adopted
tags: [knowledge, okf, decisions]
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T19:39:18Z" }
---

# ADR status. An x-adr-status attribute beside the OKF status

## Replaces

An earlier record of the same day, "Decision status. One status with five values", which has since been removed.
That record put the five values into OKF's own `status` field. This one keeps the five values and their meanings and
moves them to an attribute of the project's own.

[Record knowledge in OKF](2026-12-21-record-knowledge-in-okf.md) still says a record is a draft until the project
owner agrees to it.

## Context

**Derivation.** Origin: the project owner's correction of an earlier decision. On 2026-12-22 (19:36 to 19:40 UTC) they
found that `status` belongs to OKF and asked for a separate attribute, quoted below. The agent proposed how the two
fields map and the script that checks them. Sources: the Claude Code session of 2026-12-22; the OKF v0.3 specification.

`status` is not an ADR field. OKF defines it for every concept type: it is optional, it takes `draft`, `stable`, or
`deprecated`, a missing value means `stable`, and any other value means the concept is not current. The earlier
record gave a decision's `status` three values OKF does not have. To make that pass, the project's copies of the
OKF validator and scan script were patched, and the bundle stopped being plain OKF v0.3 in that field. An
unmodified OKF tool would have read every agreed decision as not current.

On 2026-12-22 the project owner, having asked whether `status` was "an OKF specific schema requirement" and not
"just an ADR requirement", said: "I made a mistake.. we need to use stage now related to the ADR.. and respect the
okf status as is." and then: "it should probably be x-adr-status or x-adr-status as well."

OKF asks that a key it does not define start with `x-`. Its validator notes any other unknown key. The
integration registrations already use `x-` keys.

The agent first wrote this record with `x-adr-stage`, so that a file would not carry two attributes called a
status. The project owner then chose: "use x-adr-status".

## Decision

Every decision file states `x-adr-status` in its frontmatter. It is never left out.

| `x-adr-status` | Meaning | Usual ADR word | OKF `status` |
| ------------- | ------- | -------------- | ------------ |
| `draft` | Proposed, not yet agreed by the project owner | Proposed | `draft` |
| `provisional` | Agreed, but not yet validated in working code | Accepted | left out |
| `adopted` | Agreed and in force | Accepted | left out |
| `divesting` | Still in force, but the project intends to move away and may deprecate it; build nothing new on it | Accepted | left out |
| `deprecated` | No longer in force; `superseded_by` names a replacement | Deprecated or Superseded | `deprecated` |

- `status` is used as OKF defines it and follows from the ADR status, as the last column shows. OKF reads a missing
  `status` as `stable`, which is what a decision in force is. `status: stable` written out is also accepted.
- `provisional`, `adopted`, and `divesting` are in force. A decision at any of the three is an authority that
  skills and code follow. A skill built on a `divesting` decision adds nothing new on it and says the project is
  moving away. A `draft` changes no skill, and a `deprecated` decision is taken out of skills.
- Only the project owner moves a decision from one ADR status to another.
- The decisions index ends each line with it, as `**ADR status: adopted.**`.
- `scripts/check-knowledge-attributes.py` checks that each file states an ADR status, that its `status` agrees
  with it, and that its index line agrees. It runs as a commit hook.
- The project's copies of the OKF skills go back to matching their reference. The patch that made them accept the
  added status values is removed.
- A record is not edited after it leaves `draft`, apart from a change of ADR status and the `status` and
  `superseded_by` lines that follow from it.

### Namespaces for further attributes

The project owner also asked to be "set up for a larger suite of x-adr and x-arc42 attributes as needed."

- `x-adr-*` is reserved for attributes of decision records, and `x-arc42-*` for attributes of architecture
  chapters. `x-adr-status` is the only one defined today, and no `x-arc42-*` attribute exists yet.
- An attribute is added only when a decision needs it and OKF has no field for it. It never replaces or changes
  the meaning of an OKF field.
- Every attribute is listed in [frontmatter attributes](../standards/frontmatter-attributes.md) with its values
  and the record that defines it. The check script holds the same list and rejects a key in either namespace that
  is not registered, sits on the wrong concept type, or holds a value outside its list.

### Conversion

On 2026-12-22 every existing record was converted: the sixteen at `status: adopted` became `x-adr-status: adopted`
with no `status` line, and the three drafts gained `x-adr-status: draft`. Nothing else in them changed.

## Alternatives considered

- **Five values in OKF's `status`.** The earlier record. Replaced: it needed modified OKF tools, and any other OKF
  tool would misread the bundle.
- **A plain `stage` key.** Used briefly on 2026-12-22 before the earlier record. Not chosen now: OKF asks for the
  `x-` prefix on keys it does not define, and its validator notes a key without one.
- **`x-adr-stage`.** Offered by the project owner beside `x-adr-status`, and the agent's first choice, to keep one
  attribute called a status in each file. The project owner chose `x-adr-status`, the word ADRs use.
- **Writing `status: stable` on every decision in force.** Not required: OKF's own guidance is to leave `status`
  out for normal content, and "stable" beside "provisional" reads as a contradiction. It is accepted when present.

## Consequences

- The bundle is plain OKF v0.3 again. Any OKF tool reads a draft as a draft, a decision in force as current, and
  a deprecated one as replaced, without knowing about ADR statuses.
- An OKF tool does not show the difference between `provisional`, `adopted`, and `divesting`. A reader who needs
  it reads `x-adr-status`, or the decisions index.
- A decision carries two related attributes when the ADR status is `draft` or `deprecated`, and they can disagree. The
  check script is what keeps them in step.
- The project's OKF skill copies have no local difference from upstream today. The rule that a local requirement
  goes into a recorded patch stays, with no patch on file.
- This applies to decision records. Standards, architecture chapters, and integration registrations use OKF's
  `status` unchanged and have no ADR status.
- A new attribute costs two table rows, one in the standards file and one in the check script, which must be
  kept the same by hand.
- The skills that write decision records, `documentation-and-adrs` and `arc42-documentation`, must use
  `x-adr-status`. Any skill added later that writes or reads decision records must do the same.
