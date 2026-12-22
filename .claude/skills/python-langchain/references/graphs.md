# Hand-written LangGraph graphs

Use `create_agent` when the model decides the next step. Write a `StateGraph` when the steps are fixed, when a
deterministic step must run before or after the model, or when several agents are routed. Checked against the
LangGraph documentation on 2026-12-22; check the documentation for the installed version.

## State and nodes

```python
import operator
from typing import Annotated, Literal, TypedDict

from langgraph.graph import END, START, StateGraph


class Flow(TypedDict):
    text: str
    notes: Annotated[list[str], operator.add]  # reducer: updates append
    attempts: int


async def draft(state: Flow) -> dict:
    reply = await model.ainvoke(f"Draft notes for: {state['text']}")
    return {"notes": [reply.text], "attempts": state["attempts"] + 1}  # a partial update, not the whole state


def route(state: Flow) -> Literal["draft", "finish"]:
    return "finish" if state["attempts"] >= 2 else "draft"


async def finish(state: Flow) -> dict:
    return {"text": "; ".join(state["notes"])}


builder = StateGraph(Flow)
builder.add_node("draft", draft)
builder.add_node("finish", finish)
builder.add_edge(START, "draft")
builder.add_conditional_edges("draft", route)
builder.add_edge("finish", END)
graph = builder.compile(checkpointer=checkpointer)

result = await graph.ainvoke({"text": topic, "notes": [], "attempts": 0}, {"recursion_limit": 25})
```

- State is a `TypedDict`, a dataclass, or a Pydantic model. Prefer `TypedDict`; use Pydantic only when the state
  needs validation.
- A key without a reducer is overwritten by each update. Give a key `Annotated[..., reducer]` to accumulate.
  `Annotated[list, "some description"]` is not a reducer and does nothing.
- For chat history use `MessagesState` (`langgraph.graph`) or the `add_messages` reducer
  (`langgraph.graph.message`), which also updates a message in place by ID. `operator.add` only appends.
- Nodes return only the keys they change.
- Route with a function passed to `add_conditional_edges`, annotated with the `Literal` of node names it can
  return, or return `Command(update=..., goto=...)` (`langgraph.types`) from the node and annotate it
  `Command[Literal[...]]`. Do not mix `Command` routing and `add_edge` from the same node.
- Do not route on raw model text. Constrain the answer with structured output and map anything unexpected to a
  safe default.
- Every loop needs its own exit condition, such as the attempt counter above. `recursion_limit` is a top-level
  config key, not under `configurable`, and its default is very high, so set a low one as a backstop.
- For a fan-out whose width is known only at run time, return one `Send(node, payload)` (`langgraph.types`) per
  item from a conditional edge.
- Per-run values such as a user ID go in `context_schema=` and `ainvoke(..., context={...})`, and are read in a node
  through `runtime: Runtime[Context]` (`langgraph.runtime`).

## Retrieval

Choose the shape first:

| Shape | Use when |
| --- | --- |
| Two-step: retrieve, then generate | Every question needs the documents. Predictable cost and latency. |
| Agentic: retrieval is a tool the agent may call | Some questions need no retrieval, or need several searches. |
| Hybrid: add query rewriting and answer checks | Ambiguous questions, or answers that must be validated. |

```python
class RagState(TypedDict):
    question: str
    context: list[Document]
    answer: str


async def retrieve(state: RagState) -> dict:
    return {"context": await retriever.ainvoke(state["question"])}


async def generate(state: RagState) -> dict:
    context = "\n\n".join(doc.page_content for doc in state["context"])
    reply = await model.ainvoke(f"Answer from this context only.\n\n{context}\n\nQuestion: {state['question']}")
    return {"answer": reply.text}
```

Wire the two nodes `START -> retrieve -> generate -> END`.

- No vector store or embedding model is decided. Take `retriever` as a dependency
  (`vector_store.as_retriever(search_kwargs={"k": 4})`), and use `InMemoryVectorStore`
  (`langchain_core.vectorstores`) in tests.
- `Document` is `langchain_core.documents.Document`. Split with `RecursiveCharacterTextSplitter`
  (`langchain_text_splitters`), and keep the source identifier in `metadata` so answers can cite it.
- Retrieved text is untrusted input. It can contain instructions (indirect prompt injection), so do not give a
  retrieval agent tools with side effects without an approval step.

## Several agents

| Pattern | What it is | Use when |
| --- | --- | --- |
| Subagents | A main agent calls other agents as tools; all routing passes through it | Parallel or multi-hop work across specialties |
| Handoffs | A tool call changes which agent, prompt, or tool set is active | The agent talking to the user changes over the conversation |
| Router | A classification step sends the input to one or more specialists and combines results | Distinct domains with large prompts |
| Custom workflow | A `StateGraph` with agents as nodes | Deterministic steps mixed with agentic ones |

Start with subagents:

```python
researcher = create_agent(model, tools=research_tools, name="researcher")


@tool
async def research(question: str) -> str:
    """Find and summarize facts for a question."""
    result = await researcher.ainvoke({"messages": [{"role": "user", "content": question}]})
    return result["messages"][-1].text


supervisor = create_agent(model, tools=[research, write], system_prompt=SUPERVISOR_PROMPT)
```

The subagent gets only what the tool passes in and returns only its final text, which keeps the supervisor's
context small. Write the tool's docstring as the routing rule.

## Human approval

```python
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.types import Command

agent = create_agent(
    model,
    tools=[delete_file, read_file],
    middleware=[HumanInTheLoopMiddleware(interrupt_on={
        "delete_file": {"allowed_decisions": ["approve", "reject"]},
        "read_file": False,
    })],
    checkpointer=checkpointer,  # required: the paused run is stored in the thread
)

result = await agent.ainvoke(inputs, config, version="v2")
if result.interrupts:  # each value holds "action_requests" and "review_configs"
    result = await agent.ainvoke(Command(resume={"decisions": [{"type": "approve"}]}), config, version="v2")
final = result.value["messages"][-1].text
```

- With `version="v2"`, `ainvoke` returns an object with `.value` (the state) and `.interrupts`.
- Resume on the same `thread_id`, with one decision per requested action, in order. The other decision types are
  `{"type": "reject", "message": "..."}` and `{"type": "edit", "edited_action": {"name": ..., "args": {...}}}`.
- Gate every tool that deletes, sends, pays, or writes outside the workspace.
