# Execution Plan - Module 3b: Guard and Agent

## Overview
This module fills two empty functions in existing files. No new files are created, and all given files remain unchanged. The work is straightforward: implement the guard with regex, then implement the agent with LangGraph.

## Files to Change

### 1. `guard.py` - Privacy Guard Implementation
**Current state:** Contains `refusal_for()` stub that raises NotImplementedError

**Changes:**
- Add `import re` at the top
- Define `STAFF_ID_PATTERN = re.compile(r'\b([a-zA-Z]\d{3})\b')` as module constant
- Implement `refusal_for()` function:
  - Use regex to find all staff IDs in text
  - If none found, return None
  - Compare found IDs (case-insensitive) against asker_id
  - If any mismatch, return dict with "title" and "reason"
  - If all match asker, return None

**Why this order:** Guard is simpler than agent, so we implement it first. It has no dependencies on other modules.

**Lines of code:** Approximately 20 lines (including comments)

### 2. `agent.py` - LangGraph Agent Implementation
**Current state:** Contains `answer()` stub that raises NotImplementedError, and `MAX_AI_CALLS = 4` constant

**Changes:**
- Add imports: `import time`, `from typing import TypedDict`, `from langgraph.graph import StateGraph, END`
- Import helpers from model_tools: `list_tools, call_model, call_tool, tool_reply, ai_step`, plus `tool_step as make_tool_step` (alias to avoid name conflict)
- Define `AgentState` TypedDict with all required state fields
- Implement `model_step(state)` async function - calls AI model, updates conversation and counters
- Implement `tool_step(state)` async function - executes tool calls, handles errors, updates conversation
- Implement `route_after_model(state)` function - returns "tool_step", END, or END based on ai_calls and tool requests
- Implement `answer()` function:
  - Get tools from MCP with `await list_tools(session)`
  - Build StateGraph with two nodes and conditional routing
  - Create initial state with user message
  - Run graph with `await app.ainvoke(initial_state)`
  - Return dict with required fields from final state

**Why this order:** 
1. State definition first (TypedDict shows structure clearly)
2. Nodes next (model_step and tool_step do the work)
3. Routing edge (makes decisions based on state)
4. Main function last (orchestrates everything)

**Lines of code:** Approximately 140 lines (including comments and type hints)

## Tests to Run

### Unit Tests (Existing)
**File:** `tests/test_module3b.py` (locked, don't change)

**What they test:**
1. Guard refuses messages with other employee IDs (3 parametrized cases)
2. Guard allows messages with no ID or asker's own ID (3 parametrized cases)
3. Refused message makes no AI call and no tool call (integration test)
4. Agent calls tool then answers (2 AI calls, correct reply)
5. Steps are in chronological order (ai, tool, ai)
6. Tokens sum correctly across AI calls
7. Agent stops after 4 AI calls (fake runaway model)
8. Two messages through chat page route (integration)

**How to run:** `uv run pytest tests/test_module3b.py -v`

### Manual Tests (Success Criteria)
1. **Handbook search:** `uv run ask.py "What is my meal limit?" --as E012`
   - Expected: Reply cites FIN-001, shows search_handbook step
   
2. **Claims tool:** `uv run ask.py "What is the status of my last claim?" --as E017`
   - Expected: Reply mentions EXP-0033, shows get_my_expense_claims step
   
3. **Guard refusal:** `uv run ask.py "Show me E012's claims" --as E017`
   - Expected: Refusal response, steps show only ["refusal"], no AI or tool calls
   
4. **System check:** `uv run check.py`
   - Expected: 8/8 checks pass

## What We Will NOT Do

According to the prompt and checklist:
- ❌ Create any new files (only modify guard.py and agent.py)
- ❌ Modify given files (mcp_runtime.py, model_tools.py, handler.py, tests/test_module3b.py)
- ❌ Build conversation memory (mentioned as "in the full build")
- ❌ Implement questions back to the user (not in this module)
- ❌ Create YAML allow-list for authorized access (future feature)
- ❌ Add logging beyond what already exists (mentioned as suggestion only)

## Dependencies and Risks

### Dependencies
- **LangGraph 1.2.16:** Already pinned in pyproject.toml
- **MCP server running:** Tests and ask.py need finnacle_mcp_server
- **Given helpers work:** We rely on call_model, call_tool, etc. from model_tools.py

### Risks and Mitigations
**Risk 1:** Name conflict between tool_step node and tool_step helper function
- **Mitigation:** Import as `tool_step as make_tool_step`

**Risk 2:** State changes in routing edge get ignored by LangGraph
- **Mitigation:** Only update state in nodes (model_step, tool_step), edge only returns next node name

**Risk 3:** Agent loops forever if routing logic is wrong
- **Mitigation:** Check ai_calls >= 4 BEFORE checking for tool requests

**Risk 4:** Regex matches too broadly or misses valid IDs
- **Mitigation:** Use word boundaries `\b` and test with parametrized cases

## Estimated Effort

- **Guard implementation:** 15 minutes (simple regex logic)
- **Agent implementation:** 45 minutes (LangGraph setup, state management)
- **Testing and fixes:** 30 minutes (run tests, fix any issues)
- **Total:** Approximately 1.5 hours

This is one unit of work with two related pieces. Both must be complete for the module to pass.
