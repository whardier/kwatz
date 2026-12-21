# Decisions

* [Record durable knowledge in an OKF bundle](2026-12-21-record-knowledge-in-okf.md) - Decisions, ADRs, and arc42 documentation live in knowledge/ as Open Knowledge Format concepts.
* [Run and test in Docker first, on amd64 and arm64](2026-12-21-docker-first-on-amd64-and-arm64.md) - Docker is the first supported way to run Kwatz, and everything must test well there on Intel and ARM; native binaries come later.
* [Vendor skills as references and consolidate them](2026-12-21-consolidate-skills-from-references.md) - Upstream skills are vendored under .reference/ and reach agents only after a planned, verified consolidation into .claude/skills/.
