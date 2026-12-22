---
name: python-resilience
description: >
  Load when adding retries, exponential backoff, a timeout on a network call, a circuit breaker, or a fallback for a
  failing dependency, or when deciding which errors are transient. Covers tenacity and httpx policy. Not for
  asyncio.timeout and cancellation (python-async) or testing retries (python-testing).
sources:
  - path: .reference/skills.sh/.agents/skills/python-resilience
    date: 2026-12-22
    hash: ca23b9a771929ad20e2ff59df7d39b5439789efc09ac70ef20db5de79c1d57f2
---

# Python resilience

Targets Python 3.14. tenacity and httpx have no version target: the names below are current in
<https://tenacity.readthedocs.io/> and <https://www.python-httpx.org/>, so check them against the installed version.

## Rules

- **Retry at one layer only.** A call retried by its transport, its decorator, and its job queue multiplies load on
  a dependency that is already failing. Pick the layer closest to the call and turn the others off.
- **Retry only transient failures**: connection errors, timeouts, and HTTP 429, 502, 503, and 504. Never retry a
  `ValueError` or `TypeError` (a bug), an authentication failure, or another 4xx response.
- **Retry only what is safe to repeat.** A `POST` that is not idempotent needs an idempotency key or no retry.
- **Bound attempts and total time**: `stop_after_attempt(5) | stop_after_delay(60)`. A bare `@retry` retries
  forever with no wait.
- **Back off exponentially with jitter**, so many clients do not retry in step.
- **Log every retry** at warning level. Silent retries hide a failing dependency.
- **Every network call has a timeout.** An explicit one, even where the library has a default.
- **A connector's timeouts and retries are set once, in its factory in `infrastructure/`,** as named constants
  with the reasoning beside them. See "In the connector factory" below.
- **Decide what the caller sees when retries run out**: the original exception (`reraise=True`), a fallback value
  for a non-critical path, or an open circuit.

## Retry policy

```python
RETRY_STATUS = {429, 502, 503, 504}


def is_transient(exc: BaseException) -> bool:
    if isinstance(exc, httpx.HTTPStatusError):
        return exc.response.status_code in RETRY_STATUS
    return isinstance(exc, httpx.TransportError)


@retry(
    retry=retry_if_exception(is_transient),
    stop=stop_after_attempt(5) | stop_after_delay(60),
    wait=wait_exponential_jitter(initial=1, max=30),
    before_sleep=before_sleep_log(logger, logging.WARNING),
    reraise=True,
)
async def fetch_json(client: httpx.AsyncClient, url: str) -> dict[str, object]:
    response = await client.get(url)
    return response.raise_for_status().json()
```

- httpx exceptions do not derive from the built-in `ConnectionError`, `TimeoutError`, or `OSError`. A policy that
  lists only the built-ins never retries an httpx call. `httpx.TransportError` covers `TimeoutException`
  (`ConnectTimeout`, `ReadTimeout`, `WriteTimeout`, `PoolTimeout`) and `NetworkError` (`ConnectError`, `ReadError`,
  `WriteError`, `CloseError`). `httpx.HTTPStatusError` is separate and is raised only by `raise_for_status()`.
- `@retry` works on `def` and `async def`; on a coroutine it sleeps without blocking the loop.
- Without `reraise=True`, exhaustion raises `tenacity.RetryError`, and the real exception is at
  `exc.last_attempt.exception()`. Callers should not need to know that; set `reraise=True`.
- `retry_if_exception_type((A, B))` is enough when the decision needs only the type. Use `retry_if_result(predicate)`
  for a call that returns a status instead of raising. Combine conditions with `|`.
- `stop_after_delay` is checked between attempts. It does not interrupt an attempt in progress; the timeout does.
- For code that is not one function, use the block form:
  `async for attempt in AsyncRetrying(...):` with the work inside `with attempt:` (`Retrying` in sync code).

## Timeouts

- httpx applies a 5 second timeout to connect, read, write, and pool acquisition by default. Set it on the client
  anyway, so the choice is visible: `httpx.AsyncClient(timeout=httpx.Timeout(10.0, connect=5.0))`. Override per call
  with `client.get(url, timeout=30.0)`. Never pass `timeout=None` to a call that leaves the process.
- An httpx timeout limits network inactivity, not the whole request, so a slow trickle of data never trips it.
  Bound the whole operation, retries included, with `asyncio.timeout()` around the call; `python-async` owns its
  semantics.
- A caller's deadline is the budget for everything beneath it. Derive inner timeouts from it instead of stacking
  fixed ones that add up to more than the caller will wait.
