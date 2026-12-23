---
type: Decision
title: Integration control registrations. A registry of interfaces others depend on
description: >-
  Every interface that something outside its owner depends on is registered in knowledge/integrations/, with its
  custodian, subscribers, usage class, and status.
x-adr-status: adopted
tags: [architecture, integrations, process]
sources:
  - id: vista-icr
    resource: https://vivian.worldvista.org/vivian-data/ICR/ICR-2843.html
    title: A VistA Integration Control Registration record, as mirrored by WorldVistA
generated: { by: "claude-code/claude-fable-5-2", at: "2026-12-22T01:53:43Z" }
---

# Integration control registrations. A registry of interfaces others depend on

## Context

**Derivation.** Origin: the project owner's question, filled in by an agent proposal. On 2026-12-22 (01:47 UTC) they
asked where an Integration Control Registry would go, naming the VA's VistA and CPRS ICR process, and (01:52 UTC) agreed
to `knowledge/integrations/`. The agent proposed the fields and rules from the VistA process. The owner adopted the
record with six others in one message (01:56 UTC): "ok adopt all that seem good to adopt". Sources: the Claude Code
session of 2026-12-22; the VistA ICR documentation cited below.

The bundle holds [decisions](index.md), [standards](../standards/index.md), and
[architecture](../architecture/index.md). None of them is a registry of interfaces. A decision says why; an arc42
chapter describes the system as a whole. Neither says, for one interface, who owns it, who depends on it, and what
they were promised.

The project owner asked on 2026-12-22 where an Integration Control Registry in the manner of the VA's VistA and CPRS
ICR process would go, and agreed to `knowledge/integrations/`.

The directory is the project owner's decision. The fields and rules below were proposed by the assistant. The project
owner adopted this record on 2026-12-22.

## Decision

- **Registrations live in `knowledge/integrations/`,** one Markdown file per interface, `type: Integration Control
  Registration`, listed in that directory's `index.md` with custodian, usage, and registration status on each line.
- **An interface gets one when something outside its owner depends on it.** Kwatz is the custodian of what it
  publishes: an MCP tool, an HTTP route group, a command with stable output, a file or data format. An outside party
  is the custodian of what Kwatz consumes: a model provider's API, a store's protocol, a format defined elsewhere.
- **Each registration records,** after the VistA record[^vista-icr]:

  | Field | Meaning | VistA field |
  | ----- | ------- | ----------- |
  | `x-custodian` | Who owns the interface and may change it | CUSTODIAL PACKAGE |
  | `x-subscribers` | Who depends on it, each with a note on what they use and since when | SUBSCRIBING PACKAGE, SUBSCRIBING DETAILS |
  | `x-usage` | `supported` (open to anyone), `controlled` (named subscribers only), or `private` (one subscriber) | USAGE |
  | `x-interface` | The kind: `mcp-tool`, `http`, `cli`, `data-format`, `service`, or another named kind | TYPE |
  | `x-registration` | `pending`, `active`, `retired`, or `withdrawn` | STATUS |
  | `x-duration` | How long the agreement holds. Default: until otherwise agreed | DURATION |
  | body | General description, then each component with its inputs, outputs, and errors | GENERAL DESCRIPTION and the reference tables |

- **A registration is a living record.** Its subscribers and its registration status change in place, with a line in
  the knowledge log. This is the one kind of record in the bundle that is expected to be edited after it is agreed.
- **A breaking change is a new registration** that links to the one it replaces, which becomes `retired`.
- **A registration links to the decision that explains the interface,** and arc42 Chapter 3 (context and scope) lists
  the registrations as the system's external interfaces.
- **Ports are not registrations.** A port is a contract inside the code. An interface is registered when a driving
  adapter publishes it or a driven adapter subscribes to one owned elsewhere.

## Alternatives considered

- **Describe interfaces only in arc42 Chapter 3.** Not chosen: a chapter is prose about the whole system and has no
  per-interface owner, subscribers, or status.
- **Numbered registrations, as VistA has.** Not chosen: files in this bundle are named by slug so agents working in
  parallel do not claim the same number.
- **VistA's approval step** (its records carry a DBIC approval status). Not carried over. Who approves a registration
  here is not decided.

## Consequences

- The VistA field list above was read on 2026-12-22 from three records on a community mirror, not from VA
  documentation. The usage value `supported` and the statuses `pending`, `retired`, and `withdrawn` did not appear
  in those three records; they are recalled from the VistA process and were not confirmed against it.
- OKF's own `status` field means draft, stable, or deprecated, so the registration's lifecycle uses a separate
  `x-registration` field. The format asks for an `x-` prefix on keys it does not define, so all six fields carry one.
- Nothing is registered yet. The first candidates are the [timestamp format](2026-12-22-timestamps.md) and the MCP
  tools, once they exist.
- No skill teaches this. The `arc42-documentation` and `documentation-and-adrs` skills would need a line each at the
  next skill sync.

[^vista-icr]: A VistA Integration Control Registration record, as mirrored by WorldVistA
