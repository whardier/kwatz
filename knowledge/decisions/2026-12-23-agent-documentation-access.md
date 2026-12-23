---
type: Decision
title: Context7 for every GSD agent, granted through agent_tools
description: >-
  The GSD config grants the Context7 tools to every GSD agent, so the installer writes them into the agent files and no
  file is edited by hand.
x-adr-status: adopted
tags: [tooling, agents]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-23T05:20:04Z" }
---

# Context7 for every GSD agent, granted through agent_tools

## Context

**Derivation.** Origin: the project owner's question, answered by an agent proposal. On 2026-12-23 (05:17 UTC) they
asked how agents could reach Context7, after an agent reported that it could not. They asked whether the change would
break the GSD distribution (05:18 UTC) and agreed to the `agent_tools` route (05:19 UTC). They adopted the record the
same day. Sources: the Claude Code session of 2026-12-23; `.planning/config.json`.

`CLAUDE.md` requires every agent, including subagents, to look libraries up in Context7. A GSD agent can call only
the tools its `tools` list names. Most lists had no Context7 entry, so those agents, among them the code reviewer,
the verifier, and the security auditor, could not follow the rule.

The project owner agreed to make this change.

## Decision

`agent_tools."*"` in `.planning/config.json` grants `mcp__context7__*` and `mcp__plugin_context7_context7__*`. The
GSD installer writes the grants into the agent files. It was rerun at the installed version, 1.25.0:

```
npx -y @opengsd/gsd-core@1.25.0 --claude --local --relative-includes
```

Keep `--relative-includes` on every rerun. The project was installed with it, and without it the installer writes
absolute paths from the installing user's home directory into the installed files.

## Alternatives considered

- Edit the agent files by hand. Rejected: these are files GSD installs, and each update would back the edits up to be
  reapplied.
- Remove the `tools` lists, so agents inherit every tool. Rejected: that would also give them unrelated connectors.
- Grant only the agents that write or judge code. Not chosen: one key for all agents is simpler, and several agents
  already had the grant.

## Consequences

- Every GSD agent can send documentation queries to Context7, an outside service.
- A change to `agent_tools` takes effect only when the installer runs again.
- Each install changes a random marker in GSD's workflow files, so a rerun shows changes there as well.
