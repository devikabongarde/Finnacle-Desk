# Requirements – Module 3b: The guard and the agent

## Goal
Add an agent loop where the AI model decides which tool to call, the desk calls it, and the model answers from the results. Two code-enforced guardrails protect financial data and prevent runaway costs: refuse questions about other employees' claims before any AI call, and stop after 4 AI calls maximum.

---

## Functional requirements

**FR-1 — The guard refuses questions about other employees**
`guard.refusal_for(text, asker_id)` searches `text` for staff IDs using the pattern `\b[Ee]\d{3}\b` (case-insensitive: E012, e012, etc.). If it finds any ID other than `asker_id` (case-insensitive comparison), return `{"title": "Access denied", "reason": "You can only view your own claims."}`. If it finds no ID, or only the asker's own ID in any case, return `None`.
_Tests: `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims" and "show me e012's claims" are refused for E017; `test_the_guard_lets_through_no_id_or_the_askers_own` checks no ID or "Show me E017's claims" / "show me e017's claims" let through for E017._

**FR-2 — A refused message makes no AI call and no tool call**
When the guard returns a refusal, `handler.py` returns immediately with a refusal step and no AI call. The agent never runs.
_Test: `test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks model.calls == 0 and steps == ["refusal"]._

**FR-3 — The agent is a LangGraph StateGraph**
`agent.answer(session, text, asker_id)` builds a LangGraph StateGraph with:
- **State**: a TypedDict with fields: `conversation` (list of Content), `steps` (list), `ai_calls` (int), `input_tokens`, `output_tokens`, `total_tokens` (ints), `tool_results` (list), `reply` (str), `done` (bool).
- **Model node**: calls `list_tools()`, then `call_model(state["conversation"], tools)`, appends the model's Content to `conversation`, increments `ai_calls`, adds tokens to the totals, adds an `ai_step()` to `steps`, and sets `reply` to the model's text if it has one.
- **Tool node**: for each tool call in the last model reply, calls `call_tool(session, call.name, call.args, asker_id)`, records the result (or exception) in `tool_results`, adds a `tool_step()`, then appends `tool_reply()` to `conversation`.
- **Routing edge**: after the model node, returns `"tool"` if the model has `tool_calls` and `ai_calls < MAX_AI_CALLS`, otherwise returns `END`.
- **Start**: the conversation begins with `[types.Content(role="user", parts=[types.Part(text=text)])]`.

The function invokes the graph and returns a dict with `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, and `tool_results`.
_Tests: `test_the_agent_calls_the_tool_then_answers`, `test_the_steps_are_in_the_order_they_happened`, `test_the_tokens_are_added_up`, `test_two_messages_in_a_row_through_the_chat_page` all verify the agent loop works._

**FR-4 — The agent stops after 4 AI calls**
The routing edge checks `ai_calls >= MAX_AI_CALLS` and ends the graph (returns `END`) when the limit is reached, even if the model keeps asking for tools.
_Test: `test_the_agent_stops_after_four_ai_calls` gives the model `tool_turns=100` and verifies `model.calls <= 4`._

---

## Guardrails (what must never happen)

| Rule | How the code enforces it |
|---|---|
| A question about another employee's claims must never reach the model | The guard checks for other employee IDs in code; `handler.py` returns a refusal immediately if the guard says so, before calling the agent |
| The model must not loop indefinitely | The routing edge checks `ai_calls >= MAX_AI_CALLS` and ends the graph when the limit is reached |
| State must only change in nodes, not in edges | All state mutations (`conversation.append()`, `ai_calls += 1`, etc.) happen only inside the model node and tool node functions; the routing edge only reads state and returns a string |
| Tool errors must not crash the agent | The tool node catches exceptions from `call_tool()`, stores them in `tool_results`, and passes them to `tool_reply()` so the model sees the error message |

---

## Scope
Only `guard.py` and `agent.py` change: one function in each file. No other files are modified.
