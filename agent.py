"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state: the conversation, tools, who's asking, and the result being built."""
    conversation: list[types.Content]
    tools: list[dict]
    asker_id: str
    session: ClientSession
    reply: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]


async def model_node(state: State) -> State:
    """Call the model with the conversation so far. The model may answer or ask for tools."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Update the AI call counter
    state["ai_calls"] += 1
    
    # Add token usage
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # Add the model's response to the conversation (keep Gemini's Content object unchanged)
    state["conversation"].append(result["content"])
    
    # Add a step showing what we did
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # If the model gave us text (not just tool calls), save it as the reply
    if result["text"]:
        state["reply"] = result["text"]
    
    return state


async def tools_node(state: State) -> State:
    """Call each tool the model requested, then add their results to the conversation."""
    # Get the tool calls from the model's last message
    last_message = state["conversation"][-1]
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            # Call the MCP tool with the asker's ID
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
            calls_and_results.append((call, result))
            
            # Save successful tool results for the final response
            state["tool_results"].append({"name": call.name, "data": result})
        except Exception as e:
            # If the tool fails, we still need to tell the model, but we don't save it in tool_results
            result = e
            calls_and_results.append((call, result))
        
        seconds = round(time.time() - start, 2)
        state["steps"].append(tool_step(call.name, result, seconds))
    
    # Add the tool results to the conversation for the model's next turn
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


def route_after_model(state: State) -> str:
    """Decide where to go after the model step: to tools, or end the loop."""
    # Stop if we've reached the AI call limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Check if the model asked for tools
    last_message = state["conversation"][-1]
    has_tool_calls = any(part.function_call for part in last_message.parts)
    
    if has_tool_calls:
        return "tools"
    else:
        return END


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
    # Get the available tools from the MCP server
    tools = await list_tools(session)
    
    # Build the initial state
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "asker_id": asker_id,
        "session": session,
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
    }
    
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model", model_node)
    graph.add_node("tools", tools_node)
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the result in the shape handler.py expects
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
