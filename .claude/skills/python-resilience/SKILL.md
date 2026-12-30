---
name: python-resilience
description: >
  Load when adding retries, exponential backoff, a timeout on a network call, a circuit breaker, or a fallback for a
  failing dependency, or when deciding which errors are transient. Covers tenacity and aiohttp policy. Not for
  asyncio.timeout and cancellation (python-async) or testing retries (python-testing).
sources:
  - path: .reference/skills.sh/.agents/skills/python-resilience
    date: 2026-12-22
    hash: ca23b9a771929ad20e2ff59df7d39b5439789efc09ac70ef20db5de79c1d57f2
  - path: .reference/skills.sh/.agents/skills/python-resilience
    date: 2026-12-29
    hash: ca23b9a771929ad20e2ff59df7d39b5439789efc09ac70ef20db5de79c1d57f2
  - path: .reference/skills.sh/.agents/skills/python-resilience
    date: 2026-12-30
    hash: 795fc383264ac059dc1590600f8afb05dccf4ef759f1d21227de047e5bfd03cc
---

# Python resilience

Targets Python 3.14. tenacity and aiohttp have no version target: check the names below against the installed
version and <https://tenacity.readthedocs.io/> and <https://docs.aiohttp.org/en/stable/>. The project's own outbound
HTTP uses aiohttp, a recorded preference that no tool enforces.

## Rules

- **Retry at one layer only.** A call retried by its transport, its decorator, and its job queue multiplies load on
  a dependency that is already failing. Pick the layer closest to the call and turn the others off.
- **Retry only transient failures**: connection errors, timeouts, and HTTP 429, 502, 503, and 504. Never retry a
  `ValueError` or `TypeError` (a bug), an authentication failure, or another 4xx response.
- **Retry only what is safe to repeat.** A retry predicate judges the error, not the request, so apply a policy only
  to a function whose call is safe. A `POST` or `PATCH` that is not idempotent needs an idempotency key or no retry.
  Do not put a retry middleware on an `aiohttp.ClientSession`: it runs for every method.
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
# Connection errors that another attempt cannot fix: a bad certificate, TLS setup, or pinned fingerprint.
PERMANENT = (aiohttp.ClientSSLError, aiohttp.ServerFingerprintMismatch)


def is_transient(exc: BaseException) -> bool:
    if isinstance(exc, aiohttp.ClientResponseError):
        return exc.status in RETRY_STATUS
    if isinstance(exc, PERMANENT):
        return False
    return isinstance(exc, (aiohttp.ClientConnectionError, aiohttp.ClientPayloadError, TimeoutError))


@retry(
    retry=retry_if_exception(is_transient),
    stop=stop_after_attempt(5) | stop_after_delay(60),
    wait=wait_exponential_jitter(initial=1, max=30),
    before_sleep=before_sleep_log(logger, logging.WARNING),
    reraise=True,
)
async def fetch_json(session: aiohttp.ClientSession, url: str) -> dict[str, object]:
    async with session.get(url) as response:
        response.raise_for_status()
        return await response.json()