- Database drivers, queue clients, and subprocess calls have their own timeout parameters. Set them too.

## In the connector factory

Each connector (anything with a connection or a pool) has one factory in `shop/infrastructure/connectors.py`;
`python-architecture-patterns` owns its shape. That factory is the one place the connector's policy is written:

```python
# A catalog page is small; a read that stalls longer than this is a stuck connection, not a slow answer.
CATALOG_READ_TIMEOUT_SECONDS = 10.0
# Connecting is local network only. Fail fast so the retry policy, not the socket, spends the budget.
CATALOG_CONNECT_TIMEOUT_SECONDS = 2.0
# tenacity retries the calls (see "Retry policy"), so the transport must not retry as well.
CATALOG_TRANSPORT_RETRIES = 0


@asynccontextmanager
async def open_catalog_client(settings: Settings) -> AsyncGenerator[httpx.AsyncClient]:
    timeout = httpx.Timeout(CATALOG_READ_TIMEOUT_SECONDS, connect=CATALOG_CONNECT_TIMEOUT_SECONDS)
    transport = httpx.AsyncHTTPTransport(retries=CATALOG_TRANSPORT_RETRIES)
    async with httpx.AsyncClient(base_url=settings.catalog_url, timeout=timeout, transport=transport) as client:
        yield client
```

- One constant per number, named for the connector, with a comment that says why that value. A bare `timeout=10`
  at a call site is a second policy nobody will find.
- A tenacity policy's numbers (attempts, total delay, backoff) are constants of the same kind, beside the factory.
  An adapter cannot import `infrastructure/`, so the wiring passes them into the adapter's constructor with the
  client, and the adapter applies them with the block form (`AsyncRetrying`, under "Retry policy").

## Where retries may already exist

Check each layer before adding a policy, and keep exactly one:

- `httpx.AsyncHTTPTransport(retries=n)` and `httpx.HTTPTransport(retries=n)` retry `ConnectError` and
  `ConnectTimeout` only. They do not retry read or write errors or any status code. Leave it at the default of
  zero when tenacity wraps the call.
- An SDK client with a `max_retries` setting.
- A job queue that redelivers failed tasks. See `python-background-jobs`.

## Fallbacks and circuit breakers

- **Fallback**: for a non-critical read, return a default or a cached value when the call fails, and log it.
  Catch `Exception`, not `BaseException`, so cancellation still propagates. Never apply a fallback to a write.
- **Circuit breaker**: when a dependency keeps failing, stop calling it for a cool-down period and fail at once
  instead of making every request wait out its timeout. Retries handle a blip; a breaker handles an outage. Count
  only transient failures, and put the breaker outside the retry so one exhausted call counts once.
- No circuit breaker library is chosen for this project. `references/patterns.md` has a small one to start from.

## Order of wrappers

Decorators apply from the bottom up, so the order changes the behavior:

```python
@traced("fetch_user")          # outermost: one span and one log line for the whole operation
@with_timeout(30)              # bounds all attempts together
@retry(...)                    # innermost: each attempt is retried
async def fetch_user(user_id: str) -> dict[str, object]: ...
```

A timeout placed below `@retry` bounds each attempt instead, and `TimeoutError` then has to be in the retry
condition. Pass clients, loggers, clocks, and metrics in through the constructor, so a test can replace them.

## Observe

Count retries, exhausted retries, fallbacks served, and breaker state changes. A rising retry rate is the early
sign of a failing dependency. `fetch_json.statistics` holds the attempt count of the last call.

## References

- `references/patterns.md`: read when writing a timeout or fallback decorator, a circuit breaker, a wait that
  honors `Retry-After`, or a custom retry log line.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-error-handling` (`.claude/skills/python-error-handling/`): load when defining the exceptions a policy
  retries or translating them for callers.
- `python-async` (`.claude/skills/python-async/`): load when the deadline is `asyncio.timeout()` or cancellation
  must be handled.
- `python-architecture-patterns` (`.claude/skills/python-architecture-patterns/`): load when writing the connector
  factory that holds these settings, or the adapter that uses the client.
- `python-testing` (`.claude/skills/python-testing/`): load when testing a retry policy, a timeout, or a breaker
  without real sleeps.
- `python-background-jobs` (`.claude/skills/python-background-jobs/`): load when the retry belongs to a job queue
  instead of the call.
- `python-opentelemetry` (`.claude/skills/python-opentelemetry/`): load when emitting the retry and breaker
  metrics or tracing the call.
