# A SQLAlchemy persistence adapter

The SQLAlchemy form of the storage model, the repository, and the unit of work, on its asyncio extension. No
version is set for SQLAlchemy, and no database or driver is decided: the URL, and with it the driver, comes from
configuration and is never written into code. The code below was run on the current release on 2026-12-22; check
the documentation for the installed version.

`python-architecture-patterns` owns the general shape in its `references/persistence.md`: the ports (`UnitOfWork`,
`UserRepository`), the three mapper functions, the in-memory twin, and the rules. This file keeps its names and
shows only what SQLAlchemy changes. It lives under `adapters/` (`shop/adapters/persistence/` here, a placeholder
name) and is the only code that imports SQLAlchemy besides the wiring.

## Storage model

```python
class Base(DeclarativeBase):
    pass


class UserRow(Base):
    __tablename__ = "users"
    __table_args__ = (UniqueConstraint("email", name="users_email_key"),)

    id: Mapped[str] = mapped_column(primary_key=True)  # the domain's UUID; the store never assigns one
    email: Mapped[str]
    name: Mapped[str]
    created_at: Mapped[str]  # format_iso() text; python-timestamps explains why it does not sort by time
    is_active: Mapped[bool]
```

- A domain object is never a mapped class. `user_from_row`, `user_to_new_row`, and `apply_user_changes` are the
  only bridge.
- Name every constraint. The name is what the error translation below can recognize.

## Error translation

```python
# Keyed by text the driver puts in the error for a constraint this adapter declared.
CONSTRAINTS: dict[str, Callable[[Mapping[str, object]], ShopError]] = {
    "users_email_key": lambda values: EmailAlreadyExistsError(str(values.get("email", "unknown"))),
}


@contextmanager
def domain_errors(**known: object) -> Generator[None]:
    """Raise the domain error for a recognized constraint violation; let anything else through."""
    try:
        yield
    except IntegrityError as exc:  # sqlalchemy.exc
        values = {**exc.params, **known} if isinstance(exc.params, Mapping) else known
        for marker, build in CONSTRAINTS.items():
            if marker in str(exc.orig):
                raise build(values) from exc
        raise
```

- **Wrap every write boundary:** the add or change, the flush after it, and the commit. A constraint can fail at
  any of them, and a driver error must not reach a use case.
- **What it does not recognize propagates unchanged.** Never turn every `IntegrityError` into one domain error.
- **Two things here are driver-specific,** so write them against the chosen driver and prove them in
  `tests/integration/`: the text in `exc.orig` (some drivers give the constraint name, some the table and column),
  and `exc.params` (a mapping under a named parameter style, a tuple otherwise, which is why a caller passes what
  it knows).

## Repository and unit of work

```python
class SqlUserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_by_email(self, email: EmailAddress) -> User | None:
        row = await self._session.scalar(select(UserRow).where(UserRow.email == email.value))
        return user_from_row(row) if row else None

    async def save(self, user: User) -> None:
        row = await self._session.get(UserRow, str(user.id))
        with domain_errors(email=user.email.value):
            if row is None:
                self._session.add(user_to_new_row(user))
            else:
                apply_user_changes(user, row)
            await self._session.flush()  # fail here, where the value is known


class SqlUnitOfWork:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session  # opened for the request; not owned, so never closed here
        self._users = SqlUserRepository(session)

    @property
    def users(self) -> SqlUserRepository:
        return self._users

    async def commit(self) -> None:
        with domain_errors():
            await self._session.commit()

    async def rollback(self) -> None:
        await self._session.rollback()

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> None:
        await self.rollback()  # a no-op after commit; discards everything otherwise


@asynccontextmanager
async def open_unit_of_work(session_factory: async_sessionmaker[AsyncSession]) -> AsyncGenerator[SqlUnitOfWork]:
    async with session_factory() as session:  # opens and closes the session; never commits
        yield SqlUnitOfWork(session)
```

- **The use case commits.** Leaving the block any other way, by an exception or by not committing, rolls back.
  Nothing commits when the request ends.
- **`open_unit_of_work` is the session provider.** The lifespan binds it to the session factory with `partial` and
  puts it on the typed state; the HTTP provider enters it once per request. Do not use `session_factory.begin()`
  there: it commits on exit.
- **Open point:** whether the unit of work port is a Protocol or an abstract base class is not decided. This class
  conforms to the Protocol structurally and writes its own `__aexit__`. With a base class the rollback on exit
  would be inherited. Do not settle it in passing.
- After a flush fails, the session's transaction is inactive until `rollback()`. The exit above does that, so a
  use case that catches a domain error inside the block must leave the block before writing again.

## SQLAlchemy under asyncio

- `async_sessionmaker(engine, expire_on_commit=False)`, built once in the lifespan from the engine its connector
  factory opened. Not the stale `sessionmaker(class_=AsyncSession)`. Without `expire_on_commit=False`, reading an
  attribute after the commit triggers I/O.
- `select()` style only, never `session.query`: `await session.get(Row, key)`,
  `await session.scalar(select(Row).where(...))`, `(await session.scalars(select(Row))).all()`.
- Attribute access must not trigger a lazy load. Load relationships with `selectinload()`, or set `lazy="raise"`
  so a missed one fails loudly.
- One `AsyncSession` per request and per task. Never share one across the tasks of a `TaskGroup`.
- Leave `echo` off on the engine outside local debugging; it logs every statement and its parameters.

## Tests

Run `SqlUnitOfWork` in `tests/integration/` against the real database or an emulator of it, with the same
assertions as the in-memory twin (`python-testing` shows how to share them). Which emulator is open, because no
store is chosen. Add what only this adapter can show: the domain error carries the driver error as its
`__cause__`, a violation that surfaces only at commit is translated too, and an unrecognized `IntegrityError`
propagates.
