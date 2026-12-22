# Kwatz

![Kwatz](docs/assets/kwatz.jpg)

Kwatz keeps a local, time-ordered mirror of your Jira, Confluence, and GitHub content. It stores how things changed
as well as how they are now, so agents and people can read all of it, and its history, without going through the
upstream APIs.

> **Status: planning.** There is no application code yet. This page describes what is being built. It is updated at
> every phase of the work.

## Why

Agents that query Jira, Confluence, and GitHub directly run into rate limits, and the upstream search is hard to
trust: it misses words that are in tickets, it can stop early, and there is no way to check that a query returned
everything it should have. With all the content held locally, retrieval can be made complete and checked.

## What it will do

Kwatz has three parts:

- **Ingest** copies content from each source and keeps the copy current.
- **Retrieval** answers questions about what was ingested, and will include indexing.
- **Synthesis** runs a small number of focused LLM agents over the content.

The work is split into milestones. The first two are:

| Milestone | What it delivers |
| --- | --- |
| 1. Mirror | A server that runs in Docker and ingests GitHub, Jira Cloud, and Confluence Cloud into a journal on local disk, resumes a long backfill where it stopped, and keeps the mirror current. A command-line tool drives and inspects it. The mirrored content can be searched on disk with tools such as ripgrep. |
| 2. Access | Queries for what changed in a time range and for what is in scope for a range, replay of changes in order, an HTTP API, and an MCP server for agents. |

Summaries over time, trajectory analysis, synthesis agents, and search indexing come after these two.

## How it keeps history

- **Two times on every record.** Each change records when it happened at the source and when Kwatz observed it.
  A consumer can ask for everything learned since its last visit, including old history that was filled in later.
- **Raw and normalized.** Kwatz keeps what the source returned, and a normalized change record built from it. The
  normalized form can be rebuilt if its model changes.
- **Nothing is overwritten by default.** Content can be removed deliberately by redaction.
- **Best effort where a source keeps no history.** Some past changes cannot be recovered from a source and can only
  be observed from the first ingest onward. Completeness is always relative to what the configured credentials can
  see.

## Scope and limits

- Kwatz is built for local use by a few people. It has **no authentication**. Do not expose it to a network.
- Jira and Confluence are supported on Atlassian Cloud. Data Center adapters are planned but will be untested.
- Docker is the supported way to run it. Images target `amd64` and `arm64`; `arm64` is not tested yet.

## Project layout

| Path | What it holds |
| --- | --- |
| `knowledge/` | The project's decisions, standards, and architecture notes. Start at `knowledge/decisions/index.md`. |
| `.planning/` | The working plan: project definition, research, requirements, and roadmap. |
| `.claude/` | Agent skills and settings used to develop the project. |
| `scripts/` | Checks that run as commit hooks. |

## Contributing

Images are stored with [Git LFS](https://git-lfs.com). Install it and run `git lfs install` once in your clone, or
the image above arrives as a small text pointer.

[DEVELOPMENT.md](DEVELOPMENT.md) explains how work is done here, and [TODO.md](TODO.md) lists what is planned.
Changes go directly to `main` for now.

## Name

"KWATZ!" is from Dan Simmons's Hyperion Cantos.

## License

See [LICENSE](LICENSE).
