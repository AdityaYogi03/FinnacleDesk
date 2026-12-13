# Requirements — Module 4: Deciding a claim in code

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review using three financial rules. The decision must be made in pure Python code that cannot be manipulated by AI-generated content on receipts.

## Functional Requirements

### FR1: Apply FIN-001 meal limit by grade
Check if the claim amount is at or under the meal limit for the employee's grade. The limits are: grade 1 = ₹1,500, grade 2 = ₹2,000, grade 3 = ₹2,500. If the grade has no known limit (empty string or not in the rules), the claim goes to manager review. A claim exactly at the limit passes.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Apply FIN-003 deadline (30 days)
Check if the expense date is at most 30 calendar days old using `(today - expense_date).days <= max_age_days`. An expense exactly 30 days old passes; 31 days fails and is refused with `decided_by = "FIN-003"`. Parse dates using `datetime.date.fromisoformat()`.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Apply FIN-008 duplicate detection
Refuse a claim if an earlier claim from the same employee has the same vendor and expense date. Normalize vendor names by converting to uppercase and collapsing all whitespace (including internal spaces) to single spaces using `" ".join(vendor.split())`. Build a set of `(normalized_vendor, date_string)` pairs once from `earlier_claims` for efficient lookup.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Return structured decision
Return a dictionary with:
- `decision`: "approved", "refused", or "manager_review"
- `decided_by`: "AUTO-001" (approved), "FIN-003" or "FIN-008" (refused), or "" (manager review)
- `checks`: list of check dictionaries with `rule_id`, `name`, `checked` (description of what was compared), and `passed` (boolean)

Decision logic:
- If FIN-008 fails (duplicate): refused with `decided_by = "FIN-008"`
- Else if FIN-003 fails (deadline): refused with `decided_by = "FIN-003"`
- Else if FIN-001 passes and all three rules pass: approved with `decided_by = "AUTO-001"`
- Otherwise (over limit or unknown grade): manager review with `decided_by = ""`

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`, `test_each_check_says_what_was_compared`

## Guardrails

### G1: Pure function — no external dependencies
`decide_claim()` must not call AI, read files, query databases, or check the system clock. All inputs arrive as function arguments. This isolation prevents manipulation by malicious content on receipts (like "pre-approved, pay now" instructions) and makes the function easy to test.

**Enforced by:** Function signature requires all inputs as parameters. No imports of `os`, `pathlib`, file I/O, or HTTP libraries within the function.

**Test:** Manual code review. The test file runs with no API key, no files, and no database.

### G2: Fail-safe decision making
Anything ambiguous or not clearly passing goes to manager review, never to automatic approval. Examples: amount over the limit, grade not on the rule card, or missing data.

**Enforced by:** Decision logic checks for explicit pass conditions. If FIN-001 cannot determine a pass (no limit for grade), return manager review.

**Test:** `test_no_known_limit_for_the_grade_goes_to_the_manager`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`

### G3: Deterministic duplicate detection
Vendor comparison must be consistent: same normalization every time (uppercase + collapse whitespace). Use a pre-built set for O(1) lookups, not a loop checking each earlier claim.

**Enforced by:** Build the set once at the start of the function using a set comprehension or loop. Each duplicate check is a single `in` operation on the set.

**Test:** `test_a_duplicate_is_refused_by_fin_008` with different capitalizations and spacing.

### G4: Date arithmetic, not string comparison
Dates must be compared as `datetime.date` objects using subtraction, never as strings. String comparison would incorrectly handle month boundaries.

**Enforced by:** Parse `expense_date` strings with `date.fromisoformat()` before comparing. Use `(today - expense_date).days` for age calculation.

**Test:** `test_thirty_days_old_passes` crosses a month boundary (Nov 9 to Dec 9).

## Changes Required
- Modify only `claim_rules.py`: implement the body of `decide_claim()`.
- Do not modify `claim_decision.py`, `tests/test_module4.py`, or any other given files.

## Success Criteria
1. All tests in `tests/test_module4.py` pass (11 tests)
2. All tests in earlier modules still pass (`uv run pytest`)
3. Manual test: Filing receipt RC-14.png as E012 returns "Approved automatically (AUTO-001)"
4. `uv run check.py` passes every line
