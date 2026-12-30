---
name: python-async
description: >
  Load when writing or reviewing asyncio code: running coroutines concurrently, task groups, cancellation,
  asyncio.timeout, semaphores and queues, or calling blocking code from async code and the reverse. Covers structured
  concurrency on Python 3.14. Not for retries and backoff (python-resilience) or async tests (python-testing).
sources:
  - path: .reference/skills.sh/.agents/skills/async-python-patterns
    date: 2026-12-22
    hash: 5ed4e3ea95b394323088b0754668d72d8d0f70905826be41bf3b440f71fa9f07
  - path: .reference/skills.sh/.agents/skills/async-python-patterns
    date: 2026-12-29
    hash: 5ed4e3ea95b394323088b0754668d72d8d0f70905826be41bf3b440f71fa9f07
  - path: .reference/skills.sh/.agents/skills/async-python-patterns
    date: 2026-12-30
    hash: d67100fd7366311244c35cc25ffccd12e950bbbda2528b91785129495269b7fd
---

# Python async

Targets Python 3.14 and the standard-library `asyncio`. The canonical reference is
<https://docs.python.org/3.14/library/asyncio.html>.

## Sync or async

| Workload | Use |
| --- | --- |
| Many concurrent network or database calls | `asyncio` |
| A script with a few sequential calls | Synchronous code |
| A blocking library or file I/O inside async code | `await asyncio.to_thread(func, *args)` |
| CPU-bound work inside async code | `loop.run_in_executor()` with a `ProcessPoolExecutor` |

Keep one call path entirely sync or entirely async. A blocking call inside a coroutine stalls every task on the
loop: no `time.sleep`, no synchronous HTTP client, no synchronous database driver, no large file read.

## Run things concurrently

`asyncio.TaskGroup` is the default. `asyncio.gather` and bare `asyncio.create_task` need a stated reason, because
`gather` leaves the sibling tasks running when one fails.

```python
async def fetch_all(items: list[int], limit: int = 5) -> list[int]:
    semaphore = asyncio.Semaphore(limit)

    async def bounded(item: int) -> int:
        async with semaphore:
            return await fetch(item)

    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(bounded(item)) for item in items]
    return [task.result() for task in tasks]
```

- Read results with `task.result()` after the block. They come back in the order the tasks were created.
- Bound every fan-out with a semaphore. Unbounded concurrency exhausts connection pools and trips rate limits.
- When a task fails, the group cancels the others and raises an `ExceptionGroup`. Handle it with `except*`:

  ```python
  try:
      async with asyncio.TaskGroup() as tg:
          ...
  except* ValueError as group:
      failures = list(group.exceptions)
  ```

  `return`, `break`, and `continue` are syntax errors inside an `except*` block. Assign there and return after it.
- To keep going past individual failures, catch inside the task and return the error as a value. Collect the
  outcomes in the result type from `python-error-handling`.

  ```python
  async def safe[T](work: Awaitable[T]) -> T | Exception:
      try:
          return await work
      except Exception as exc:  # CancelledError is a BaseException and passes through
          return exc
  ```

- If a task must outlive the function that starts it, keep a reference to it: the loop holds tasks weakly, and an
  unreferenced task can disappear mid-execution. Give that task an owner that cancels and awaits it on shutdown.
- A coroutine that is called but never awaited does nothing. Python reports it as
  `RuntimeWarning: coroutine ... was never awaited`; treat that warning as a bug.

## Timeouts

`asyncio.timeout()` is the default; `asyncio.wait_for` needs a reason.

```python
try:
    async with asyncio.timeout(10):
        async with session.get(url) as response:
            body = await response.read()
except TimeoutError:
    ...
```

- Catch `TimeoutError` outside the `async with`. Inside the block the body sees `CancelledError`, which the context
  manager converts on exit.
- Catch the built-in `TimeoutError`, not the stale `asyncio.TimeoutError`, which is a deprecated alias of it.
- For a deadline shared across several calls, use `asyncio.timeout_at(loop.time() + budget)`. An open timeout can be
  moved with `reschedule(when)`.
- This bounds a block of async work. Per-call network timeouts and retry policy belong to `python-resilience`.

## Cancellation

- `asyncio.CancelledError` is a `BaseException`, so `except Exception` does not catch it. Never use a bare
  `except:` or `except BaseException:` around an `await` without re-raising.
- To clean up on cancellation, use `try`/`finally` or an async context manager. If you catch `CancelledError`,
  re-raise it. `TaskGroup` and `asyncio.timeout()` are built on cancellation and misbehave when it is swallowed.
- Cleanup that must finish even when the caller is cancelled goes behind `asyncio.shield()`. Keep it short.
- After `task.cancel()`, await the task so its cleanup runs before you continue.

## Shared state and resources

- Code between two `await` points runs without interruption. A lock is needed only when an invariant spans an
  `await`; then hold an `asyncio.Lock` with `async with`. Never hold a lock across a network call you do not bound
  with a timeout.
- Hold resources with `async with`. Write new ones with `contextlib.asynccontextmanager` and put the release in
  `finally`.
- An async generator that is abandoned before it is exhausted is finalized later, not at that point. Wrap one that
  holds a resource in `contextlib.aclosing()`.
- Create one `aiohttp.ClientSession` for the application, reuse it, and close it with `async with`; each owns a
  connection pool. Size the pool with `connector=aiohttp.TCPConnector(limit=n)` to match the semaphore. The default
  is 100 connections with no per-host limit, and waiting for a free one counts against the request's timeout.

## Bridge sync and async

- **Blocking call from async code**: `await asyncio.to_thread(func, *args)`. It runs in the default thread pool and
  carries context variables across. It is for I/O; with the GIL enabled, threads do not speed up CPU work.
- **CPU work from async code**:

  ```python
  loop = asyncio.get_running_loop()
  with ProcessPoolExecutor() as pool:
      result = await loop.run_in_executor(pool, cpu_bound, data)
  ```

  Create the pool once and reuse it. The function and its arguments must be picklable.
- **Async code from sync code**: `asyncio.run(main())`, once, at the program's entry point. It raises `RuntimeError`
  when a loop is already running in the thread, so never call it from a coroutine or a library function.
- **Async code from another thread**: `asyncio.run_coroutine_threadsafe(coro, loop).result(timeout)`.
- Use `asyncio.get_running_loop()` inside coroutines. `asyncio.get_event_loop()` raises `RuntimeError` when no loop
  is current, and event loop policies are deprecated.

## Debugging

Run with `asyncio.run(main(), debug=True)` or `PYTHONASYNCIODEBUG=1`. Debug mode logs any callback that holds the
loop for more than 100 milliseconds, which is how a hidden blocking call is found, and adds the creation traceback
to never-awaited coroutine warnings.

## References

- `references/patterns.md`: read when building a producer and consumer pipeline on `asyncio.Queue`, processing in
  batches, paginating with an async generator, or broadcasting to many connections.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-testing` (`.claude/skills/python-testing/`): load when testing coroutines, task group failures, or
  timeouts.
- `python-resilience` (`.claude/skills/python-resilience/`): load when adding retries, backoff, per-call timeouts,
  or a circuit breaker.
- `python-error-handling` (`.claude/skills/python-error-handling/`): load when a concurrent batch must report
  partial failures.
- `python-performance` (`.claude/skills/python-performance/`): load when profiling slow code or choosing between
  threads, processes, and async for speed.
