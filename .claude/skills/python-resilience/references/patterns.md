# Python resilience: decorators and a circuit breaker

Starting points for the pieces `SKILL.md` names. Each was run on Python 3.14.

## Typed decorators

Both keep the wrapped function's signature for the type checker with a parameter specification.

```python
def with_timeout[**P, T](seconds: float) -> Callable[[Callable[P, Awaitable[T]]], Callable[P, Awaitable[T]]]:
    def decorator(func: Callable[P, Awaitable[T]]) -> Callable[P, Awaitable[T]]:
        @wraps(func)
        async def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            async with asyncio.timeout(seconds):
                return await func(*args, **kwargs)

        return wrapper

    return decorator


def fail_safe[**P, T](default: T) -> Callable[[Callable[P, Awaitable[T]]], Callable[P, Awaitable[T]]]:
    def decorator(func: Callable[P, Awaitable[T]]) -> Callable[P, Awaitable[T]]:
        @wraps(func)
        async def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            try:
                return await func(*args, **kwargs)
            except Exception:
                logger.warning("%s failed, using the default", func.__name__, exc_info=True)
                return default

        return wrapper

    return decorator
```

- `with_timeout` raises the built-in `TimeoutError`.
- `fail_safe` returns the same `default` object on every failure. Pass an immutable value, or copy it in the
  wrapper, when callers may mutate what they receive.
- A tracing decorator has the same shape. Tracing itself belongs to `python-opentelemetry`.

## Honor Retry-After

`wait` accepts any callable that takes the retry state and returns seconds.

```python
def retry_after_or_backoff(state: RetryCallState) -> float:
    exc = state.outcome.exception() if state.outcome else None
    if isinstance(exc, aiohttp.ClientResponseError) and exc.headers is not None:
        header = exc.headers.get("Retry-After", "")
        if header.isdecimal():
            return min(float(header), 30.0)
    return wait_exponential_jitter(initial=1, max=30)(state)
```

Cap the server's value: the header is input from outside. The header may also be an HTTP date, which this ignores
in favor of the backoff.

## Custom retry log line

`before_sleep_log(logger, logging.WARNING)` is enough for most calls. For other fields, write the callback:

```python
def log_retry(state: RetryCallState) -> None:
    exc = state.outcome.exception() if state.outcome else None
    logger.warning(
        "retrying %s: attempt %d failed with %s, next try in %.1fs",
        state.fn.__name__ if state.fn else "call",
        state.attempt_number,
        type(exc).__name__,
        state.upcoming_sleep,
    )
```

Pass it as `before_sleep=log_retry`. Standard-library `logging` takes `%s` arguments, not keyword fields.

## Circuit breaker

Closed: calls pass and failures are counted. Open: calls fail at once with `CircuitOpenError`. After `reset_after`
seconds it is half-open: one trial call passes, and its result closes or reopens the circuit.

```python
class CircuitOpenError(Exception):
    """The dependency is failing; the call was not attempted."""


class CircuitBreaker:
    def __init__(
        self,
        failure_threshold: int = 5,
        reset_after: float = 30.0,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._threshold = failure_threshold
        self._reset_after = reset_after
        self._clock = clock
        self._failures = 0
        self._opened_at: float | None = None
        self._probing = False

    async def call[T](self, func: Callable[[], Awaitable[T]]) -> T:
        if self._opened_at is not None:
            if self._probing or self._clock() - self._opened_at < self._reset_after:
                raise CircuitOpenError
            self._probing = True  # half-open: one trial call
        try:
            result = await func()
        except Exception:
            self._failures += 1
            if self._opened_at is not None or self._failures >= self._threshold:
                self._opened_at = self._clock()
            raise
        else:
            self._failures = 0
            self._opened_at = None
            return result
        finally:
            self._probing = False
```

- One breaker per dependency, shared by every caller in the process, created once and injected.
- It is safe for tasks on one event loop, because no state changes across an `await`. It is not thread-safe, and
  it is per process: several workers each learn about an outage separately.
- It counts every `Exception`. Narrow the `except` to the transient errors, or a run of 404s opens the circuit.
- The clock is a parameter so a test can move time. `CircuitOpenError` must not be in any retry condition.
- Usage: `await breaker.call(lambda: fetch_json(session, url))`.
