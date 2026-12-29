# Domain-Driven Design: tactical patterns and context boundaries

The pattern names are Evans's. This file gives the Python shapes and the decisions. All of this code lives in
`shop_core.domain` unless a comment says otherwise, and imports only the standard library and Whenever.

## Value objects

Immutable, compared by value, and impossible to construct invalid.

```python
@dataclass(frozen=True, slots=True)
class Money:
    amount: int  # minor units, such as cents; never a float
    currency: str

    def __post_init__(self) -> None:
        if self.amount < 0:
            raise NegativeAmountError(self.amount)

    def __add__(self, other: Money) -> Money:
        if self.currency != other.currency:
            raise CurrencyMismatchError(self.currency, other.currency)
        return Money(self.amount + other.amount, self.currency)

    def __mul__(self, factor: int) -> Money:
        return Money(self.amount * factor, self.currency)


@dataclass(frozen=True, slots=True)
class Manifest:
    key: PurePosixPath
    _document: dict[str, object]

    @classmethod
    def from_raw(cls, key: str, document: Mapping[str, object]) -> Self:
        if not isinstance(document.get("title"), str):
            raise InvalidInputError("title", "must be a string")
        return cls(parse_key(key), copy.deepcopy(dict(document)))

    def to_document(self) -> dict[str, object]:
        return copy.deepcopy(self._document)
```

- `__post_init__` guards an invariant of a value the core builds itself, and raises a domain error
  (`python-error-handling`). A value built from outside data gets a `from_raw` constructor instead, as `Manifest`
  has. A frozen dataclass cannot assign in `__post_init__`; to normalize a field there, use
  `object.__setattr__(self, "value", cleaned)`.
- `Manifest` wraps a stored document: it copies the document on the way in and hands out copies, so no caller can
  change what the model was validated against.
- A type passed to `sum()` needs `__add__` and a start value of its own type.
- Wrap identifiers too (`CustomerId`, `Sku`) when two string IDs could be swapped by mistake.

## Aggregates

The root is the only object outside code may hold or change, and each method leaves the whole cluster valid.

```python
class Order:
    def __init__(self, id: UUID, customer_id: UUID, currency: str) -> None:
        self.id = id
        self.customer_id = customer_id  # a reference to another aggregate, never the object
        self.currency = currency
        self.status = OrderStatus.PENDING
        self._items: list[OrderItem] = []
        self._events: list[DomainEvent] = []

    @property
    def total(self) -> Money:
        return sum((item.subtotal() for item in self._items), Money(0, self.currency))

    def add_item(self, sku: Sku, unit_price: Money, quantity: int) -> None:
        if self.status is not OrderStatus.PENDING:
            raise OrderNotPendingError(self.id, self.status)
        self._items.append(OrderItem(sku, unit_price, quantity))

    def submit(self, now: ZonedDateTime) -> None:
        if self.status is not OrderStatus.PENDING:
            raise OrderNotPendingError(self.id, self.status)
        if not self._items:
            raise EmptyOrderError(self.id)
        self.status = OrderStatus.SUBMITTED
        self._events.append(OrderSubmitted(occurred_at=now, order_id=self.id, total=self.total))

    def pop_events(self) -> list[DomainEvent]:
        events, self._events = self._events, []
        return events
```

Objects that must be consistent in one transaction share an aggregate; those that can catch up later are separate
ones, joined by a domain event. A child that means nothing without its root is inside it, and an aggregate that
loads thousands of objects to change one is too large.

- Aggregates refer to each other by ID. `Customer` holds order IDs, or nothing, never `list[Order]`.
- A broken rule raises a domain error that carries the values (`OrderNotPendingError(self.id, self.status)`),
  never a bare `ValueError`.
- One repository port per aggregate root, with `find_by_id` and `save` for the whole aggregate, reached through the
  unit of work (`persistence.md`). No repository for a child entity.
