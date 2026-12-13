# Execution Plan — Module 4

## Files to Change

### 1. `claim_rules.py`
**What:** Implement the body of `decide_claim()` function.

**Why:** This is the only deliverable for Module 4. The function signature and docstring are already written; we fill in the logic.

**Changes:**
- Build a set of (normalized_vendor, date) pairs from `earlier_claims` for duplicate detection
- Check FIN-001: amount ≤ meal limit for the grade
- Check FIN-003: (today - expense_date).days ≤ max_age_days
- Check FIN-008: (normalized_vendor, expense_date) not in the duplicate set
- Build the checks list with rule_id, name, checked, and passed for each rule
- Determine decision and decided_by based on which checks passed
- Return the structured dictionary

## Files NOT Changed

These files are given and work correctly:
- `claim_decision.py` — calls `decide_claim()` and adds desk guardrails
- `tests/test_module4.py` — locked test file (11 tests)
- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py` — existing functionality
- All other project files

## Tests to Write

No new tests required. The module uses the locked test file `tests/test_module4.py` which has 11 tests covering:
- All three rules passing → approved
- Exactly at limit → passes
- One rupee over limit → manager review
- Different grades have different limits
- Unknown grade → manager review
- 30 days old → passes
- 31 days old → refused (FIN-003)
- Duplicate vendor + date → refused (FIN-008)
- Same vendor, different date → not duplicate
- Duplicate wins over deadline when both fail
- Each check describes what was compared

## Tests to Run

After implementing `decide_claim()`:
1. `uv run pytest tests/test_module4.py` — the 11 module tests
2. `uv run pytest` — all tests including earlier modules
3. Manual test via ask.py: file RC-14.png as E012, should approve automatically
4. `uv run check.py` — code quality checks

## What We Will NOT Do

- Change any file other than `claim_rules.py`
- Add AI calls, file I/O, or database queries inside `decide_claim()`
- Create new test files (the locked tests are sufficient)
- Modify the function signature or docstring
- Add extra features beyond the three rules

## Implementation Approach

**Single unit of work:** Fill in `decide_claim()` with ~40 lines of Python:
1. Build duplicate detection set (5 lines)
2. Parse expense date (1 line)
3. Calculate age in days (1 line)
4. Check FIN-001 and create check dictionary (5 lines)
5. Check FIN-003 and create check dictionary (5 lines)
6. Check FIN-008 and create check dictionary (5 lines)
7. Determine decision and decided_by (10 lines)
8. Return structured result (1 line)

The logic is straightforward: three independent checks, then decision logic based on which checks passed.
