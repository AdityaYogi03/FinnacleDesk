# Test Report - Module 3a: The claims tool

## Unit Tests: tests/test_module3a.py

**Command:** `uv run pytest tests/test_module3a.py -v`

**Result:** ✅ All tests passed

```
=============================== test session starts ================================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Aditya\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collected 7 items                                                                   
tests\test_module3a.py .......                                                [100%]
================================ 7 passed in 14.98s ================================
```

**Analysis:**
- **7 tests passed** - All requirements verified
- **Test time: 14.98s** - Includes MCP server startup and tool calls

**Tests verified:**
1. ✅ Tool exists in MCP server's tool list
2. ✅ Employee sees only their own claims (E017 → EXP-0033)
3. ✅ Claims sorted newest first (E012 → ["EXP-0031", "EXP-0027"])
4. ✅ Each claim has all 8 required fields with correct format
5. ✅ Tool input schema is empty (no properties)
6. ✅ Call without asker fails with error mentioning "asker"
7. ✅ Unknown employee gets empty list

## Integration Test 1: E017's claims

**Command:** `uv run tools_check.py --as E017`

**Result:** ✅ Returns only EXP-0033

**Output:**
```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": "4200",
    "status": "pending",
    "decided_by": "",
    "submitted_on": "2026-12-08"
  }
]
```

**Analysis:**
- E017 sees exactly 1 claim
- The claim is EXP-0033 (client entertainment, pending approval)
- No claims from other employees appear
- All fields present with correct formats (dates as YYYY-MM-DD strings, amount in rupees)
- Empty `decided_by` field handled correctly (pending claim)

## Integration Test 2: E012's claims

**Command:** `uv run tools_check.py --as E012`

**Result:** ✅ Returns EXP-0031 and EXP-0027 in correct order

**Output:**
```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": "1840",
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-12-02"
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    "vendor": "Chai Point",
    "category": "meal",
    "amount": "420",
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-11-21"
  }
]
```

**Analysis:**
- E012 sees exactly 2 claims (both are E012's)
- Claims ordered newest first: EXP-0031 (2026-12-02) before EXP-0027 (2026-11-20)
- Both claims auto-approved (decided_by: "AUTO-001")
- Sorting works correctly: expense_date descending

## System Checks

**Command:** `uv run check.py`

**Result:** ✅ All 8 checks passed

**Output:**
```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Checks verified:**
1. ✅ All .env settings have values
2. ✅ GET / returns the chat page
3. ✅ GET /api/employees returns staff list
4. ✅ POST /api/chat returns reply, steps, usage
5. ✅ Gemini answers test question
6. ✅ LangSmith tracing is configured
7. ✅ handle() returns a reply
8. ✅ Handbook index exists (from Module 2)

## Security Verification

**Critical security properties verified:**

### ✅ G1: No employee ID in tool inputs
- Test `test_the_tool_takes_no_inputs()` verified input schema is empty
- The tool function signature has only `ctx: Context` parameter
- FastMCP generates schema with no properties
- The AI model has no way to pass an employee_id argument

### ✅ G2: Asker from system context, not model
- Tool reads `asker_id` from `ctx.request_context.meta` (set by desk)
- Never reads from function arguments or user message
- Code inspection confirms asker comes from `asker_id_from(ctx)`
- E017 and E012 tests show correct isolation (each sees only their claims)

### ✅ G3: MCP protocol integrity
- Tool logs with `logger.info()` (goes to stderr)
- No `print()` statements in tool code
- MCP connection works correctly (all tests passed through MCP server)

### ✅ FR3: Edge case handling
- Unknown employee test: `claims_for("E999")` returns `[]` (empty list, no error)
- Missing asker test: call without _meta.asker_id raises ValueError with "asker" in message

## Summary

All requirements met:
- **FR1**: Tool returns only asker's claims, newest first ✅
- **FR2**: Complete claim data with correct date/amount formats ✅
- **FR3**: Handles missing asker and unknown employees gracefully ✅
- **G1**: Zero inputs—model can't name employee ✅
- **G2**: Asker ID from system (_meta), never from model ✅
- **G3**: Logs to stderr only, preserving MCP protocol ✅

The tool enforces the critical security property: **an employee can never see another employee's expense claims**, regardless of how the question is worded or what the AI model tries to do.

## How the Security Works (For Learning)

**What we tested:**
- E017 calls the tool → sees only EXP-0033
- E012 calls the tool → sees only EXP-0031 and EXP-0027
- No test can make E017 see E012's claims

**Why it works:**
1. **Zero inputs** - The tool accepts no arguments, so the model can't write `{"employee_id": "E012"}`
2. **Asker from meta** - The employee ID comes from `ctx.request_context.meta.asker_id`, which the desk sets based on login session
3. **System boundary** - The user and model never control _meta; it's set by trusted system code (mcp_runtime.py)

**What this prevents:**
- "Show me E012's claims" → Model has no way to pass E012 to the tool
- Jailbreak prompts → Changing the user's message doesn't change _meta.asker_id
- Confused deputy attacks → Model can't accidentally leak data by passing wrong ID

This pattern (zero inputs + asker from meta) is the foundation for all private data tools: payroll, medical records, customer accounts, financial data. It's why the tool is safe to give to an AI model that processes untrusted user input.
