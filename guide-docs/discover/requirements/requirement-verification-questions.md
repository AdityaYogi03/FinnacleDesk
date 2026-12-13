# Requirements Verification Questions - Module 3a

## Question 1: Empty input schema enforcement
How should we enforce that the tool accepts no inputs?

**Options:**
- A) Create an empty Pydantic model with no fields (recommended)
- B) Don't create a Pydantic model, just omit parameters
- C) Create a model but don't use type hints in the function signature
- D) Other (please describe)

**Recommendation:** A - The test `test_the_tool_takes_no_inputs()` checks that `inputSchema` has no properties. Following the pattern of `SearchHandbookInput`, we should create a Pydantic model (e.g., `GetMyExpenseClaimsInput`) with no fields, so FastMCP generates an empty schema.

**[A]:**

---

## Question 2: Asker validation
If `asker_id_from(ctx)` returns None (no asker in _meta), what should the tool do?

**Options:**
- A) Raise ValueError with a message mentioning "asker" (recommended)
- B) Return an empty list of claims
- C) Raise RuntimeError
- D) Other (please describe)

**Recommendation:** A - The test `test_a_call_with_no_asker_is_refused()` expects `result.isError` to be True and the message to contain "asker". A ValueError with a clear message like "No asker in request context" is appropriate.

**[A]:**

---

## Question 3: Claims sorting order
What field should we sort by to get "newest first"?

**Options:**
- A) Sort by expense_date descending (recommended)
- B) Sort by submitted_on descending
- C) Sort by claim_id descending (assuming higher IDs are newer)
- D) Other (please describe)

**Recommendation:** A - The test `test_claims_come_newest_first()` checks that E012's claims are ["EXP-0031", "EXP-0027"]. In the CSV, EXP-0031 has expense_date=2026-12-02 and EXP-0027 has expense_date=2026-11-20, so we sort by expense_date descending (most recent expense first).

**[A]:**

---

## Question 4: Date format in returned JSON
Should we return dates as strings in YYYY-MM-DD format or as Date objects?

**Options:**
- A) Return as strings in YYYY-MM-DD format, exactly as in CSV (recommended)
- B) Parse to datetime and return ISO format with time
- C) Return as timestamps
- D) Other (please describe)

**Recommendation:** A - The description must say "dates as YYYY-MM-DD" and the test checks `claim["expense_date"] == "2026-12-07"` (string comparison). Keep them as strings from the CSV.

**[A]:**

---

## Question 5: Unknown employee handling
What should happen if the asker_id doesn't match any employee in the data?

**Options:**
- A) Return empty list (recommended)
- B) Raise an error
- C) Return None
- D) Other (please describe)

**Recommendation:** A - The test `test_an_unknown_employee_gets_no_claims()` expects `claims_for("E999") == []`. An unknown employee just has no claims, not an error condition.

**[A]:**

---

## Question 6: CSV file location and reading
Where is the CSV file and how should we read it?

**Options:**
- A) Read from `data/expense_claims.csv` relative to PROJECT_FOLDER, using csv.DictReader (recommended)
- B) Read from absolute path
- C) Use pandas to read the CSV
- D) Other (please describe)

**Recommendation:** A - The CSV is at `data/expense_claims.csv` relative to the project. Use Python's standard library `csv.DictReader` to read it, similar to how other parts of the system likely read CSVs. No need to add pandas as a dependency.

**[A]:**

---

## Assumptions

1. **CSV structure is stable**: The expense_claims.csv has exactly these columns: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. All fields are returned in the JSON.

2. **No data transformation needed**: Amounts stay as strings (or numbers) exactly as in CSV. The description says "amounts in rupees" but doesn't specify integer vs decimal formatting.

3. **MCP server runs in project directory**: The server's cwd is set to PROJECT_FOLDER by mcp_runtime.py, so relative paths work.

4. **Tool description is for the AI model**: The docstring is what the model sees, so it must be clear and complete about what the tool does and what it returns, written in a way that helps the model decide when to call it.

5. **Empty decided_by field is OK**: Some claims have empty decided_by (pending claims). We return all fields as-is from the CSV.

6. **Performance is not critical**: With synthetic test data (small CSV), reading the entire file and filtering in memory is fine. No need for database or caching.

7. **Function signature pattern**: Following `search_handbook`, the tool function takes the Context as `ctx: Context` parameter, uses `@mcp.tool()` decorator, and returns a JSON string.
