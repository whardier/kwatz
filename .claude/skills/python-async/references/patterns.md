# Python async: worked patterns

Four shapes that are easy to get subtly wrong. The rules they rely on are in `SKILL.md`.

## Producer and consumer pipeline

A bounded queue gives backpressure: `put` waits when the consumers fall behind. `Queue.shutdown()` ends the
consumers without sentinel values and without cancelling them.

```python
async def pipeline(items: list[int], workers: int = 3) -> None:
    queue: asyncio.Queue[int] = asyncio.Queue(maxsize=10)

    async def consume() -> None:
        while True:
            try:
                item = await queue.get()
            except asyncio.QueueShutDown:
                return
            try:
                await handle(item)
            finally:
                queue.task_done()

    async with asyncio.TaskGroup() as tg:
        for _ in range(workers):
            tg.create_task(consume())
        for item in items:
            await queue.put(item)
        queue.shutdown()
```

- After `shutdown()`, `put` raises `QueueShutDown` at once, and `get` raises it when the queue is empty, so
  queued items are still processed. `shutdown(immediate=True)` discards them.
- Always set `maxsize`. An unbounded queue hides a slow consumer until memory runs out.
- Call `task_done()` in `finally`, once per `get`, or `queue.join()` never returns.
- An exception in `handle` cancels the whole group. Catch inside the loop to keep the other consumers working.

## Batches

Process a large input in fixed-size slices, each inside its own task group, when the downstream system limits how
much may be in flight at once and a semaphore alone is not enough (for example a bulk API with a batch size).

```python
async def process_in_batches(items: list[str], size: int = 10) -> list[str]:
    results: list[str] = []
    for batch in itertools.batched(items, size, strict=False):
        async with asyncio.TaskGroup() as tg:
            tasks = [tg.create_task(process(item)) for item in batch]
        results.extend(task.result() for task in tasks)
    return results
```

A batch waits for its slowest item. For steady throughput, prefer the semaphore fan-out in `SKILL.md`.

## Pagination with an async generator

```python
async def pages(session: aiohttp.ClientSession, first: URL) -> AsyncIterator[list[dict[str, object]]]:
    url: URL | None = first
    while url is not None:
        async with session.get(url) as response:
            response.raise_for_status()
            body = await response.json()
            current = response.url
        yield body["items"]
        url = current.join(URL(body["next"])) if body.get("next") else None
        if url is not None and url.origin() != first.origin():
            raise ValueError("next page is on another origin")


async with contextlib.aclosing(pages(session, URL("https://api.example.com/items"))) as stream:
    async for page in stream:
        ...
```

- Annotate an async generator as `AsyncIterator[T]` from `collections.abc`.
- `aclosing` matters when the consumer stops early; it closes the generator at that point.
- The generator fetches one page at a time. Do not collect every page into a list before yielding. Yielding
  outside the response block frees the connection while the consumer works.
- `next` is input from outside, and a session's default headers, credentials among them, go to whatever host an
  absolute URL names. Keep the origin check. `first` must be absolute.
- `URL` is `yarl.URL`. Declare `yarl` as a dependency where you import it.

## Broadcast to many connections

Sending to every client with one task group means a single dead connection cancels the rest. Isolate each send,
bound it, and drop the connections that fail.

```python
async def broadcast(clients: set[Connection], message: str, per_send: float = 5.0) -> None:
    async def send(conn: Connection) -> Connection | None:
        try:
            async with asyncio.timeout(per_send):
                await conn.send(message)
        except (TimeoutError, OSError):
            return conn
        return None

    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(send(conn)) for conn in clients]
    clients.difference_update(task.result() for task in tasks)
```

- Register a connection when its handler starts and remove it in `finally`, so a failed handler cannot leak it.
- Iterate a snapshot (`list(clients)`) if a handler can add or remove connections while a broadcast is running.
  The example builds its task list before the first `await`, which is such a snapshot.
- `OSError` stands for the transport's own error type. Catch the one your connection library raises.
