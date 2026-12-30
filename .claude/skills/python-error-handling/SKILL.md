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
  - path: .reference/skills.sh/.agents/skills/python-error-handling
    date: 2026-12-30
    hash: 246e47db3ed293af1543effb244da86e6c666392d87ac15fd018eb8002fe2936
---

# Python error handling

Targets Python 3.14. Pydantic has no version target: the forms below are the current ones from
<https://docs.pydantic.dev/latest/>, so check them against the installed version. The decision is
`knowledge/decisions/2026-12-22-domain-models-and-errors.md`.

## Rules

- **Validate at the boundary, before any work.** A controller (request handler, CLI command, MCP tool, message
  consumer) turns its input into domain values first. Code behind the boundary trusts its types and does not
  re-validate.
- **Convert to domain types at the boundary**: a string to an `Enum`, raw fields to a frozen request through its
  `from_raw` constructor, timestamp text to a `ZonedDateTime` (`python-timestamps`). Nothing inside carries a raw
  string that stands for a choice.
- **Every error the project raises on purpose descends from one base class in `domain/errors.py`.** Subclass only
  for a case some caller handles differently. Never raise bare `Exception`. A built-in is raised only where a
  library's contract asks for one, such as `ValueError` inside a Pydantic validator.
- **An error takes the values that describe it, keeps them as attributes, and builds its own message.** A caller
  passes facts, never a preformatted string.
- **A programming error is a `RuntimeError` subclass outside that hierarchy,** for example a method called in a
  state that does not allow it. It is never mapped to a caller's mistake.
- **A validation error says where and why, not the offending value.** No secret and no payload goes into a
  message; messages reach logs.
- **A port's docstring names the errors its methods raise,** and the adapter translates the driver's or vendor's
  errors into them. Test each error path.
- **Catch only what you can handle, where you can handle it.** No bare `except:`, and no `except Exception: pass`.
  A broad `except Exception` is acceptable in two places: a per-item loop that records the failure, and a
  controller's outermost handler, which maps it through the table below.
- **Chain when translating**: `raise PublishFailedError(...) from exc`. Use `from None` only to hide a cause that
  is noise.
- **Log or raise, not both.** The driving adapter logs once, where it maps the error. Use standard-library
  `logging` with `%s` arguments; it accepts no extra keyword arguments.

## The hierarchy

```python
# --- shop_core/domain/errors.py
class ShopError(Exception):
    """Base class of every error the project raises on purpose."""


class InvalidInputError(ShopError):
    """A value from outside failed validation. Says where and why, never the value."""

    def __init__(self, field: str, reason: str) -> None:
        self.field = field
        self.reason = reason
        super().__init__(f"{field}: {reason}")


class EmailAlreadyExistsError(ShopError):
    def __init__(self, email: str) -> None:
        self.email = email
        super().__init__(f"a user with email {email} already exists")


class SessionStateError(RuntimeError):
    """A programming error: a method was called in a state that does not allow it."""

    def __init__(self, method: str, state: str) -> None:
        self.method = method
        self.state = state
        super().__init__(f"{method}() called while {state}")
```

- Set the attributes, then call `super().__init__(message)` with the built message, so `str(exc)` and logs work.
- Errors that only an adapter raises (a failed publish, a missing stored file) sit in `domain/errors.py` with the
  business rules. Moving them beside their port has not been decided.
- A boundary parser raises the same error a `from_raw` constructor would:

  ```python
  def parse_output_format(value: str) -> OutputFormat:  # OutputFormat is a StrEnum
      try:
          return OutputFormat(value.lower())
      except ValueError:
          raise InvalidInputError("format", f"must be one of {', '.join(OutputFormat)}") from None
  ```

## Errors to responses

Each driving adapter maps errors to its own responses in one module, with one ordered table. The first matching
row wins, so a subclass goes above its base. Anything not in the table is an internal error.

```python
# --- shop_server/errors.py
logger = logging.getLogger(__name__)

# (error, error code, public message). None: the error's own message is safe to show.
ERROR_TABLE: tuple[tuple[type[ShopError], str, str | None], ...] = (
    (InvalidInputError, "invalid_input", None),
    (EmailAlreadyExistsError, "already_exists", "that email is already registered"),
    (UserNotFoundError, "not_found", "no such user"),
)
INTERNAL_ERROR = ("internal_error", "internal error")


def to_response(exc: Exception) -> tuple[str, str]:
    for error_type, status, message in ERROR_TABLE:
        if isinstance(exc, error_type):
            logger.warning("rejected: %s", exc)
            return status, message or str(exc)
    logger.error("internal error", exc_info=exc)
    return INTERNAL_ERROR
```

- **A rejection that is the caller's doing logs one warning line with the reason. A failure on our side logs the
  traceback.** A `ShopError` with no row, a `RuntimeError`, and anything unexpected all take the second path.
- **A response never echoes the input, and an unexpected error returns a generic message.** The public message is
  fixed text from the table. Only an error whose own message holds no input, such as `InvalidInputError`, is shown
  as it is. Never send `str(exc)` of an arbitrary exception to a caller.
- The HTTP controllers have the same table with status codes, used by one exception handler (`python-fastapi`). Each
  other door, such as MCP, has its own. The tables are not shared: driving adapters do not import each other.
- `shop-cli` is a client of the server, so it maps responses, not these errors.
- Guard the order with a test: no row's class may be a subclass of an earlier row's class.

## Structured input with Pydantic

Pydantic stays in the controllers and the settings class; `domain` and `use_cases` never import it. Use a model
when an HTTP or JSON input has more than a couple of fields, then pass its fields to the request's `from_raw`.

```python
from typing import Self

from pydantic import BaseModel, Field, ValidationError, field_validator, model_validator


class CreateUserBody(BaseModel):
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
    body = CreateUserBody.model_validate(payload)
except ValidationError as exc:
    problems = exc.errors(include_input=False, include_url=False)
```

- `ValidationError` is imported from `pydantic`. A validator raises `ValueError`, never `ValidationError` itself, and
  not `assert`, which `python -O` removes.
- `@field_validator` goes above `@classmethod` and returns the value. A `mode="after"` model validator is an
  instance method that returns `self`. The stale `@validator` and `@root_validator` are not used.
- One `ValidationError` carries every field error, so a caller can fix several in one pass. Each entry of
  `errors()` has `type`, `loc`, `msg`, and, unless excluded, `input`. A model validator runs only when the fields
  pass, and its error has an empty `loc`.
- `errors()` and `str(exc)` include the rejected input. Pass `include_input=False` before a password or token can
  reach a log or a response.
- Do not let `ValidationError` cross into a use case. The controller answers it, or translates it and chains it.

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

- `python-architecture-patterns` (`.claude/skills/python-architecture-patterns/`): load when writing the `from_raw`
  constructors, the ports whose docstrings name these errors, or the adapter that translates driver errors.
- `python-fastapi` (`.claude/skills/python-fastapi/`): load when turning the error table into the HTTP exception
  handler.
- `python-timestamps` (`.claude/skills/python-timestamps/`): load when the input being parsed is a timestamp.
- `python-type-safety` (`.claude/skills/python-type-safety/`): load when modeling the domain types that boundary
  parsing produces, or typing a generic result.
- `python-resilience` (`.claude/skills/python-resilience/`): load when deciding which failures to retry, or adding
  timeouts and fallbacks.
- `python-configuration` (`.claude/skills/python-configuration/`): load when the input being validated is
  application settings or environment variables.
