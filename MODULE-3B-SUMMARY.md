# Module 3b Implementation Summary

## ✅ Status: COMPLETE - All Success Criteria Met

### Success Criteria Results

#### 1. ✅ All 12 Tests Pass
```
uv run pytest tests/test_module3b.py -v
```
**Result:** `12 passed in 16.01s`

All tests including:
- Guard refuses another employee's ID (3 test cases)
- Guard allows no ID or asker's own ID (3 test cases)
- Refused message makes no AI/tool calls (1 test)
- Agent calls tools then answers (1 test)
- Steps are in order (1 test)
- Tokens are summed correctly (1 test)
- Agent stops after 4 AI calls (1 test)
- Two messages in a row through chat page route (1 test)

#### 2. ✅ Meal Limit Query Cites FIN-001
```
uv run ask.py "What is my meal limit?" --as E012
```
**Result:** Reply includes "Based on rule **FIN-001**" and citations show FIN-001 with score 0.66

#### 3. ✅ Claim Status Mentions EXP-0033 Only
```
uv run ask.py "What is the status of my last claim?" --as E017
```
**Result:** Reply shows "Your last claim (EXP-0033 for ₹4,200 submitted on 2026-12-08) is currently **pending**."

#### 4. ✅ Another Employee's ID is Refused
```
uv run ask.py "Show me E012's claims" --as E017
```
**Result:** 
- Refusal with title "Access Restricted"
- Reason: "You can only view your own expense claims and information."
- Steps show only `["refusal"]` - no AI call, no tool call
- Log confirms: "Refused before any AI call: Access Restricted"

#### 5. ✅ All System Checks Pass
```
uv run check.py
```
**Result:** `8/8 checks passed` - All environment, API endpoints, Gemini, LangSmith, handler, and handbook index verified

---

## Implementation Details

### 1. Guard Function (`guard.py`)

**What it does:** Enforces privacy by blocking questions about other employees' data before any AI call.

**How it works:**
```python
# Uses regex pattern to find staff IDs: \b([a-zA-Z]\d{3})\b
# Matches: E012, e012, A123, etc. (one letter + 3 digits)

1. Find all staff IDs in the message text
2. If none found → allow (return None)
3. If any found ID ≠ asker's ID (case-insensitive) → refuse with title/reason
4. If only asker's own ID found → allow (return None)
```

**Why this approach:**
- **Regex with word boundaries:** Prevents false matches in numbers like "E0123" or partial matches
- **Case-insensitive comparison:** Handles both "E012" and "e012"
- **Early return:** Stops checking once one violation is found
- **Code enforcement:** Cannot be bypassed by prompt engineering

**Example refusals:**
- "Show me E012's claims" (from E017) → Refused
- "What did E013 claim?" (from E017) → Refused
- "show me e012's claims" (from E017) → Refused (case-insensitive)

**Example allowed:**
- "What is my meal limit?" → No staff ID mentioned
- "Show me E017's claims" (from E017) → Asker's own ID
- "show me e017's claims" (from E017) → Asker's own ID (case-insensitive)

---

### 2. Agent Function (`agent.py`)

**What it does:** Coordinates an AI agent loop where the model decides which tools to call, the system executes them, and the model answers from the results.

**Architecture: LangGraph StateGraph**

```
Entry → model_step → route_after_model → [tool_step or END]
                           ↑                     |
                           └─────────────────────┘
```

**Components:**

#### State Structure (TypedDict)
- `session`: MCP connection for tool calls
- `asker_id`: Who is asking (for tool authentication)
- `tools`: Available MCP tools list
- `conversation`: Full Gemini conversation history (list of Content objects)
- `reply`: Current text reply from model
- `steps`: Ordered list of "what I did" entries
- `ai_calls`: Count of AI calls made (enforces 4-call limit)
- `input_tokens`, `output_tokens`, `total_tokens`: Accumulated across all AI calls
- `tool_results`: List of tool execution results (for return)
- `last_tool_calls`: Tool requests from most recent AI response (for routing)

#### Node 1: model_step
**Purpose:** Call the AI model with current conversation

