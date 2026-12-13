# Requirements - Module 3b: Guard and Agent

## Goal
Add two guardrails to FinnacleDesk: a privacy guard that refuses questions about other employees' data before any AI call, and an AI agent with a 4-call limit that coordinates tool use through LangGraph.

## Functional Requirements

### FR1: Privacy Guard
The guard function checks every message for staff IDs (format: one letter + 3 digits, like E012 or e012) before any AI processing. If the message names another employee's ID, it returns a refusal with a title and reason. The asker's own ID is allowed, as are messages with no IDs.

**How it's tested:**
- Unit tests with parametrized cases: "Show me E012's claims", "show me e012's claims", "What did E013 claim?" all refused when asker is E017
- Unit tests verify "What is my meal limit?", "Show me E017's claims" allowed when asker is E017
- Integration test confirms refusal step appears with no AI or tool call steps

### FR2: AI Agent Loop
The agent function implements a LangGraph StateGraph where: (1) the model step calls Gemini with available tools and conversation history; (2) if the model requests tools, the tool step executes them and feeds results back to the conversation; (3) the loop continues until the model gives a text answer or 4 AI calls are made.

**How it's tested:**
- Fake model test verifies agent calls tool then answers (2 AI calls, steps in order: ai, tool, ai)
- Fake model test with 100 tool turns verifies hard stop at 4 AI calls (no runaway loop)
- Integration test through chat page route confirms two messages in a row work (each with fresh MCP connection)

### FR3: State Management
All state changes (reply, steps, token counts, tool results) happen only in graph nodes. Routing edges return only the next node name. Steps are added to the list as they happen, keeping chronological order.

**How it's tested:**
- Test checks reply exists after tool call (would be empty if edge modified state)
- Test checks steps are in order: ["ai", "tool", "ai"]
- Test checks tokens sum correctly across all AI calls (200 input, 40 output, 240 total for 2 calls)

### FR4: Return Format
The agent returns a dict with: `reply` (the model's final text, "" if stopped at limit), `steps` (list of ai_step and tool_step dicts in order), `ai_calls` (count), `input_tokens`, `output_tokens`, `total_tokens` (summed), and `tool_results` (list of {"name": str, "data": any}).

**How it's tested:**
- Tests verify all required keys present in return dict
- Handler integration confirms steps display in UI
- Module 2 citation logic uses tool_results to match rule IDs

## Guardrails (Code-Enforced)

### GR1: No Cross-Employee Data Access
Messages naming another employee's staff ID are refused immediately, before any AI call or tool call. The refusal is enforced by regex pattern matching in guard.refusal_for(), which handler.py calls before agent.answer(). This prevents prompt injection from bypassing the rule.

**Code location:** `guard.py`, `refusal_for()` function
**Enforcement:** Regex `\b([a-zA-Z]\d{3})\b` finds all staff IDs; any ID ≠ asker's ID triggers refusal
**Test:** "Show me E012's claims" from E017 returns refusal step only, model.calls == 0

### GR2: Maximum 4 AI Calls Per Message
The agent stops after 4 AI calls to prevent runaway loops and cost overruns. This is enforced in route_after_model() by checking `state["ai_calls"] >= MAX_AI_CALLS` before checking for tool requests.

**Code location:** `agent.py`, `route_after_model()` function
**Enforcement:** Return END if ai_calls >= 4, regardless of model's tool requests
**Test:** Fake model that always requests tools stops at exactly 4 calls, never more

## Non-Functional Requirements

### NFR1: Use Pinned Versions
LangGraph must be version 1.2.16 as specified in pyproject.toml. All given helper functions (list_tools, call_model, call_tool, tool_reply, ai_step, tool_step) must be used as-is without modification.

### NFR2: Integration with Existing System
The guard and agent integrate through handler.py's existing structure: guard runs first, then agent runs with mcp_runtime.run_with_mcp(). The agent receives the MCP session, user text, and asker_id. Handler adds citations from tool_results after the agent returns.

### NFR3: Error Resilience
Tool call failures are caught in tool_step, converted to error steps, and given to the model as tool failure responses. This allows the model to explain errors or suggest alternatives rather than crashing the whole request.

## Out of Scope
- Conversation memory across messages (mentioned in rules as "in the full build")
- Asking clarifying questions back to the user
- YAML allow-list for authorized cross-employee access
- Logging of tool selection reasoning

## Success Verification

The module is complete when:
1. `uv run pytest tests/test_module3b.py` shows all 12 tests passed
2. `uv run ask.py "What is my meal limit?" --as E012` reply cites FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` reply mentions EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` returns refusal with steps showing no AI or tool call
5. `uv run check.py` shows 8/8 checks passed
