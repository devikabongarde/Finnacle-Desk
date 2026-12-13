# Code generation plan – Module 3b: The guard and the agent

Two files change: `guard.py` and `agent.py`. Only the function bodies are written; every other line in each file stays as given.

---

## Steps — `guard.py`

- [x] **Step 1 – Import re at the top**
  Add `import re` to the imports section.

- [x] **Step 2 – Find staff IDs in the message**
  ```python
  found_ids = re.findall(r'\b[Ee]\d{3}\b', text)
  ```
  This regex matches E012, e012, E017, etc. The `\b` word boundary prevents matching "E" in unrelated words like "EXPENSE".

- [x] **Step 3 – Check if any ID is not the asker's**
  ```python
  asker_upper = asker_id.upper()
  for found_id in found_ids:
      if found_id.upper() != asker_upper:
          return {"title": "Access denied", "reason": "You can only view your own claims."}
  ```
  Convert both IDs to uppercase for case-insensitive comparison.

- [x] **Step 4 – Return None if no other IDs**
  ```python
  return None
  ```
  If the loop completes without returning, all found IDs are the asker's (or the list is empty).

---

## Steps — `agent.py`

- [x] **Step 5 – Add imports**
  Add to the top of the file (after the existing imports):
  ```python
  import re
  import time
  from typing import TypedDict
  
  from langgraph.graph import StateGraph, END
  ```

- [x] **Step 6 – Define the state TypedDict**
  Inside the `answer()` function (before building the graph):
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

- [x] **Step 7 – Define the model node**
  ```python
  async def model_node(state: AgentState) -> AgentState:
      tools = await model_tools.list_tools(session)
      result = await model_tools.call_model(state["conversation"], tools)
      
      state["conversation"].append(result["content"])
      state["ai_calls"] += 1
      state["input_tokens"] += result["usage_metadata"]["input_tokens"]
      state["output_tokens"] += result["usage_metadata"]["output_tokens"]
      state["total_tokens"] += result["usage_metadata"]["total_tokens"]
      state["steps"].append(model_tools.ai_step(state["ai_calls"], result))
      
      if result["text"]:
          state["reply"] = result["text"]
      
      return state
  ```

- [x] **Step 8 – Define the tool node**
  ```python
  async def tool_node(state: AgentState) -> AgentState:
      last_message = state["conversation"][-1]
      tool_calls = [p.function_call for p in last_message.parts if p.function_call]
      
      calls_and_results = []
      for call in tool_calls:
          start = time.time()
          try:
              result = await model_tools.call_tool(session, call.name, call.args, asker_id)
          except Exception as e:
              result = e
          
          state["tool_results"].append({"name": call.name, "data": result})
          state["steps"].append(model_tools.tool_step(call.name, result, time.time() - start))
          calls_and_results.append((call, result))
      
      state["conversation"].append(model_tools.tool_reply(calls_and_results))
      return state
  ```

- [x] **Step 9 – Define the routing edge**
  ```python
  def should_continue(state: AgentState) -> str:
      if state["ai_calls"] >= MAX_AI_CALLS:
          return END
      
      last_message = state["conversation"][-1]
      has_tool_calls = any(p.function_call for p in last_message.parts if hasattr(p, 'function_call'))
      
      if has_tool_calls:
          return "tool"
      return END
  ```

- [x] **Step 10 – Build the graph**
  ```python
  graph = StateGraph(AgentState)
  graph.add_node("model", model_node)
  graph.add_node("tool", tool_node)
  graph.set_entry_point("model")
  graph.add_conditional_edges("model", should_continue, {"tool": "tool", END: END})
  graph.add_edge("tool", "model")
  app = graph.compile()
  ```

- [x] **Step 11 – Initialize and invoke**
  ```python
  initial_state: AgentState = {
      "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
      "steps": [],
      "ai_calls": 0,
      "input_tokens": 0,
      "output_tokens": 0,
      "total_tokens": 0,
      "tool_results": [],
      "reply": "",
      "done": False,
  }
  
  final_state = await app.ainvoke(initial_state)
  ```

- [x] **Step 12 – Return the result**
  ```python
  return {
      "reply": final_state["reply"],
      "steps": final_state["steps"],
      "ai_calls": final_state["ai_calls"],
      "input_tokens": final_state["input_tokens"],
      "output_tokens": final_state["output_tokens"],
      "total_tokens": final_state["total_tokens"],
      "tool_results": final_state["tool_results"],
  }
  ```

---

## Why this structure (plain explanation)

### The guard (refusal_for)
We use regex to find staff IDs in the message text. The pattern `\b[Ee]\d{3}\b` matches any word that starts with E or e, followed by exactly 3 digits (E012, e017, etc.). Word boundaries `\b` ensure we don't accidentally match the "E" in words like "EXPENSE". We compare IDs case-insensitively (uppercase both) because people might type "e012" instead of "E012". If we find any ID that isn't the asker's, we refuse before the AI ever sees the message.

### The agent (answer)
**LangGraph nodes vs edges**: Nodes (model_node, tool_node) are where state changes happen — they mutate the state dict and return it. Edges just decide where to go next based on the current state; LangGraph ignores any state changes in an edge function, which is why we only return strings ("tool" or END) from `should_continue`.

**The loop**: Start at model → routing edge → either tool (if model asked for tools and we're under 4 calls) or END. After tool, always go back to model. This continues until the model gives a text reply without tool calls, or we hit the 4-call limit.

**Why TypedDict**: It gives LangGraph type hints about what fields the state has, and helps IDEs autocomplete field names.

**Tool error handling**: If `call_tool()` raises an exception (tool doesn't exist, MCP error, etc.), we catch it and store the exception object. The `tool_reply()` helper checks if a result is an exception and formats it as an error message for the model, so the loop can continue.

**Initial conversation**: We start with one message — the user's question — so the first model call knows what to answer. Each subsequent call gets the full conversation history (user message, model reply with tool calls, tool results, next model reply, etc.).