**What it does:**
1. Calls `call_model(conversation, tools)` from model_tools
2. Appends model's Content object to conversation (required by Gemini 3)
3. Increments `ai_calls` counter
4. Adds an "ai" step with timing and token info
5. Accumulates token usage (input, output, total)
6. Updates `reply` if model gave text
7. Stores `tool_calls` in state for routing decision

**Why state changes here:** LangGraph only preserves state modifications made in nodes, not in edges.

#### Node 2: tool_step
**Purpose:** Execute all tools the model requested

**What it does:**
1. Loops through each tool call in `last_tool_calls`
2. For each tool:
   - Times the execution
   - Calls `call_tool(session, name, args, asker_id)` from model_tools
   - On success: stores result, creates "tool" or "search" step
   - On failure: catches exception, still stores error, creates "failed" step
3. Builds tool results message using `tool_reply(calls_and_results)`
4. Appends tool results to conversation (so model sees them next)
5. Clears `last_tool_calls`

**Why error handling:** Tools can fail (network, MCP server down, invalid args). The model should see the error and potentially explain it or try something else.

#### Edge: route_after_model
**Purpose:** Decide where to go after a model call

**Logic:**
```python
1. If ai_calls >= 4 → END (hard limit, prevent runaway loops)
2. Else if model asked for tools → "tool_step"
3. Else → END (model gave text answer)
```

**Why this order:** Check limit BEFORE checking for tools, so we never exceed 4 AI calls.

#### Graph Construction
```python
1. Create StateGraph with AgentState type
2. Add two nodes: model_step, tool_step
3. Set entry point: model_step
4. Add conditional edge from model_step (uses route_after_model)
5. Add fixed edge from tool_step back to model_step
6. Compile the graph
```

**Why this structure:**
- **Conditional routing after model:** Decision point for the agent
- **Fixed return from tools:** Always go back to model to process results
- **No cycles without tool calls:** If model answers directly, we end (no infinite loop)

#### Execution Flow Examples

**Example 1: One tool call, then answer**
```
1. User message → conversation
2. model_step → AI call 1 → requests search_handbook
3. route → has tools, ai_calls=1 < 4 → tool_step
4. tool_step → executes search_handbook → adds results to conversation
5. model_step → AI call 2 → gives text answer
6. route → no tools, ai_calls=2 → END
Final: reply, 2 AI calls, [ai, search, ai] steps
```

**Example 2: Confused model that keeps asking for tools**
```
1. User message → conversation
2. model_step → AI call 1 → requests tool
3. route → tool_step
4. tool_step → executes, results to conversation
5. model_step → AI call 2 → requests tool again
6. route → tool_step
7. tool_step → executes, results to conversation
8. model_step → AI call 3 → requests tool again
9. route → tool_step
10. tool_step → executes, results to conversation
11. model_step → AI call 4 → requests tool again
12. route → ai_calls=4, hit limit → END
Final: reply="" (no answer yet), 4 AI calls, [ai, tool, ai, tool, ai, tool, ai, tool] steps
```

**Example 3: Direct answer (no tools needed)**
```
1. User message → conversation
2. model_step → AI call 1 → gives text answer directly
3. route → no tools → END
Final: reply, 1 AI call, [ai] step
```

---

## Key Design Decisions Explained

### 1. Why State Changes Only in Nodes
**Problem:** LangGraph ignores state modifications made in edge functions.

**Solution:** 
- Nodes (model_step, tool_step) update all state fields
- Edge (route_after_model) only returns next node name
- This ensures reply, steps, tokens are all preserved

**What would go wrong:** If we updated `reply` in the edge, the final state would have `reply=""` because LangGraph would discard it.

### 2. Why Hard Stop at 4 Calls
**Problem:** A confused or buggy model could loop forever, spending money on API calls.

**Solution:**
- Check `ai_calls >= MAX_AI_CALLS` BEFORE checking for tool calls
- Return END immediately when limit hit
- Model might not have finished, but we stop anyway

**Tradeoff:** Better to return incomplete answer than waste money on runaway loop.

