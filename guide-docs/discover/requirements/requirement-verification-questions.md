# Requirement verification questions – Module 3b

These questions clarify small details before I write the guard and the agent.
Answer by filling in the `[Answer]:` line under each question.

---

**Q1 — Should the guard refuse if the message contains the asker's own ID in a different case?**

For example, E017 asks "Show me e017's claims" (lowercase).

- A. No, let it through — the asker's own ID in any case is allowed. *(my recommendation — the test `test_the_guard_lets_through_no_id_or_the_askers_own` passes "show me e017's claims" for E017 and expects None)*
- B. Yes, refuse it — only exact case matches are allowed.
- C. Other (please describe).

[Answer]:

---

**Q2 — What should the guard's refusal title and reason say?**

The test checks that both `title` and `reason` exist, but doesn't check their exact text.

- A. Title: "Access denied", Reason: "You can only view your own claims." *(my recommendation — clear and appropriate for financial data)*
- B. Title: "Invalid request", Reason: "Cannot access another employee's data."
- C. Title: "Privacy policy", Reason: "Employee data is private."
- D. Other (please describe).

[Answer]:

---

**Q3 — In the agent, what should happen if the model asks for a tool that doesn't exist?**

The model might hallucinate a tool name, or tools might change between modules.

- A. Call `call_tool()` and let it fail; record the error in tool_results and tool_step. *(my recommendation — the test expects the agent to handle tool calls gracefully, and showing an error is better than crashing)*
- B. Skip the nonexistent tool and continue to the next one.
- C. Stop the agent immediately with an error.
- D. Other (please describe).

[Answer]:

---

**Q4 — Should the agent add the user's initial message to the conversation before the first AI call?**

LangGraph state starts empty. The first model call needs to know what the user asked.

- A. Yes, start the conversation with `[types.Content(role="user", parts=[types.Part(text=text)])]`. *(my recommendation — the docstring says "Start the conversation with the employee's message" with this exact code)*
- B. No, the model step adds it.
- C. Pass it as a separate parameter to the model step.
- D. Other (please describe).

[Answer]:

---

## My assumptions (things that don't need an answer, but you should know)

1. **Staff ID pattern**: I'll use a regex like `r'\b[Ee]\d{3}\b'` to find staff IDs in any case (E012, e012, E017, etc.). The `\b` word boundary ensures "E" in "EXPENSE" doesn't match.

2. **LangGraph state shape**: The state will be a TypedDict with fields: `conversation` (list of Content), `steps` (list of step dicts), `ai_calls` (int), `input_tokens`, `output_tokens`, `total_tokens` (ints), `tool_results` (list), `reply` (str), `done` (bool). State is updated in-place in the nodes.

3. **Model step**: Calls `list_tools()` once at the start, then `call_model(state["conversation"], tools)`, appends the model's Content to conversation, increments `ai_calls`, adds tokens, adds an `ai_step()`, and extracts the reply text if there is one.

4. **Tool step**: For each tool call, calls `call_tool()` with `asker_id`, records the result in `tool_results`, adds a `tool_step()`, then appends a `tool_reply()` message to the conversation.

5. **Routing edge**: Returns `"tool"` if the last AI call has `tool_calls` and `ai_calls < MAX_AI_CALLS`, otherwise returns `END` (LangGraph's built-in end marker).

6. **Return value**: The `answer()` function invokes the graph with the initial state, then extracts the final state's fields into the return dict. The graph itself mutates state; the function just extracts it.

7. **Error handling**: If a tool call raises an exception, I'll store the exception in tool_results (not re-raise it), so the agent can continue and the model sees the error message in `tool_reply()`.
