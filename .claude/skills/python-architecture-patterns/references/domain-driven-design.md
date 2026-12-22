# Domain-Driven Design: tactical patterns and context boundaries

The pattern names are Evans's. This file gives the Python shapes and the decisions. All of this code lives in
`domain/` unless a comment says otherwise, and imports only the standard library and Whenever.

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

    @property
    def title(self) -> str:
        return str(self._document["title"])

    def to_document(self) -> dict[str, object]:
        return copy.deepcopy(self._document)
```

- `__post_init__` guards an invariant of a value the core builds itself, and raises a domain error
  (`python-error-handling`). A value built from outside data gets a `from_raw` constructor instead, as `Manifest`
  has. A frozen dataclass cannot assign in `__post_init__`; to normalize a field there, use
  `object.__setattr__(self, "value", cleaned)`.
- `Manifest` wraps a stored document: it copies the document on the way in and hands out copies, so no caller can
  change what the model was validated against.
- Define operators (`__add__`), not named methods, if the type will be passed to `sum()`. Give `sum()` a start
  value of the same type: `sum(subtotals, Money(0, currency))`.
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

Choosing the boundary:

| Question | Decision |
| --- | --- |
| Must these objects be consistent in the same transaction? | Same aggregate. |
| Can they be consistent a moment later? | Separate aggregates, synchronized by a domain event. |
| Does one object control access to the others? | It is the root. |
| Is the child meaningless without the root? | The child is inside the aggregate. |
| Does changing one thing load thousands of objects? | The aggregate is too large. Split it. |

- Aggregates refer to each other by ID. `Customer` holds order IDs, or nothing, never `list[Order]`.
- A broken rule raises a domain error that carries the values (`OrderNotPendingError(self.id, self.status)`),
  never a bare `ValueError`.
- One repository port per aggregate root, with `find_by_id` and `save` for the whole aggregate, reached through the
  unit of work (`persistence.md`). No repository for a child entity.
- One transaction changes one aggregate. A change that spans two goes through an event.
- Logic that spans several entities and does no I/O (pricing across products, for example) is a domain service: a
  plain class or function in `domain/` with no ports. Onion Architecture names this layer; in Clean terms it sits
  with the entities.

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
# --- shop/use_cases/place_order.py (the end of execute)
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

The project is one context in one import package. A second context is a decision to record first. Each context
then has its own model and its own four layers; the same word can mean different things in two of them. Name the
relationship when two contexts meet (Evans's context mapping):

| Relationship | Use when |
| --- | --- |
| Open Host Service | One upstream context serves a stable API to many downstream contexts. |
| Anti-Corruption Layer | The downstream context translates the upstream model into its own. The default. |
| Shared Kernel | Two contexts share a small sub-model (`Money`) that both teams change together. Use sparingly. |
| Conformist | The downstream context adopts the upstream model as it is. A last resort. |

An Anti-Corruption Layer is a port plus an adapter. The port speaks the downstream context's own value object;
the adapter is the only place that knows the upstream field names.

```python
# --- ordering/domain/product_snapshot.py
@dataclass(frozen=True, slots=True)
class ProductSnapshot:
    sku: str
    name: str
    unit_price: Money
    available: bool


# --- ordering/domain/ports.py
class CatalogClient(Protocol):
    async def get_product_snapshot(self, sku: str) -> ProductSnapshot: ...


# --- ordering/adapters/catalog_http_client.py
class CatalogHttpClient:
    def __init__(self, http: httpx.AsyncClient) -> None:
        self._http = http  # opened by a connector factory, with base_url and timeout set there

    async def get_product_snapshot(self, sku: str) -> ProductSnapshot:
        response = await self._http.get(f"/products/{sku}")
        response.raise_for_status()
        data = response.json()
        return ProductSnapshot(
            sku=data["sku"],
            name=data["title"],  # the catalog context calls it "title"
            unit_price=Money(data["price_cents"], data["currency_code"]),
            available=data["stock_count"] > 0,
        )
```

- `ordering` never imports from `catalog`. It copies what it needs into the snapshot at order time.
- The test double is a class holding a `dict[str, ProductSnapshot]`. No HTTP is involved.
- Check the httpx documentation for the installed version. Retries and timeouts for this client belong to
  `python-resilience`.