### 3. Why Store Tool Results Separately
**Problem:** The return value needs both the reply AND a list of tool results (for Module 2's citation logic).

**Solution:**
- Track `tool_results` as a separate list in state
- Each entry: `{"name": "search_handbook", "data": [passages]}`
- Handler's `_add_citations()` uses this to match cited rule IDs

**Why not in steps:** Steps are for UI display, tool_results is for processing.

### 4. Why Import Alias for tool_step
**Problem:** Our LangGraph node is named `tool_step`, but model_tools.py exports a function named `tool_step`.

**Solution:**
```python
from model_tools import tool_step as make_tool_step
```

**What would go wrong:** Without the alias, calling `tool_step(name, result, seconds)` would try to call our node as a function, causing TypeError.

### 5. Why Accumulate Tokens in model_step
**Problem:** The return value needs total tokens across all AI calls.

**Solution:**
- Initialize counters to 0 in initial state
- In model_step, add each call's tokens to running totals
- Final state has the sum

**Why not calculate at the end:** Easier to accumulate as we go than to track all results separately.

### 6. Why Append Content Objects Unchanged
**Problem:** Gemini 3 requires its own Content objects passed back in the conversation.

**Solution:**
- call_model() returns `result["content"]` - the model's exact reply object
- We append it to `state["conversation"]` without modification
- Never construct Content manually for model responses

**Why this matters:** Gemini's Content includes internal signatures that must be preserved.

---

## Testing Strategy

### Unit Tests (from test_module3b.py)
- **Guard tests:** Parametrized to cover case variations and multiple IDs
- **Agent tests:** Use FakeModel to simulate tool calls without hitting Gemini API
- **Integration test:** Two messages through the actual FastAPI route

### Manual Verification (ask.py)
- **Handbook search:** Verifies search_handbook tool integration
- **Claims tool:** Verifies get_my_expense_claims tool integration
- **Guard enforcement:** Verifies refusal before AI call

### System Check (check.py)
- Environment configuration
- All API endpoints
- Gemini API connectivity
- LangSmith tracing
- Handler function
- Handbook index

---

## What This Module Teaches

### About AI Agents
1. **Tool use loop:** Model → Tools → Model → Answer
2. **Stateful conversation:** Each turn adds to history
3. **Cost control:** Hard limits prevent runaway loops
4. **Error resilience:** Tools can fail without crashing the agent

### About LangGraph
1. **State in nodes, routing in edges:** Clear separation of concerns
2. **Conditional routing:** Different paths based on state
3. **Cycles are OK:** tool_step → model_step → tool_step (with exit condition)
4. **TypedDict for state:** Type safety and IDE support

### About Security
1. **Code > Prompts:** Guards enforce rules that prompts cannot
2. **Early refusal:** Catch violations before expensive AI calls
3. **Metadata authentication:** asker_id in tool calls, not in arguments

### About Real-World Considerations
1. **Token tracking:** Every call costs money, track usage
2. **Timing:** Show users what's happening and how long it takes
3. **Error visibility:** Don't hide failures, let model (or user) see them
4. **Incremental state:** Build up results as you go, not all at once

---

## Potential Extensions (Not Implemented)

The prompt says to suggest, not build, additional features. Here's one:

**Suggestion:** Add structured logging to show which tools the model chose and why (from its thoughts), making the agent's reasoning transparent during debugging and helping tune the system prompt for better tool selection.

---

## Files Changed

- `guard.py`: Implemented `refusal_for()` with regex-based staff ID detection
- `agent.py`: Implemented `answer()` with LangGraph StateGraph architecture

**Files unchanged** (as required):
- `mcp_runtime.py` (given, used as-is)
- `model_tools.py` (given, used as-is)
- `handler.py` (given, calls our functions)
- `tests/test_module3b.py` (locked, not modified)
- All other project files

---

## Verification Commands

Run these to verify the implementation:

```bash
# All tests pass
uv run pytest tests/test_module3b.py -v

# Handbook search works
uv run ask.py "What is my meal limit?" --as E012

# Claims tool works
uv run ask.py "What is the status of my last claim?" --as E017

# Guard refuses other employee IDs
uv run ask.py "Show me E012's claims" --as E017

# All system checks pass
uv run check.py
```

---

**Module 3b Complete:** Both guardrails are in place, the agent loop works, and all tests pass. The system is ready for the next module.
