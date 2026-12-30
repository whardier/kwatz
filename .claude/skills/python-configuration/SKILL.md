---
name: python-configuration
description: >
  Load when adding or changing application settings: reading environment variables, a pydantic-settings class, .env
  files, secrets, per-environment values, or startup failure on bad configuration. Covers typed settings that fail
  fast and keep secrets out of output. Not for validating request or user input (python-error-handling).
sources:
  - path: .reference/skills.sh/.agents/skills/python-configuration
    date: 2026-12-22
    hash: ecc7b745bf5169e8ca9c34c336a03caf28ed2ef017bb17cedb0d0248988c6b1c
  - path: .reference/skills.sh/.agents/skills/python-configuration
    date: 2026-12-30
    hash: ecc7b745bf5169e8ca9c34c336a03caf28ed2ef017bb17cedb0d0248988c6b1c
---

# Python configuration

Targets Python 3.14. pydantic-settings has no version target: the forms below are current in
<https://docs.pydantic.dev/latest/concepts/pydantic_settings/>, so check them against the installed version.

## Rules

- Every value that differs between environments comes from the environment: URLs, credentials, limits, feature
  flags. None is written in code, and the same image runs everywhere.
- One settings class parses and validates all of it at startup. No `os.getenv()` elsewhere in the code.
- The class lives in `shop-server`: `shop_server/settings.py`. Only the wiring and the entry point there read it,
  and they pass values in. `shop-core` and the capability packages cannot import it: the import contracts in
  `python-architecture-patterns` fail the commit. No contract stops a controller beside it from doing so.
- A missing or invalid value stops the process at startup with a message that names the setting. It does not
  surface later as `None` in the middle of a request.
- Defaults make local development work. A secret never has a default.
- A secret is typed `SecretStr`, is never logged or printed, and is never committed.
- Document every variable in the README. The settings class is the source for that list.

## The settings class

```python
class Environment(StrEnum):
    LOCAL = "local"
    STAGING = "staging"
    PRODUCTION = "production"


class Upstream(BaseModel):
    url: str = "http://localhost:8080"
    timeout_seconds: float = 10.0
    token: SecretStr


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="KWATZ_",
        env_file=".env",
        env_nested_delimiter="__",
        secrets_dir="/run/secrets",
    )

    environment: Environment = Environment.LOCAL
    debug: bool = False
    max_connections: int = Field(default=100, ge=1)
    allowed_hosts: Annotated[list[str], NoDecode] = []
    api_key: SecretStr  # required: a secret has no default
    upstream: Upstream
    replica_url: str | None = None

    @field_validator("allowed_hosts", mode="before")
    @classmethod
    def split_hosts(cls, value: object) -> object:
        if isinstance(value, str):
            return [host.strip() for host in value.split(",") if host.strip()]
        return value

    @computed_field
    @property
    def is_production(self) -> bool:
        return self.environment is Environment.PRODUCTION

    @model_validator(mode="after")
    def check_replica(self) -> Self:
        if self.replica_url == self.upstream.url:
            raise ValueError("replica_url must differ from upstream.url")
        return self
```

Imports: `BaseSettings`, `SettingsConfigDict`, and `NoDecode` from `pydantic_settings`; the rest from `pydantic`.

- **Names.** A field maps to the prefix plus its name, case-insensitive: `api_key` reads `KWATZ_API_KEY`. Do not
  add `Field(alias="API_KEY")` to name the variable: an alias bypasses `env_prefix`, so the prefixed variable is
  silently ignored. One prefix per application keeps its variables together and apart from others.
- **Config.** Use `SettingsConfigDict(...)`, not a plain dictionary and not the stale inner `class Config:`.
- **Coercion.** `"true"`, `"1"`, and `"yes"` become `True`, and numeric strings become numbers. An invalid value is
  an error, not a silent default.
- **Lists and dictionaries** are parsed as JSON: `KWATZ_ALLOWED_HOSTS='["a","b"]'`. A comma-separated value needs
  `Annotated[..., NoDecode]` plus the `mode="before"` validator shown. Without `NoDecode`, the JSON parse fails with
  `SettingsError` before the validator runs.
- **Nested groups.** A group is a `BaseModel`, not a `BaseSettings`. With `env_nested_delimiter="__"`,
  `KWATZ_UPSTREAM__TOKEN` sets `upstream.token`.
- **Environments.** One class for all of them. Behavior that differs reads a field or a property such as
  `is_production`; there is no settings subclass per environment and no value chosen by `if` in code.
- **Cross-field rules** go in a `mode="after"` model validator that returns `self`.

## Fail fast, without leaking

```python
@lru_cache
def get_settings() -> Settings:
    try:
        return Settings()
    except ValidationError as exc:
        lines = [
            f"  {'.'.join(map(str, error['loc'])) or 'settings'}: {error['msg']}"
            for error in exc.errors(include_input=False)
        ]
        sys.exit("Configuration error:\n" + "\n".join(lines))
```

- Call `get_settings()` once in the entry point, before anything else starts, so a bad value stops the process there.
- Print the location and message only. `print(exc)` and `str(exc)` include the rejected input, which for a
  malformed credential is the credential.
- `loc` holds the field name (`api_key`), not the variable name. The prefix and uppercase are the reader's to add.
- A function with `lru_cache` gives one instance without work at import time, and a test can call
  `get_settings.cache_clear()`.
- The entry point passes `Settings` to the connector factories and the composition root, which sit beside it in
  `shop-server`. An adapter or a use case is given the values or the client it needs, never the settings
  object.

## Sources and precedence

Highest first: constructor arguments, environment variables, the `.env` file, files in `secrets_dir`, defaults.

- **`.env`** is for local development and is listed in `.gitignore`. Commit a `.env.example` with names and no
  values. A real environment variable overrides it. Every key in the file must belong to the settings class: an
  unknown key is an error because extra input is forbidden by default. Set `extra="ignore"` only when the file is
  shared with other tools.
- **Secret files.** In a container, mount secrets as files instead of passing them as environment variables.
  `secrets_dir` reads one file per field, named like the variable in lowercase with the prefix:
  `/run/secrets/kwatz_api_key`. A missing directory raises a `UserWarning`, not an error, so a required secret
  still fails as "Field required".
- **Tests** build settings directly, or set variables with `monkeypatch.setenv`:
  `Settings(_env_file=None, _secrets_dir=(), api_key="test", upstream={"token": "t"})`. `_env_file=None` keeps a
  developer's `.env` out of the test, and `_secrets_dir=()` avoids the missing-directory warning, which a test run
  that turns warnings into errors would fail on.

## Secrets

- `SecretStr` prints as `**********` in `repr`, logs, and `model_dump()`. Call `.get_secret_value()` at the single
  place that hands the value to a client.
- Do not log the settings object field by field, build a URL containing a password into a log line, or put a
  secret in an exception message.
- To see which variables are set, print names only:

  ```bash
  env | grep -o '^KWATZ_[A-Za-z0-9_]*'
  ```

- A secret that reached Git history is compromised. Rotate it; deleting the commit is not enough.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-error-handling` (`.claude/skills/python-error-handling/`): load when validating request or user input,
  or for validator and `ValidationError` details.
- `python-testing` (`.claude/skills/python-testing/`): load when testing code that reads settings or environment
  variables.
- `python-fastapi` (`.claude/skills/python-fastapi/`): load when the HTTP lifespan builds the settings and opens
  the connectors.
- `python-architecture-patterns` (`.claude/skills/python-architecture-patterns/`): load when writing a connector
  factory or the composition root that reads the settings.