- One transaction changes one aggregate. A change that spans two goes through an event.
- Logic that spans several entities and does no I/O (pricing across products) is a domain service: a plain class
  or function in `domain/` with no ports.

## Domain events and the outbox

Whether the project uses domain events and an outbox is not decided. This is the shape if it does.

An event is an immutable record of something that happened, named in the past tense.

```python
@dataclass(frozen=True, slots=True)
class DomainEvent:
    occurred_at: ZonedDateTime


@dataclass(frozen=True, slots=True)
class OrderSubmitted(DomainEvent):
    order_id: UUID
    total: Money
```

The aggregate is handed the time (`order.submit(now)`). An event never reads the clock itself, so no field has a
default. `python-timestamps` has the clock.

Publish with the Transactional Outbox pattern: the use case writes the aggregate and its events in one unit of
work, and a separate relay process reads the outbox and publishes to the broker.

```python
# --- shop_core/use_cases/place_order.py (the end of execute)
order.submit(self._clock())
async with self._uow:
    await self._uow.orders.save(order)
    await self._uow.outbox.add(order.pop_events())  # one row per event: its type name and its JSON
    await self._uow.commit()
```

- The outbox is a repository on the same unit of work, so both writes commit or neither does.
- Serialize with `dataclasses.asdict` and `json.dumps(..., default=str)`, not `event.__dict__`: a slotted class has
  none, and nested value objects become plain data. `str()` of a `ZonedDateTime` is its `format_iso()` text.
- Delivery is at least once. Every handler must be idempotent.
- Call `pop_events()` once, inside the unit of work. Publishing to a broker before the commit can announce a
  change that is then rolled back.

## Bounded contexts

The project is one context, held in `shop-core`; capability packages are not contexts. A second context is a
decision to record first. Name the relationship when two meet (Evans's context mapping: Open Host Service,
Anti-Corruption Layer, Shared Kernel, Conformist). The default toward a system the project does not own is an
Anti-Corruption Layer: a port that speaks the project's own value object, and an adapter that alone knows the
upstream's field names.

```python
# --- shop_core/domain/product.py
@dataclass(frozen=True, slots=True)
class Sku:
    value: str

    def __post_init__(self) -> None:
        if self.value in {"", ".", ".."}:  # quote() leaves dots, and ".." climbs out of the URL path
            raise InvalidInputError("sku", "not a product code")


@dataclass(frozen=True, slots=True)
class ProductSnapshot:
    sku: Sku
    name: str
    unit_price: Money


# --- shop_core/domain/ports.py
class CatalogClient(Protocol):
    async def get_product_snapshot(self, sku: Sku) -> ProductSnapshot:
        """Fetch the product as it is now.

        Raises:
            UnknownProductError: The catalog has no such product.
            CatalogUnavailableError: The call failed or the reply was unusable.
        """
        ...


# --- shop_catalog_http/client.py
class CatalogHttpClient:
    def __init__(self, session: aiohttp.ClientSession) -> None:
        self._session = session  # opened by a connector factory, with base_url and timeout set there

    async def get_product_snapshot(self, sku: Sku) -> ProductSnapshot:
        try:
            async with self._session.get(f"products/{quote(sku.value, safe='')}") as response:
                if response.status == 404:
                    raise UnknownProductError(sku)
                response.raise_for_status()
                data = await response.json()
            return ProductSnapshot(
                sku=sku,
                name=data["title"],  # the catalog calls it "title"
                unit_price=Money(data["price_cents"], data["currency_code"]),
            )
        except (aiohttp.ClientError, TimeoutError, ValueError, KeyError, TypeError) as exc:
            raise CatalogUnavailableError(sku) from exc
```

- aiohttp's `total` timeout raises `TimeoutError`, which is not an `aiohttp.ClientError`: catch both.
- The test double for the port is a class holding a `dict[Sku, ProductSnapshot]`. The adapter itself is tested
  against an HTTP emulator (`python-testing`).
- Retries and timeouts for this client belong to `python-resilience`.
