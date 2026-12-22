# Domain-Driven Design: tactical patterns and context boundaries

The pattern names are Evans's. This file gives the Python shapes and the decisions. All of this code lives in
`domain/` unless a comment says otherwise, and imports nothing outside the standard library.

## Value objects

Immutable, compared by value, and impossible to construct invalid.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Money:
    amount: int  # minor units, such as cents; never a float
    currency: str

    def __post_init__(self) -> None:
        if self.amount < 0:
            raise ValueError("amount cannot be negative")

    def __add__(self, other: Money) -> Money:
        if self.currency != other.currency:
            raise ValueError("currency mismatch")
        return Money(self.amount + other.amount, self.currency)

    def __mul__(self, factor: int) -> Money:
        return Money(self.amount * factor, self.currency)
```

- Validate in `__post_init__`. A frozen dataclass cannot assign there; to normalize a field, use
  `object.__setattr__(self, "value", cleaned)`.
- Define operators (`__add__`), not named methods, if the type will be passed to `sum()`. Give `sum()` a start
  value of the same type: `sum(subtotals, Money(0, currency))`.
- Wrap identifiers too (`CustomerId`, `Sku`) when two string IDs could be swapped by mistake.

## Aggregates

The root is the only object outside code may hold or change, and each method leaves the whole cluster valid.

```python
class Order:
    def __init__(self, id: str, customer_id: str, currency: str) -> None:
        self.id = id
        self.customer_id = customer_id  # a reference to another aggregate, never the object
        self.currency = currency
        self.status = OrderStatus.PENDING
        self._items: list[OrderItem] = []
        self._events: list[DomainEvent] = []

    @property
    def total(self) -> Money:
        return sum((item.subtotal() for item in self._items), Money(0, self.currency))

    def add_item(self, sku: str, unit_price: Money, quantity: int) -> None:
        if self.status is not OrderStatus.PENDING:
            raise ValueError("cannot modify a submitted order")
        self._items.append(OrderItem(sku, unit_price, quantity))

    def submit(self) -> None:
        if self.status is not OrderStatus.PENDING:
            raise ValueError("order already submitted")
        if not self._items:
            raise ValueError("cannot submit an empty order")
        self.status = OrderStatus.SUBMITTED
        self._events.append(OrderSubmitted(order_id=self.id, total=self.total))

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
- One repository per aggregate root, with `find_by_id` and `save` for the whole aggregate. No repository for a
  child entity.
- One transaction changes one aggregate. A change that spans two goes through an event.
- Logic that spans several entities and does no I/O (pricing across products, for example) is a domain service: a
  plain class or function in `domain/` with no ports. Onion Architecture names this layer; in Clean terms it sits
  with the entities.

## Domain events and the outbox

An event is an immutable record of something that happened, named in the past tense.

```python
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime


@dataclass(frozen=True, kw_only=True)
class DomainEvent:
    occurred_at: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass(frozen=True, kw_only=True)
class OrderSubmitted(DomainEvent):
    order_id: str
    total: Money
```

`kw_only=True` lets a subclass add required fields after the base class's defaulted one.

Publish with the Transactional Outbox pattern: the use case writes the aggregate and its events in one database
transaction, and a separate relay process reads the outbox table and publishes to the broker.

```python
# --- use_cases/place_order.py (the end of execute)
order.submit()
async with self._uow.transaction() as tx:
    await self._orders.save(order, tx)
    await self._outbox.add(tx, order.pop_events())  # one row per event: type name, json.dumps(asdict(event))
```

- The repository port takes the open transaction, so both writes commit or neither does. The transaction type is
  a port too; no driver is chosen, so none is shown.
- Serialize with `dataclasses.asdict` and `json.dumps(..., default=str)`, not `event.__dict__`, so nested value
  objects become plain data.
- Delivery is at least once. Every handler must be idempotent.
- Call `pop_events()` once, inside the transaction. Publishing to a broker before the commit can announce a
  change that is then rolled back.

## Bounded contexts

Each context has its own model and its own package tree; the same word can mean different things in two of them.
Name the relationship when two contexts meet (Evans's context mapping):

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
@dataclass(frozen=True)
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
        self._http = http  # created by the composition root with base_url and timeout set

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
