---
name: python-langchain
description: >
  Load when building an LLM agent or workflow with LangChain or LangGraph: create_agent, tools, state, checkpointers
  and memory, streaming, retrieval graphs, multi-agent routing, or testing an agent with a fake model. Covers
  construction and wiring. Not for evaluation loops, rubrics, or LLM judges (agentic-eval).
sources:
  - path: .reference/skills.sh/.agents/skills/langchain-architecture
    date: 2026-12-22
    hash: d608ed5649fb5aff04144e3190b237120779a6adcc2d363aa0ab1ec30c0508cf
  - path: .reference/skills.sh/.agents/skills/langchain-architecture
    date: 2026-12-30
    hash: 1950e48184b3c51cacfadc0bc0e16e21238f3eedcbace6c50c5052777d208191
---

# LangChain and LangGraph agents

Targets Python 3.14. No version is set for LangChain or LangGraph: the API below was checked against
<https://docs.langchain.com/> on 2026-12-22 and run against the then-current releases. Both libraries move quickly,
so check the documentation for the installed version before relying on a detail.

No model provider, vector store, checkpoint database, or tracing backend is decided for the project. Examples keep
those behind configuration.

Read `references/graphs.md` when writing a `StateGraph` by hand: a fixed multi-step workflow, a retrieval graph,
multi-agent routing, or a human approval step.

## Packages

`uv add langchain langgraph`, plus one provider integration (for Claude, `langchain-anthropic`). Text splitters are
in `langchain-text-splitters`. Import from the `langchain` namespace first: `langchain.agents`, `langchain.tools`,
`langchain.messages`, `langchain.chat_models`, `langchain.embeddings`.

Stale forms to reject:

- `langgraph.prebuilt.create_react_agent` is deprecated. Use `langchain.agents.create_agent`; its `prompt` argument
  is now `system_prompt`, and model hooks are now middleware.
- `ConversationBufferMemory`, `ConversationSummaryMemory`, and the other `Conversation*Memory` classes, `LLMChain`,
  and `ConversationChain` are legacy. They are not in `langchain`; they live in `langchain-classic`. Conversation
  memory is a checkpointer.
- `message.text` is a property, not the method `message.text()`.

## Model

Read the model from configuration as a `provider:model-id` string and pass it to `create_agent`, or build the
object with `init_chat_model` when it needs parameters. Do not write a model ID into code; for Claude, take a
current ID from <https://platform.claude.com/docs/en/about-claude/models/overview>.

```python
from langchain.chat_models import init_chat_model

model = init_chat_model(settings.agent_model, timeout=30, max_tokens=2000)  # for example "anthropic:<model-id>"
```

The provider's API key comes from the environment (`ANTHROPIC_API_KEY` for Claude), never from code. Chat models
retry on their own (`max_retries`), so do not wrap the call in a second retry layer.

## Agent

```python
from langchain.agents import AgentState, create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver


@tool
def search_database(query: str) -> str:
    """Search the internal database for records matching the query."""
    return run_search(query)


class State(AgentState):  # a TypedDict; create_agent does not accept Pydantic models or dataclasses as state
    user_id: str


agent = create_agent(
    model=settings.agent_model,
    tools=[search_database],
    system_prompt="Answer from the database. Say so when it has no answer.",
    state_schema=State,
    checkpointer=InMemorySaver(),
)

config = {"configurable": {"thread_id": "user-123"}}
result = await agent.ainvoke({"messages": [{"role": "user", "content": question}], "user_id": "u1"}, config)
answer = result["messages"][-1].text
```

- The tool's name, type hints, and docstring are its schema: the model sees all three. Pass
  `@tool(args_schema=SomeModel)` for inputs that need a Pydantic model. `@tool` works on `async def` too.
- A tool that needs state, per-run context, the store, or a progress writer takes a `runtime: ToolRuntime`
  parameter (`from langchain.tools import ToolRuntime`); the model does not see it.
- Handle tool failures in one place with `@wrap_tool_call` middleware that returns a `ToolMessage`, not with
  `try` blocks that return error strings from every tool.
- For typed output pass `response_format=SomeModel` and read `result["structured_response"]`.
- Cross-cutting behavior is middleware from `langchain.agents.middleware`: `SummarizationMiddleware`,
  `HumanInTheLoopMiddleware`, `@before_model`, `@wrap_tool_call`, `@dynamic_prompt`.
- The agent's graph nodes are named `model` and `tools`. Code that filters stream output on the old `agent` name
  is stale.

## Memory and checkpointing

- **Short-term memory is the checkpointer plus `thread_id`.** Each `thread_id` is one conversation; the same ID
  resumes it. Without a checkpointer, every call starts empty. Derive the ID from an authenticated identity, since
  anyone who can name a thread can read it.
