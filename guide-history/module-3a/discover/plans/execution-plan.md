# Execution Plan - Module 3a: The claims tool

## Files to Change

### 1. `finnacle_mcp_server/server.py` - Add `get_my_expense_claims` tool
**What:** Implement the tool function that returns an employee's expense claims.

**Changes:**
- Add `GetMyExpenseClaimsInput` Pydantic model (empty, no fields)
- Add `get_my_expense_claims()` function with `@mcp.tool()` decorator
- Read asker with `asker_id_from(ctx)`
- Validate asker exists (raise ValueError if None)
- Read and parse `data/expense_claims.csv` using `csv.DictReader`
- Filter claims where `employee_id` matches asker
- Sort by `expense_date` descending (newest first)
- Return JSON string of claim list
- Write comprehensive docstring for AI model describing what tool returns, field formats, and that it takes no input
- Add logging statement with `logger.info()` (goes to stderr)

**Why this file:** It's the MCP server where all tools are defined. We follow the existing pattern of `search_handbook`.

## Files Not Changing

The following files are **given** and remain unchanged:
- `finnacle_mcp_server/server.py`: Only adding one tool, not modifying existing code
- `mcp_runtime.py`: Already handles passing asker_id in _meta
- `tests/test_module3a.py`: Locked test file
- `data/expense_claims.csv`: Test data
- `data/employees.csv`: Test data
- `tools_check.py`: CLI tool for manual testing
- `handler.py`, `main.py`, `gemini_client.py`: Backend files
- `handbook_search.py`, `build_index.py`: Module 2 code
- Configuration files: `.env`, `pyproject.toml`

## Tests to Write

**No new test files planned.** The locked test file `tests/test_module3a.py` already covers:
- Tool exists in server's tool list
- Employee sees only their own claims (E017 → EXP-0033)
- Claims sorted newest first (E012 → ["EXP-0031", "EXP-0027"])
- All required fields present in each claim
- Tool input schema is empty (no properties)
- Call without asker fails with error mentioning "asker"
- Unknown employee gets empty list

If testing reveals gaps, we may add `tests/test_module3a_extra.py`.

## What We Will Not Do

**Out of scope for this module:**
- Build the agent that decides when to call this tool (that's Module 3b)
- Add tool to handler.py or make it callable from chat page (Module 3b)
- Implement pagination for large result sets
- Add caching for CSV reads
- Filter or search within claims (get all claims, model decides what to show)
- Add authentication or permission checks (asker_id verification is the security)
- Parse or validate claim data beyond reading CSV
- Add database layer (CSV is sufficient for learning)
- Modify the MCP runtime or connection logic
- Change how _meta is passed between desk and server

## Work Order

1. **First:** Create `GetMyExpenseClaimsInput` Pydantic model (empty)
2. **Second:** Implement `get_my_expense_claims()` function:
   - Get asker_id from context
   - Validate asker exists
   - Load CSV and filter claims
   - Sort by expense_date descending
   - Return JSON
3. **Third:** Write comprehensive docstring for the AI model
4. **Finally:** Test with `pytest` and `tools_check.py` to verify filtering and sorting

## Estimated Complexity

**Low:** 
- One function, ~30-40 lines of code
- Standard library CSV reading (no new dependencies)
- Clear pattern to follow from `search_handbook`
- Straightforward filtering and sorting
- Main learning: understanding the security model (asker from _meta, not from arguments)

## Security Architecture (For Learning)

**Why this design matters:**

The key insight is the **separation of concerns** between what the model controls and what the system controls:

```
User types → Model decides → Tool executes
"Show my claims"   tool: get_my_expense_claims   asker_id from _meta
                   args: {}                       (system controls this)
                   (model controls this)
```

The model can decide:
- Which tool to call (e.g., search_handbook vs get_my_expense_claims)
- What arguments to pass (but this tool accepts none)

The model cannot decide:
- Who is asking (comes from authentication/session)
- Which employee's data to access (derived from who is asking)

This is the **principle of least privilege**: the model has exactly enough power to be useful (choosing tools), but not enough to be dangerous (accessing arbitrary employee data).

**Why not just filter in code?**

You might ask: "Why not let the tool accept employee_id, then filter to only allow the asker's ID?" 

That would be **defense in depth** (good!), but here's why zero inputs is better:
1. **Fail-safe**: If the filtering logic has a bug, zero inputs means no data leak is possible
2. **Audit clarity**: The tool schema itself proves no employee ID can be passed
3. **Model simplicity**: The model can't get confused about what to pass
4. **Attack surface**: Zero input parameters means zero injection points

This pattern—asker from system, zero inputs—is the standard for any tool accessing private data in production AI systems.
