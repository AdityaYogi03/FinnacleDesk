"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step
from model_tools import tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State that flows through the LangGraph nodes."""
    session: ClientSession
    asker_id: str
    tools: list[dict]
    conversation: list[types.Content]
    reply: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    last_tool_calls: list  # The tool calls from the most recent AI response


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model with the current conversation and tools.
    
    The model either answers with text or requests tool calls.
    We update the conversation, track tokens, and increment the AI call count.
    """
    result = await call_model(state["conversation"], state["tools"])
    
    # Append the model's response to conversation (required for Gemini 3)
    state["conversation"].append(result["content"])
    
    # Track this AI call
    state["ai_calls"] += 1
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Accumulate token usage
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # Update reply if the model gave text
    if result["text"]:
        state["reply"] = result["text"]
    
    # Store tool calls for the routing edge to check
    state["last_tool_calls"] = result["tool_calls"]
    
    return state


async def tool_step(state: AgentState) -> AgentState:
    """Execute all tool calls the model requested.
    
    For each tool, we call it, track the result, create a step entry,
    and store the data for later return.
    """
    calls_and_results = []
    
    for tool_call in state["last_tool_calls"]:
        start = time.time()
        try:
            # Call the MCP tool with the asker's ID in metadata
            result = await call_tool(state["session"], tool_call.name, tool_call.args, state["asker_id"])
            calls_and_results.append((tool_call, result))
            
            # Track the tool result for return
            state["tool_results"].append({"name": tool_call.name, "data": result})
            
            # Add step showing what we did
            state["steps"].append(make_tool_step(tool_call.name, result, time.time() - start))
            
        except Exception as e:
            # Tool failed - still give the error back to the model
            calls_and_results.append((tool_call, e))
            state["steps"].append(make_tool_step(tool_call.name, e, time.time() - start))
    
    # Give the tool results back to the model as the next message
    state["conversation"].append(tool_reply(calls_and_results))
    
    # Clear last_tool_calls now that we've processed them
    state["last_tool_calls"] = []
    
    return state


def route_after_model(state: AgentState) -> str:
    """Decide where to go after a model call.
    
    If the model asked for tools AND we haven't hit the limit, go to tool_step.
    Otherwise, we're done (END).
    """
    # Hit the limit? Stop now.
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Model asked for tools? Execute them.
    if state["last_tool_calls"]:
        return "tool_step"
    
    # Model gave a text answer, we're done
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
    # Get the available tools from MCP
    tools = await list_tools(session)
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add the two nodes
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step)
    
    # Set entry point
    graph.set_entry_point("model_step")
    
    # Route after model: either to tools or END
    graph.add_conditional_edges("model_step", route_after_model, {
        "tool_step": "tool_step",
        END: END
    })
    
    # After tools, always go back to model
    graph.add_edge("tool_step", "model_step")
    
    # Compile the graph
    app = graph.compile()
    
    # Initial state
    initial_state: AgentState = {
        "session": session,
        "asker_id": asker_id,
        "tools": tools,
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "last_tool_calls": [],
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
