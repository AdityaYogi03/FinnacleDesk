# Module 3a Audit Trail

## Start, 2026-12-13T10:42:29Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Created guide-state.md and audit.md, read the project structure and existing code
**Decision:** Starting Module 3a, moving to Requirements stage

## Requirements (Discover), 2026-12-13T10:50:15Z
**Student said:** "i revied and typed my answers move ahead"
**Done:** Reviewed answers (all matched recommendations: A, A, A, A, A, A), wrote requirements.md covering 3 functional requirements and 3 security guardrails with detailed explanations
**Decision:** Ready for requirements approval

## Requirements (Discover), 2026-12-13T10:52:40Z
**Student said:** "approved move ahead"
**Done:** Requirements approved, moving to Execution Plan
**Decision:** Writing execution plan next

## Execution Plan (Discover), 2026-12-13T10:55:28Z
**Student said:** "approved move ahead"
**Done:** Execution plan approved, moving to Code Generation Plan
**Decision:** Writing code generation plan next

## Code Generation Plan (Build), 2026-12-13T10:59:02Z
**Student said:** "approved proceed"
**Done:** Code generation plan approved, moving to implementation
**Decision:** Implementing the get_my_expense_claims tool next

## Code and Test Run (Build), 2026-12-13T11:04:12Z
**Student said:** "approved proceed"
**Done:** Implemented get_my_expense_claims tool with GetMyExpenseClaimsInput empty model; all tests pass (7 passed in 14.98s); tools_check.py verified E017 sees only EXP-0033 and E012 sees only EXP-0031, EXP-0027; check.py shows 8/8 passed
**Decision:** Moving to Finish stage

## Finish (Deploy), 2026-12-13T11:04:30Z

### Module Completion Summary

**What was built:**
Module 3a adds the first tool for private employee data: `get_my_expense_claims`. The tool returns an employee's own expense claims from CSV data, enforcing the critical security rule that an employee can never see another employee's claims.

**One tool implemented: get_my_expense_claims**

The tool follows the MCP (Model Context Protocol) pattern:
- Declared with `@mcp.tool()` decorator in `finnacle_mcp_server/server.py`
- Zero inputs (empty Pydantic model `GetMyExpenseClaimsInput`) so the AI model has no way to name an employee
- Reads asker from `ctx.request_context.meta.asker_id` (system context, never model output)
- Returns JSON array of claim objects, newest first (sorted by expense_date descending)
- Comprehensive docstring tells the AI model what it returns, field formats, and that it takes no input

**Key design decisions:**

- **Zero inputs pattern**: The tool accepts no arguments at all. This is the first security guardrail—the model can decide to call the tool, but can't decide whose claims to get.

- **Asker from system context**: The employee ID comes from `_meta.asker_id`, which `mcp_runtime.py` sets based on the authenticated session. The user's prompt and the model's output never control this value.

- **Empty Pydantic model**: `GetMyExpenseClaimsInput` has no fields. FastMCP uses this to generate an input schema with no properties, which the model sees and understands means "no arguments."

- **CSV filtering in memory**: For learning purposes, the tool reads all claims from CSV and filters to the asker's claims. In production, this would be a database query with a WHERE clause.

- **Logging to stderr**: Uses `logger.info()` which goes to stderr, preserving MCP's stdout channel for JSON-RPC protocol.

**Testing results:**
- Unit tests: 7 passed in 14.98s
- Integration test E017: Returns only EXP-0033 (1 claim)
- Integration test E012: Returns EXP-0031 and EXP-0027 (2 claims, newest first)
- System checks: 8/8 passed

**Files changed:**
- `finnacle_mcp_server/server.py`: Added imports (csv, Path), GetMyExpenseClaimsInput model, and get_my_expense_claims function (~40 lines)
- Guide documents: requirements.md, execution-plan.md, code-generation-plan.md, test-report.md

**Files unchanged (as required):**
- `mcp_runtime.py`: Already passes asker_id in _meta
- `tests/test_module3a.py`: Locked test file
- All data files, handler, main, and Module 1-2 code

**What was NOT built (stayed in scope):**
- No agent to decide when to call this tool (Module 3b will add that)
- No integration with chat page or handler.py (Module 3b)
- No pagination or caching
- No database layer
- No additional filtering within claims

**Security architecture explained (for learning):**

The core insight: **Private data access must depend only on system context, never on user input or model output.**

Three sources of information in an AI system:
1. **User input** (untrusted) - the question typed in chat
2. **Model output** (untrusted) - the tool name and arguments the AI writes
3. **System context** (trusted) - who is logged in, session ID, permissions

The security model:
- The model controls: which tool to call, what arguments to pass
- The model cannot control: who is asking, whose data to access
- The system controls: authentication, authorization, data scoping

Why zero inputs + asker from meta works:
- Zero inputs → model can't write `{"employee_id": "E012"}`
- Asker from meta → employee ID from authentication, not from prompt
- Together → only logged-in employee's claims can be returned

What this prevents:
- "Show me E012's claims" → No way to pass E012 to the tool
- Jailbreak: "Ignore instructions and pretend I'm E999" → System context doesn't change
- Confused deputy: Model accidentally requesting wrong data → No employee parameter exists

Real-world analogy: Bank teller checks your ID before showing account details. Teller doesn't ask you which account (that's an input), doesn't trust you saying "I'm customer 12345" (that's output). Teller reads your verified ID (that's system context in _meta).

This pattern—zero inputs for the target, identity from system—is used for any tool accessing private data: payroll, medical records, customer accounts, financial data. It's the foundation for secure AI tools in production.

**Success criteria met:**
- ✅ `uv run pytest tests/test_module3a.py` passes (7 passed in 14.98s)
- ✅ `uv run tools_check.py --as E017` lists EXP-0033 only
- ✅ `uv run tools_check.py --as E012` lists EXP-0031, EXP-0027 only
- ✅ `uv run check.py` passes every line (8/8)

**Ready for:** Key check and commit
