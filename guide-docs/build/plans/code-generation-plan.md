# Code Generation Plan — Module 4

## File: claim_rules.py

Implement the `decide_claim()` function body with the following steps:

### Step 1: Build duplicate detection set
- [x] Create a set comprehension that builds `(normalized_vendor, expense_date)` pairs from `earlier_claims`
- [x] Normalize each vendor using `" ".join(vendor.strip().upper().split())` to collapse whitespace and convert to uppercase
- [x] This set enables O(1) duplicate lookups

### Step 2: Parse and calculate dates
- [x] Parse `claim["expense_date"]` string to `datetime.date` using `date.fromisoformat()`
- [x] Calculate age in days using `(today - expense_date).days`

### Step 3: Check FIN-001 meal limit
- [x] Get the meal limit for the employee's grade from `rules["meal_limit"].get(claim["grade"])`
- [x] If no limit exists (returns None), mark as not passed
- [x] If limit exists, check if `claim["amount"] <= limit`
- [x] Create check dictionary with:
  - `rule_id`: "FIN-001"
  - `name`: "Meal expense within grade limit"
  - `checked`: description showing amount vs limit (or "no limit for grade X")
  - `passed`: True if limit exists and amount ≤ limit, False otherwise

### Step 4: Check FIN-003 deadline
- [x] Check if `age_days <= rules["max_age_days"]`
- [x] Create check dictionary with:
  - `rule_id`: "FIN-003"
  - `name`: "Expense within deadline"
  - `checked`: description showing age vs max_age_days (e.g., "23 days old, limit 30 days")
  - `passed`: True if within deadline, False otherwise

### Step 5: Check FIN-008 duplicates
- [x] Normalize the claim's vendor the same way as in Step 1
- [x] Check if `(normalized_vendor, claim["expense_date"])` is in the duplicate set
- [x] Create check dictionary with:
  - `rule_id`: "FIN-008"
  - `name`: "Not a duplicate claim"
  - `checked`: description of vendor and date checked
  - `passed`: True if not a duplicate, False if duplicate found

### Step 6: Determine decision and decided_by
- [x] Check if FIN-008 failed (duplicate): return refused with `decided_by = "FIN-008"`
- [x] Else check if FIN-003 failed (deadline): return refused with `decided_by = "FIN-003"`
- [x] Else check if all three checks passed: return approved with `decided_by = "AUTO-001"`
- [x] Otherwise (FIN-001 failed or unclear): return manager_review with `decided_by = ""`

### Step 7: Return result
- [x] Return dictionary with keys: `decision`, `decided_by`, `checks`
- [x] The `checks` list contains all three check dictionaries in order: FIN-001, FIN-003, FIN-008

## Implementation Notes

**Vendor normalization consistency:** Use the exact same normalization in both Step 1 (building the set) and Step 5 (checking for duplicates). The pattern `" ".join(vendor.strip().upper().split())` strips leading/trailing spaces, converts to uppercase, and collapses all internal whitespace to single spaces.

**Date handling:** Parse once in Step 2, use the parsed date object for calculations. Never compare date strings directly.

**Check order vs decision order:** All three checks always run and appear in the checks list in order (FIN-001, FIN-003, FIN-008). The decision logic then evaluates them in priority order: FIN-008 > FIN-003 > FIN-001.

**Descriptive "checked" field:** Each check's `checked` field should show what was actually compared, with real values. Examples:
- "₹2,600 against limit of ₹2,500 for grade 3"
- "No limit defined for grade ''"
- "31 days old, limit 30 days"
- "Vendor 'CAFE AROMA' on date 2026-12-07"

This helps with debugging and shows the user what was checked.

## Code Quality

- Use descriptive variable names (e.g., `age_days`, `meal_limit`, `is_duplicate`)
- Keep the function body under 50 lines for readability
- No nested functions or complex comprehensions that obscure logic
- Add inline comments only where the "why" isn't obvious from the code
