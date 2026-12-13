"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

import model_tools

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Step 6 – define the state TypedDict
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
    
    # Step 7 – define the model node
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
    
    # Step 8 – define the tool node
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
    
    # Step 9 – define the routing edge
    def should_continue(state: AgentState) -> str:
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        last_message = state["conversation"][-1]
        has_tool_calls = any(p.function_call for p in last_message.parts if hasattr(p, 'function_call'))
        
        if has_tool_calls:
            return "tool"
        return END
    
    # Step 10 – build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_node)
    graph.add_node("tool", tool_node)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", should_continue, {"tool": "tool", END: END})
    graph.add_edge("tool", "model")
    app = graph.compile()
    
    # Step 11 – initialize and invoke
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
    
    # Step 12 – return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