```

- The `total` timeout raises the built-in `TimeoutError`, which is not an `aiohttp.ClientError`. A policy or
  handler that names only aiohttp's classes misses it.
- `aiohttp.ClientConnectionError` covers refused and failed connects, DNS failures, disconnects, and the
  `sock_connect`, `sock_read`, and `connect` timeouts, and also the TLS failures excluded above.
  `ClientPayloadError` is a body cut short. `ClientResponseError` comes from `raise_for_status()` (status 400 and
  up) and from `response.json()` on a wrong content type.
- `@retry` works on `def` and `async def`; on a coroutine it sleeps without blocking the loop.
- Without `reraise=True`, exhaustion raises `tenacity.RetryError`, and the real exception is at
  `exc.last_attempt.exception()`. Callers should not need to know that; set `reraise=True`.
- `retry_if_exception_type((A, B))` is enough when the decision needs only the type. Use `retry_if_result(predicate)`
  for a call that returns a status instead of raising. Combine conditions with `|`.
- `stop_after_delay` is checked between attempts. It does not interrupt an attempt in progress; the timeout does.
- For code that is not one function, use the block form:
  `async for attempt in AsyncRetrying(...):` with the work inside `with attempt:` (`Retrying` in sync code).

## Timeouts

- A session defaults to `ClientTimeout(total=300, sock_connect=30)`. A `ClientTimeout` you pass, to the session or
  to one request, replaces the whole value, and in the current release a field you omit has no limit. So
  `ClientTimeout(sock_read=10)` removes the total limit. Name `total` every time. On a call that leaves the process,
  never set it to `None`, and never pass `timeout=None` to a request, which removes every limit.
- `total` covers one attempt, from waiting for a pooled connection to reading the body. `sock_read` limits only the
  gap between reads, so a slow trickle of data never trips it. `connect` includes the wait for a pooled connection;
  `sock_connect` covers only opening a new one. Override per request with
  `session.get(url, timeout=aiohttp.ClientTimeout(total=30))`.
- Bound the whole operation, retries included, with `asyncio.timeout()` around the call; `python-async` owns its
  semantics.
- A caller's deadline is the budget for everything beneath it. Derive inner timeouts from it instead of stacking
  fixed ones that add up to more than the caller will wait.
- Database drivers, queue clients, and subprocess calls have their own timeout parameters. Set them too.

## In the connector factory

Each connector (anything with a connection or a pool) has one factory in `shop/infrastructure/connectors.py`;
`python-architecture-patterns` owns its shape. That factory is the one place the connector's policy is written:

```python
# A catalog page is small; an attempt that takes longer than this is stuck, not slow.
CATALOG_TOTAL_TIMEOUT_SECONDS = 15.0
# A read that stalls this long means a dead connection.
CATALOG_READ_TIMEOUT_SECONDS = 10.0
# Connecting is local network only. Fail fast so the retry policy, not the socket, spends the budget.
CATALOG_CONNECT_TIMEOUT_SECONDS = 2.0
# What the catalog service accepts from one client process.
CATALOG_MAX_CONNECTIONS = 20


@asynccontextmanager
async def open_catalog_client(settings: Settings) -> AsyncGenerator[aiohttp.ClientSession]:
    timeout = aiohttp.ClientTimeout(
        total=CATALOG_TOTAL_TIMEOUT_SECONDS,
        sock_connect=CATALOG_CONNECT_TIMEOUT_SECONDS,
        sock_read=CATALOG_READ_TIMEOUT_SECONDS,
    )
    connector = aiohttp.TCPConnector(limit=CATALOG_MAX_CONNECTIONS)
    async with aiohttp.ClientSession(settings.catalog_url, connector=connector, timeout=timeout) as session:
        yield session
```

- The session owns the connector, and leaving `async with` closes both. Create it once for the application.
- A base URL with a path must end in `/`, and request paths then have no leading `/`: `"items"` joins to the
  path, `"/items"` replaces it.
- aiohttp ignores `HTTP_PROXY` and the other proxy variables unless the session has `trust_env=True`, which also
  reads credentials from `~/.netrc`.
- One constant per number, named for the connector, with a comment that says why that value. A bare `timeout=10`
  at a call site is a second policy nobody will find.
- A tenacity policy's numbers (attempts, total delay, backoff) are constants of the same kind, beside the factory.
  An adapter cannot import `infrastructure/`, so the wiring passes them into the adapter's constructor with the
  client, and the adapter applies them with the block form (`AsyncRetrying`, under "Retry policy").

## Where retries may already exist

Check each layer before adding a policy, and keep exactly one:

- aiohttp itself resends a `GET`, `HEAD`, `OPTIONS`, `TRACE`, `PUT`, or `DELETE` once, at once, when the server
  disconnects or the socket fails after connecting. It has no public switch and no retry setting. Count it: five
  attempts can put ten requests on the wire. It does not resend `POST` or `PATCH`, or retry a failed connect, a
  timeout, or a status code.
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
