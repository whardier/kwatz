---
name: python-background-jobs
description: >
  Load when moving work out of a request into a job queue or worker: returning a job ID, job state and status
  polling, idempotent handlers, duplicate delivery, dead letters, job timeouts, or chained jobs. Covers
  broker-agnostic patterns. Not for retry policy (python-resilience) or asyncio concurrency (python-async).
sources:
  - path: .reference/skills.sh/.agents/skills/python-background-jobs
    date: 2026-12-22
    hash: 74b5aeceee7e46b51e1b9eafb082b3dc8134e71797e4aae4b049b04e0d0160b0
---

# Background jobs

Targets Python 3.14. No queue library or broker is decided, so these patterns name none; its decorators and retry
and acknowledgment settings come from its own documentation. Below, `jobs` and `dead_letters` stand for the job
table and the dead letter destination.

Use a job when work takes more than a few seconds or depends on an unreliable service.

## Rules

- **Return at once.** The request handler creates a job record with status `pending`, enqueues the job ID and
  parameters, and answers 202 with the ID and a poll URL. Persist the record before enqueueing.
- **Assume at-least-once delivery.** Any handler can run twice, or again after a crash halfway through.
- **Make every handler idempotent**: check state before acting, pass external services an idempotency key derived
  from the job ID, write with upserts, or keep a window of processed IDs.
- **Persist state transitions** `pending -> running -> succeeded | failed`, each with a timestamp: a
  `ZonedDateTime` taken from a clock the handler is given, never read inside it (`python-timestamps`). Make the
  claim one conditional update, so two workers cannot both take a job.
- **Retry at one layer only.** If the queue redelivers, the handler does not also loop, and the client inside it
  does not also retry. Choose the layer and its backoff with `python-resilience`.
- **Do not retry permanent failures** such as invalid input or revoked credentials. Fail the job at once.
- **Dead letters** (the Dead Letter Channel pattern): a job that fails permanently or exhausts its retries goes to
  a destination that someone watches, with its ID, parameters, error, attempt count, and time. Never drop it.
- **Bound every job with a timeout**: a soft limit inside the handler that lets it record the failure, and the
  queue's hard limit above it. Sweep jobs left in `running` past the hard limit back to `pending`; a worker that
  dies cannot release its claim.
- **Status endpoint**: `GET /jobs/{id}` returns the status and timestamps, the result only when succeeded, a fixed
  error code only when failed, and whether the status is terminal. Return 404 for an unknown ID, and check that the
  caller owns the job.
- **Workflows**: build a chain, a fan-out, or a fan-out with a final callback from handlers that are each
  idempotent and record their own state. Pass IDs between steps, not large payloads.
- Log each transition with the job ID. Alert on queue depth and on the age of the oldest pending job.

## Handler shape

```python
async def run_export(job_id: str, params: dict, *, clock: Clock) -> None:
    # One conditional update, pending -> running. None when the job is missing, terminal, or already claimed.
    job = await jobs.claim(job_id, now=clock())
    if job is None:
        logger.info("job %s skipped: not claimable", job_id)
        return
    try:
        async with asyncio.timeout(SOFT_LIMIT_SECONDS):
            result = await export(params, idempotency_key=f"export-{job_id}")
    except PermanentError as exc:
        await jobs.finish(job_id, JobStatus.FAILED, error=type(exc).__name__, now=clock())
        await dead_letters.send(
            {
                "job_id": job_id,
                "params": params,
                "error": repr(exc),
                "attempts": job.attempts,
                "failed_at": clock().format_iso(),
            }
        )
        logger.error("job %s failed permanently after %d attempts", job_id, job.attempts)
    except Exception:
        await jobs.release(job_id)  # back to pending; the queue redelivers, and dead-letters at its limit
        raise
    else:
        await jobs.finish(job_id, JobStatus.SUCCEEDED, result=result, now=clock())
        logger.info("job %s succeeded", job_id)
```

`JobStatus` is a `StrEnum` of the four states, and `PermanentError` marks failures that a retry cannot fix. `Clock`
is `Callable[[], ZonedDateTime]`: the worker's wiring passes the real one and a test passes a fixed one. A timestamp
that leaves the process as text, as in the dead letter, is `format_iso()` output. Log calls take positional
arguments only.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-resilience` (`.claude/skills/python-resilience/`): load when choosing the retry layer, backoff, or
  which errors are transient.
- `python-async` (`.claude/skills/python-async/`): load when a handler runs concurrent work or needs
  `asyncio.timeout`.
- `python-fastapi` (`.claude/skills/python-fastapi/`): load when writing the endpoints that start a job and report
  its status.
- `python-timestamps` (`.claude/skills/python-timestamps/`): load when storing, comparing, or formatting the
  timestamps of a job's transitions.
