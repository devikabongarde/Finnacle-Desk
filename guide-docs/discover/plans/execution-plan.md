# Execution plan – Module 3b: The guard and the agent

## Files that change
| File | What changes |
|---|---|
| `guard.py` | Body of `refusal_for()` filled in — nothing else in the file changes |
| `agent.py` | Body of `answer()` filled in — imports added, `MAX_AI_CALLS` constant stays — nothing else changes |

## Files that do NOT change
`model_tools.py`, `mcp_runtime.py`, `handler.py`, `main.py`, `ask.py`, `check.py`, `gemini_client.py`, `handbook_search.py`, `finnacle_mcp_server/server.py`, `tests/test_module3b.py`, `pyproject.toml`, and all data files.

## Work, in order

### `guard.py` — `refusal_for()`

**Step 1 — Find staff IDs in the message**
Use `re.findall(r'\b[Ee]\d{3}\b', text)` to extract all staff IDs (case-insensitive: E012, e012, etc.). The word boundary `\b` prevents matching "E" in unrelated words.

**Step 2 — Check if any ID is not the asker's**
Convert `asker_id` to uppercase for comparison. For each found ID, convert to uppercase and compare. If any ID != asker's ID (after both uppercased), return `{"title": "Access denied", "reason": "You can only view your own claims."}`.

**Step 3 — Return None if no other IDs found**
If the loop completes without finding other IDs (empty list, or only the asker's own ID), return `None`.

---

### `agent.py` — `answer()`

**Step 4 — Import LangGraph**
Add imports at the top: `from langgraph.graph import StateGraph, END` and `from typing import TypedDict`.

**Step 5 — Define the state TypedDict**
```python
class AgentState(TypedDict):
    conversation: list
    steps: list
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list
    reply: str
    done: bool
```

**Step 6 — Define the model node**
Async function `model_node(state: AgentState)` that:
- Calls `tools = await model_tools.list_tools(session)` once
- Calls `result = await model_tools.call_model(state["conversation"], tools)`
- Appends `result["content"]` to `state["conversation"]`
- Increments `state["ai_calls"]` by 1
- Adds tokens: `state["input_tokens"] += result["usage_metadata"]["input_tokens"]` (and same for output/total)
- Appends `model_tools.ai_step(state["ai_calls"], result)` to `state["steps"]`
- If `result["text"]`, sets `state["reply"] = result["text"]`
- Returns `state`

**Step 7 — Define the tool node**
Async function `tool_node(state: AgentState)` that:
- Gets the last model message's tool_calls (extract from `state["conversation"][-1].parts`)
- For each `call`: 
  - Tries `result = await model_tools.call_tool(session, call.name, call.args, asker_id)`
  - Catches exceptions and stores them: `result = exception`
  - Appends `{"name": call.name, "data": result}` to `state["tool_results"]`
  - Appends `model_tools.tool_step(call.name, result, 0.1)` to `state["steps"]`
- Builds `calls_and_results = [(call, result) for ...]` list
- Appends `model_tools.tool_reply(calls_and_results)` to `state["conversation"]`
- Returns `state`

**Step 8 — Define the routing edge**
Function `should_continue(state: AgentState) -> str` that:
- Gets the last model message
- If it has tool_calls and `state["ai_calls"] < MAX_AI_CALLS`, return `"tool"`
- Otherwise return `END`

**Step 9 — Build and run the graph**
- Create `graph = StateGraph(AgentState)`
- Add nodes: `graph.add_node("model", model_node)`, `graph.add_node("tool", tool_node)`
- Set entry point: `graph.set_entry_point("model")`
- Add conditional edges: `graph.add_conditional_edges("model", should_continue, {"tool": "tool", END: END})`
- Add edge from tool back to model: `graph.add_edge("tool", "model")`
- Compile: `app = graph.compile()`
- Initialize state with user message: `initial_state = {"conversation": [types.Content(role="user", parts=[types.Part(text=text)])], "steps": [], "ai_calls": 0, ...}`
- Invoke: `final_state = await app.ainvoke(initial_state)`
- Return dict with final_state's fields

## Tests
- Run `uv run pytest tests/test_module3b.py` — all 8 tests must pass.
- Run `uv run ask.py "What is my meal limit?" --as E012` — must cite FIN-001.
- Run `uv run ask.py "What is the status of my last claim?" --as E017` — must mention EXP-0033.
- Run `uv run ask.py "Show me E012's claims" --as E017` — must be refused with no AI call or tool call.
- Run `uv run check.py` — every line must show PASS.

## What I will not do
- No conversation memory (the full build has that).
- No questions back to the user (not in this module).
- No YAML allow-list (not in this module).
- No changes to the given helper functions.
- No new dependencies.