- `InMemorySaver` is for tests and local runs. A deployed agent uses a database-backed saver from a
  `langgraph-checkpoint-*` package; none is chosen yet. Those savers are context managers and need a one-time
  `setup()`: `with PostgresSaver.from_conn_string(uri) as checkpointer:`, with the URI from configuration. Do not
  assign the return value of `from_conn_string` directly.
- **Bound the history.** Add `SummarizationMiddleware(model=..., trigger=("tokens", 4000), keep=("messages", 20))`,
  or trim in a `@before_model` hook. An unbounded thread eventually overflows the context window.
- **Long-term memory across threads is a store**, passed as `store=` and read in tools through `runtime.store`.
  `InMemoryStore` (`langgraph.store.memory`) is the test double.
- Inspect a thread with `await agent.aget_state(config)`.

## Streaming

```python
async for part in agent.astream(
    {"messages": [{"role": "user", "content": question}]},
    config,
    stream_mode=["updates", "messages", "custom"],
    version="v2",
):
    if part["type"] == "messages":
        token, metadata = part["data"]  # metadata["langgraph_node"] names the node
        send(token.text)
    elif part["type"] == "updates":
        for node, update in part["data"].items(): ...
    elif part["type"] == "custom":
        send_progress(part["data"])
```

- `updates` yields state changes after each step, `messages` yields `(token, metadata)` from model calls, and
  `custom` yields whatever a tool writes with `get_stream_writer()` (`langgraph.config`) or `runtime.stream_writer`.
- Pass `version="v2"`: every part is a dict with `type`, `ns`, and `data`. The default is still `v1`, where several
  modes yield `(mode, data)` tuples and one mode yields the bare payload.
- Pass `subgraphs=True` to receive tokens from an agent nested inside another graph, and give each agent a `name`
  to tell them apart.

## Tracing and callbacks

No tracing backend is decided, so no skill treats one as the standard. LangSmith tracing turns on through the
`LANGSMITH_TRACING` and `LANGSMITH_API_KEY` environment variables and sends prompts and outputs to that service;
do not enable it without a decision. `python-opentelemetry` covers the project's instrumentation.

For local hooks, subclass `AsyncCallbackHandler` (`langchain_core.callbacks`), implement the events needed
(`on_chat_model_start`, `on_llm_end`, `on_tool_start`), and pass it per call: `config={"callbacks": [handler]}`. Log
with the standard `logging` module, and do not log message content at info level.

## Throughput

- Build the model, embeddings, and store clients once and reuse them; do not construct them per request.
- Run many inputs with `model.batch(inputs, config={"max_concurrency": 5})`. In hand-written fan-out use
  `asyncio.TaskGroup` with a semaphore, not unbounded `gather`.
- Throttle with `InMemoryRateLimiter` (`langchain.rate_limiters`) passed as `rate_limiter=`. It limits request
  count, not tokens.
- Set `timeout` and `max_tokens` on every model. Response caching needs a cache backend, and none is chosen.

## Testing

Never call a real model in a unit test, and do not patch `ainvoke`. Script the turns with a fake model:

```python
from langchain.messages import AIMessage, ToolCall
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel


class FakeToolCallingModel(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):  # create_agent calls this; the base fake does not implement it
        return self


model = FakeToolCallingModel(messages=iter([
    AIMessage(content="", tool_calls=[ToolCall(name="search_database", args={"query": "python"}, id="call_1")]),
    AIMessage(content="Found it."),
]))
agent = create_agent(model, tools=[search_database], checkpointer=InMemorySaver())
```

- Each model call consumes one scripted message, so build the fake in a function-scoped fixture.
- Assert on the trajectory (`[m.type for m in result["messages"]]` is `human, ai, tool, ai`), not on wording.
- Test memory with two calls on one `thread_id` and a check that the second sees the first.
- The fake streams text only. With `stream_mode="messages"` a scripted tool call is lost, so test tool loops with
  `ainvoke` or `stream_mode="updates"`.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `agentic-eval` (`.claude/skills/agentic-eval/`): load when adding an evaluate and refine loop, a rubric, or an
  LLM judge around an agent's output.
- `python-async` (`.claude/skills/python-async/`): load when fanning out model calls or adding timeouts.
- `python-configuration` (`.claude/skills/python-configuration/`): load when adding the model name or an API key
  to settings.
- `python-opentelemetry` (`.claude/skills/python-opentelemetry/`): load when adding traces or metrics around agent
  calls.
- `python-testing` (`.claude/skills/python-testing/`): load when setting up async tests and fixtures for an agent.
- `python-resilience` (`.claude/skills/python-resilience/`): load when deciding which single layer retries a
  failing model or tool call.
