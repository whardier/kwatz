---
name: python-error-handling
description: >
  Load when validating input at a boundary, parsing external data into domain types, designing an exception
  hierarchy, re-raising with a cause, or reporting partial failures from a batch. Covers what to raise and where to
  catch it. Not for retries and timeouts (python-resilience) or settings validation (python-configuration).
sources:
  - path: .reference/skills.sh/.agents/skills/python-error-handling
    date: 2026-12-22
    hash: 1f1da6dd6e89c36d28660728512bcb93b17d4f210ddfa727e1b519147fea20b9
---

# Python error handling

Targets Python 3.14. Pydantic has no version target: the forms below are the current ones from
<https://docs.pydantic.dev/latest/>, so check them against the installed version.

## Rules

- **Validate at the boundary, before any work.** A public function, a request handler, a CLI command, and a message
  consumer check their inputs first. Code behind the boundary trusts its types and does not re-validate.
- **Report every problem at once** when a caller can fix several in one pass. A Pydantic model does this for free.
- **Convert to domain types at the boundary**: a string to an `Enum`, a dictionary to a model, a naive timestamp to
  an aware one. Nothing inside carries a raw string that stands for a choice.
- **Raise the most specific built-in exception** that fits: `ValueError` for a bad value, `TypeError` for a wrong
  type, `LookupError` subclasses for a missing item, `TimeoutError` for a deadline. Never raise bare `Exception`.
- **A message names the field, the rule, and the value received**: `"'page_size' must be 1-100, got 500"`. Do not
  put a secret or a whole payload in a message; messages reach logs and API responses.
- **Catch only what you can handle, where you can handle it.** No bare `except:`, and no `except Exception: pass`.
  A broad `except Exception` is acceptable in two places: a per-item loop that records the failure, and the
  outermost handler that logs and converts it.
- **Chain when translating**: `raise ServiceError(...) from exc`. Use `from None` only to hide a cause that is noise.
- **Log or raise, not both.** The layer that handles the exception logs it once, with `logger.exception` or
  `exc_info=True`. Use standard-library `logging` with `%s` arguments; it accepts no extra keyword arguments.
- **Document what a public function raises** in its docstring, and test each error path.

## Parse into domain types

```python
class OutputFormat(StrEnum):
    JSON = "json"
    CSV = "csv"


def parse_output_format(value: str) -> OutputFormat:
    try:
        return OutputFormat(value.lower())
    except ValueError:
        valid = ", ".join(OutputFormat)
        raise ValueError(f"invalid format {value!r}; valid options: {valid}") from None
```

## Structured input with Pydantic

Use a model when input has more than a couple of fields or arrives as JSON.

```python
from typing import Self

from pydantic import BaseModel, Field, ValidationError, field_validator, model_validator


class CreateUser(BaseModel):
    email: str = Field(min_length=5, max_length=255)
    age: int = Field(ge=0, le=150)
    password: str
    password_repeat: str

    @field_validator("email")
    @classmethod
    def check_email(cls, value: str) -> str:
        if "@" not in value or "." not in value.rsplit("@", 1)[-1]:
            raise ValueError("invalid email format")
        return value.lower()

    @model_validator(mode="after")
    def check_passwords(self) -> Self:
        if self.password != self.password_repeat:
            raise ValueError("passwords do not match")
        return self


try:
    user = CreateUser.model_validate(payload)
except ValidationError as exc:
    problems = exc.errors(include_input=False, include_url=False)
```

- `ValidationError` is imported from `pydantic`. A validator raises `ValueError`, never `ValidationError` itself, and
  not `assert`, which `python -O` removes.
- `@field_validator` goes above `@classmethod` and returns the value. A `mode="after"` model validator is an
  instance method that returns `self`. The stale `@validator` and `@root_validator` are not used.
- One `ValidationError` carries every field error. Each entry of `errors()` has `type`, `loc`, `msg`, and, unless
  excluded, `input`. A model validator runs only when the fields pass, and its error has an empty `loc`.
- `errors()` and `str(exc)` include the rejected input. Pass `include_input=False` before a password or token can
  reach a log or a response.
- Do not let `ValidationError` cross a layer that should not know about Pydantic; translate it and chain it.

## Exception hierarchies

Give each package or integration one base exception, with subclasses only for cases a caller handles differently.
Carry the facts a handler needs as attributes, not only inside the message.

```python
class ApiError(Exception):
    def __init__(self, message: str, status_code: int, body: str | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.body = body


class RateLimitError(ApiError):
    def __init__(self, retry_after: int) -> None:
        super().__init__(f"rate limit exceeded; retry after {retry_after}s", 429)
        self.retry_after = retry_after
```

Translate low-level errors once, at the edge of the integration, and keep the cause:

```python
def upload(client: httpx.Client, path: str) -> str:
    try:
        with open(path, "rb") as handle:
            response = client.post("/upload", files={"file": handle})
        return response.raise_for_status().json()["url"]
    except FileNotFoundError as exc:
        raise UploadError(f"no file at {path!r}") from exc
    except httpx.HTTPStatusError as exc:
        raise UploadError(f"server returned {exc.response.status_code}") from exc
    except httpx.RequestError as exc:
        raise UploadError(f"network error calling {exc.request.url}") from exc
```

`httpx.HTTPStatusError` comes from `raise_for_status()` and has `.response`; `httpx.RequestError` covers transport
failures and has `.request`. Whether a failure is retried is decided in `python-resilience`, not here.

## Partial failures in a batch

One bad item must not abort a batch. Return both outcomes, keyed by input position, and let the caller decide.

```python
@dataclass
class BatchResult[T]:
    succeeded: dict[int, T] = field(default_factory=dict)
    failed: dict[int, Exception] = field(default_factory=dict)

    @property
    def all_succeeded(self) -> bool:
        return not self.failed


type Progress = Callable[[int, int, str], None]  # current, total, status


def process_batch[I, O](items: list[I], work: Callable[[I], O], on_progress: Progress | None = None) -> BatchResult[O]:
    result = BatchResult[O]()
    for index, item in enumerate(items):
        if on_progress:
            on_progress(index, len(items), f"processing item {index}")
        try:
            result.succeeded[index] = work(item)
        except Exception as exc:
            result.failed[index] = exc
    if on_progress:
        on_progress(len(items), len(items), "complete")
    return result


result = process_batch(items, convert)
if not result.all_succeeded:
    logger.warning("batch finished with %d failures at indexes %s", len(result.failed), sorted(result.failed))
```

- The caller must look at `failed`. A batch result nobody inspects is a swallowed exception.
- Progress is reported through an optional callback, so the loop knows nothing about a progress bar or a log.
- `except Exception` leaves `KeyboardInterrupt` and task cancellation alone. For a concurrent batch, catch inside
  each task as `python-async` shows and collect into the same result type.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-type-safety` (`.claude/skills/python-type-safety/`): load when modeling the domain types that boundary
  parsing produces, or typing a generic result.
- `python-resilience` (`.claude/skills/python-resilience/`): load when deciding which failures to retry, or adding
  timeouts and fallbacks.
- `python-configuration` (`.claude/skills/python-configuration/`): load when the input being validated is
  application settings or environment variables.
