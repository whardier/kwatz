---
type: Decision
title: Python testing in the workspace. Test paths and the reach of the network guard
description: >-
  pytest collects packages/ and tests/, and guards for the whole run remove KWATZ_ variables and refuse outside hosts,
  which is still less than the testing record says.
status: draft
x-adr-status: draft
tags: [python, testing]
generated: { by: "claude-code/claude-sonnet-5-6", at: "2026-12-23T04:15:30Z" }
---

# Python testing in the workspace. Test paths and the reach of the network guard

## Builds on

- [Python testing](2026-12-22-python-testing.md) sets `testpaths = ["src", "tests"]`, says that tests can never reach
  the network, and names an autouse fixture that removes the developer's variables. This record says how these stand in
  the workspace.

## Context

**Derivation.** Origin: an agent proposal; the project owner has not been asked. The guard settings were proposed in the
Phase 1 research, and the phase verification and plan 10 changed them. Whether the owner accepts each open limit is the
pending fifth test of the phase's UAT. Sources: `.planning/phases/01-workspace-and-guardrails/01-RESEARCH.md`,
`01-VERIFICATION.md`, `01-10-PLAN.md`, and `01-UAT.md` in the same directory.

The workspace has no `src/` at its root. The guard settings were proposed while roadmap Phase 1 was planned
(`.planning/phases/01-workspace-and-guardrails/01-RESEARCH.md`). The verification of Phase 1 found that the guards
covered less than the testing record says: other socket calls, test collection, and fixture teardown were open, and code
outside a test saw the developer's variables (`.planning/phases/01-workspace-and-guardrails/01-VERIFICATION.md`). Plan
10 of the phase closed those (`.planning/phases/01-workspace-and-guardrails/01-10-PLAN.md`). The project owner has not
been asked about what is still open, and has accepted none of it.

## Decision

- pytest collects `packages/` and `tests/`.
- pytest-socket, with `--disable-socket` and `--allow-hosts=127.0.0.1,::1`, stops `socket.socket.connect` to any other
  host inside a test.
- An audit hook, added in `pytest_configure` of the root `conftest.py`, stops `connect`, `connect_ex`, `sendto`, and
  `sendmsg` on an internet socket for every host that `--allow-hosts` does not list. It holds from then until the
  process ends, so it covers collection and the setup and teardown of fixtures.
- Variables that start with `KWATZ_`, in either case, are removed for the whole run before any test module is imported,
  and again before each test.

## Alternatives considered

- **pytest-socket alone.** It leaves the other socket calls, collection, and teardown open.
- **Replacing the methods on `socket.socket`.** It does not last for `connect`, because pytest-socket puts the original
  back after each test.

## Consequences

### Not stopped

Each of these is open. Whether to close it or to accept it is not decided.

- A DNS lookup of an outside name, also the one that Python makes when a send or `connect_ex` is given a name.
- A subprocess, including a `multiprocessing` child that is started with `spawn`, unless it is itself a pytest run with
  these settings.
- A library that opens connections without Python's `socket` module.
- A refused call whose error a library swallows, such as asyncio's datagram transport. Nothing is sent, but the test can
  pass.
- A `conftest.py` that pytest imports before the guards are set. Its code at import, and its own `pytest_configure`, see
  the developer's variables and reach any host. This is every `conftest.py` directly in `packages/` or `tests/`, also on
  a plain `uv run pytest`, and one in or above a path named on the command line, or in a `test*` directory directly
  under such a path or under `packages/` or `tests/`.
- A Unix socket. pytest-socket refuses `connect` on one inside a test. `sendto`, and `connect` during collection, go
  through.

The testing record's sentence "tests can never reach the network" is therefore still more than the guard does. Closing
or accepting the difference is open.

### Also

- The audit hook cannot be taken out during a run, so pytest-socket's `enable_socket` and `allow_hosts` markers and its
  `socket_enabled` fixture no longer open an outside host.
- The hook compares addresses as text. A range or a name in `--allow-hosts` does not work: the hook refuses the
  addresses it stands for.
- The hook checks internet sockets only. Unix sockets are left to pytest-socket.
- Python's documentation says that audit hooks are not a sandbox, and that code can bypass them. The guard is there for
  mistakes, not for code that means to get round it.
- `--disable-socket` has no effect while `--allow-hosts` is set, so the canary for pytest-socket depends on
  `--allow-hosts`.
- The guard removes environment variables and nothing else. A settings class that reads a `.env` file needs that turned
  off in tests, in the change that adds the class.
