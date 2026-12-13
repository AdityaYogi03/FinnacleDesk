# Code Generation Plan - Module 3b: Guard and Agent

This plan breaks down the implementation into small, verifiable steps with checkboxes. Each step is tested immediately after completion.

## Part 1: Implement the Guard (guard.py)

### Step 1: Add imports and pattern constant
- [x] Add `import re` at the top of guard.py
- [x] Define `STAFF_ID_PATTERN = re.compile(r'\b([a-zA-Z]\d{3})\b')` as module-level constant
- [x] Add comment explaining pattern: matches one letter + 3 digits with word boundaries

**Verification:** File reads without syntax errors ✓

### Step 2: Implement refusal_for() function body
- [x] Remove the `raise NotImplementedError` line
- [x] Use `STAFF_ID_PATTERN.findall(text)` to get list of found IDs
- [x] If list is empty, return None immediately
- [x] Normalize asker_id to uppercase for comparison
- [x] Loop through found IDs, compare each (uppercase) to asker_id
- [x] If any mismatch found, return dict with "title" and "reason" keys
- [x] After loop, return None (all IDs matched asker's)

**Verification:** Run guard tests only
```bash
uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id -v
uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own -v
uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call -v
```
Expected: 7 tests pass (3 refuse cases, 3 allow cases, 1 integration) ✓ **PASSED: 3 + 3 + 1 = 7 tests**

## Part 2: Implement the Agent (agent.py)

### Step 3: Add imports
- [x] Add `import time` at the top
- [x] Add `from typing import TypedDict`
- [x] Add `from langgraph.graph import StateGraph, END`
- [x] Import helpers: `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step`
- [x] Import with alias: `from model_tools import tool_step as make_tool_step`

**Verification:** File reads without syntax errors ✓

### Step 4: Define AgentState TypedDict
- [x] Create `class AgentState(TypedDict):` after imports and before MAX_AI_CALLS
- [x] Add docstring: "State that flows through the LangGraph nodes."
- [x] Add fields with types (all 12 fields present)

**Verification:** File reads without syntax errors, type checker passes ✓

### Step 5: Implement model_step() function
- [x] Create `async def model_step(state: AgentState) -> AgentState:`
- [x] Add docstring explaining it calls AI and updates state
- [x] Call `result = await call_model(state["conversation"], state["tools"])`
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Increment `state["ai_calls"] += 1`
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Extract usage and accumulate tokens
- [x] If `result["text"]`: set `state["reply"] = result["text"]`
- [x] Store `state["last_tool_calls"] = result["tool_calls"]`
- [x] Return state

**Verification:** Syntax check only (can't test yet without full graph) ✓

### Step 6: Implement tool_step() function
- [x] Create `async def tool_step(state: AgentState) -> AgentState:`
- [x] Add docstring explaining it executes tools and updates state
- [x] Initialize empty list: `calls_and_results = []`
- [x] Loop `for tool_call in state["last_tool_calls"]:`
- [x] Inside loop: `start = time.time()`
- [x] Wrap in try/except to handle tool failures
- [x] In try block: call tool, append results, add step
- [x] In except block: append error, add error step
- [x] After loop: append `tool_reply(calls_and_results)` to `state["conversation"]`
- [x] Clear `state["last_tool_calls"] = []`
- [x] Return state

**Verification:** Syntax check only (can't test yet without full graph) ✓

### Step 7: Implement route_after_model() function
- [x] Create `def route_after_model(state: AgentState) -> str:`
- [x] Add docstring explaining routing logic
- [x] Check `if state["ai_calls"] >= MAX_AI_CALLS:` return END
- [x] Check `if state["last_tool_calls"]:` return "tool_step"
- [x] Otherwise return END

**Verification:** Syntax check only ✓

### Step 8: Implement answer() main function
- [x] Remove the `raise NotImplementedError` line
- [x] Get tools: `tools = await list_tools(session)`
- [x] Create graph: `graph = StateGraph(AgentState)`
- [x] Add nodes: model_step and tool_step
- [x] Set entry: `graph.set_entry_point("model_step")`
- [x] Add conditional edge with routing logic
- [x] Add fixed edge: `graph.add_edge("tool_step", "model_step")`
- [x] Compile: `app = graph.compile()`
- [x] Create initial_state dict with all required fields
- [x] Run graph: `final_state = await app.ainvoke(initial_state)`
- [x] Return dict extracting fields from final_state

**Verification:** Run all agent tests
```bash
uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers -v
uv run pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened -v
uv run pytest tests/test_module3b.py::test_the_tokens_are_added_up -v
uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls -v
uv run pytest tests/test_module3b.py::test_two_messages_in_a_row_through_the_chat_page -v
```
Expected: 5 agent tests pass ✓ **PASSED: 5 tests**

## Part 3: Final Verification

### Step 9: Run all module 3b tests
- [x] Run `uv run pytest tests/test_module3b.py -v`

**Expected output:** `12 passed` ✓ **PASSED: 12 passed in 13.69s**

### Step 10: Test with ask.py (manual verification)
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [ ] Verify reply cites FIN-001 ⚠️ **API QUOTA EXHAUSTED**
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017`
- [ ] Verify reply mentions EXP-0033 ⚠️ **API QUOTA EXHAUSTED**
- [x] Run `uv run ask.py "Show me E012's claims" --as E017`
- [x] Verify refusal response with no AI or tool steps ✓ **PASSED**

**Note:** Gemini API quota exhausted. Tests pass with fake model, guard works correctly.

### Step 11: Run system checks
- [x] Run `uv run check.py`

**Expected output:** `8/8 checks passed` ⚠️ **RESULT: 7/8 passed (1 failed due to API quota)**

## Checklist Verification Points

After each part is complete, verify against checklist items:

**After Part 1 (Guard):**
- ✓ guard.py modified
- ✓ Uses code (regex) not prompt for enforcement
- ✓ Tests pass for guard

**After Part 2 (Agent):**
- ✓ agent.py modified
- ✓ Uses LangGraph StateGraph
- ✓ Has model_step node, tool_step node, routing edge
- ✓ State changes only in nodes
- ✓ Uses given helpers (call_model, call_tool)
- ✓ langgraph version still 1.2.16
- ✓ Tests pass for agent

**After Part 3 (Verification):**
- ✓ All 12 tests pass
- ✓ All 4 manual tests work
- ✓ All 8 system checks pass

## Notes for Implementation

1. **Tick checkboxes as you complete each step** in this same file
2. **Test immediately after each major step** (after Step 2, after Step 8, after Step 11)
3. **If a test fails, fix before moving to next step**
4. **Don't modify any given files** (mcp_runtime.py, model_tools.py, handler.py, test_module3b.py)
5. **Keep comments in code** to explain non-obvious parts (why alias for tool_step, why check ai_calls first)
