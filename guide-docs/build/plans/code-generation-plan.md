# Code Generation Plan - Module 3a

## Step 1: Create GetMyExpenseClaimsInput Pydantic model
- [x] Add import for `csv` module at the top
- [x] Add import for `Path` from `pathlib` at the top
- [x] Below `SearchHandbookInput` class, create `GetMyExpenseClaimsInput(BaseModel)` class
- [x] Leave the class body empty (use `pass` or just the docstring)
- [x] Add docstring: "The checked input of get_my_expense_claims (no fields)."

**Why first:** Defining the input schema establishes that the tool accepts no arguments, which is the first security guardrail.

## Step 2: Write tool function signature and docstring
- [x] Below the comment "# Module 3a: add the get_my_expense_claims tool below this line.", add `@mcp.tool()` decorator
- [x] Define function: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Write comprehensive docstring for the AI model covering:
  - What the tool does (get expense claims for the employee who is asking)
  - That it takes no input
  - What it returns (JSON array of claim objects, newest first)
  - Each field and format: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees), status, decided_by, submitted_on (YYYY-MM-DD)

**Why second:** The docstring is what the model sees, so it must be clear before we implement the logic.

## Step 3: Get and validate asker
- [x] Call `asker_id = asker_id_from(ctx)` to get who is asking
- [x] Check if `asker_id is None`
- [x] If None, raise `ValueError("No asker in request context")`
- [x] Add logging: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why third:** Security first—we must validate the asker before accessing any data.

## Step 4: Read and parse CSV file
- [x] Define CSV path: `claims_csv = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open file with `open(claims_csv, "r", encoding="utf-8") as f:`
- [x] Create `csv.DictReader(f)` to read rows as dictionaries
- [x] Convert to list: `all_claims = list(reader)`

**Why fourth:** We need the data before we can filter and sort it.

## Step 5: Filter claims for the asker
- [x] Filter list comprehension: `my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]`

**Why fifth:** This enforces that the tool only returns the asker's claims.

## Step 6: Sort claims newest first
- [x] Sort by expense_date descending: `my_claims.sort(key=lambda c: c["expense_date"], reverse=True)`

**Why sixth:** The requirement says "newest first", which the tests verify.

## Step 7: Return JSON
- [x] Return `json.dumps(my_claims, ensure_ascii=False)`

**Why last:** Return the final result as JSON string, following the pattern of `search_handbook`.

## Step 8: Run tests and verify
- [x] Run `uv run pytest tests/test_module3a.py -v` and confirm all tests pass
- [x] Run `uv run tools_check.py --as E017` and verify only EXP-0033 is listed
- [x] Run `uv run tools_check.py --as E012` and verify EXP-0031 and EXP-0027 are listed (in that order)
- [x] Run `uv run check.py` and verify all checks pass
- [x] Review any errors and fix them

**Why last:** Integration testing confirms the tool works correctly with the MCP server and runtime.

## Implementation Notes

**For GetMyExpenseClaimsInput:**
- Empty Pydantic models are valid—FastMCP generates `{"type": "object", "properties": {}}` for the input schema
- The test checks that `schema.get("properties")` is empty or falsy

**For the CSV path:**
- `Path(__file__).parent` is `finnacle_mcp_server/`
- `.parent` again is the project root
- `/ "data" / "expense_claims.csv"` gives `data/expense_claims.csv` relative to project root

**For DictReader:**
- Returns each row as `OrderedDict` or `dict` with column names as keys
- All values are strings as read from CSV
- First row (header) defines the keys

**For sorting:**
- Dates in YYYY-MM-DD format sort correctly as strings (lexicographic order)
- `reverse=True` gives descending order (newest first)
- Example: "2026-12-02" > "2026-11-20" alphabetically

**For unknown employees:**
- If `asker_id` doesn't match any `employee_id` in CSV, the filter returns empty list
- `json.dumps([])` returns `"[]"`, which is correct

**Security check:**
- The function signature has only `ctx: Context`, no other parameters
- The `asker_id` comes from `ctx.request_context.meta`, never from function arguments
- FastMCP won't allow the model to pass any arguments because the input schema is empty
