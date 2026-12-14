# Requirement Verification Questions — Module 4

## Question 1: Rule execution order when multiple rules fail
If a claim fails both the duplicate check (FIN-008) and the deadline check (FIN-003), which rule should `decided_by` report?

A. FIN-008 (duplicate check runs first and wins)  
B. FIN-003 (deadline check)  
C. Both rules as a list  
D. Other (please describe)

**Recommended:** A — The docstring says "a duplicate wins over the deadline," and the test `test_a_duplicate_wins_over_the_deadline` confirms this.

[A]:

---

## Question 2: Vendor normalization details
When comparing vendors for duplicates, should "Cafe  Aroma" (two spaces) match "CAFE AROMA" (capitals, one space)?

A. Yes, normalize by converting to uppercase and collapsing all whitespace to single spaces  
B. Yes, normalize by stripping leading/trailing spaces and converting to uppercase, but keep internal spacing as-is  
C. Yes, remove all whitespace entirely before comparing  
D. Other (please describe)

**Recommended:** A — The docstring says "ignoring capitals and extra spaces," and the test shows "Cafe  Aroma " (with trailing space) matching "CAFE AROMA."

[A]:

---

## Question 3: Date comparison for the 30-day rule
The rule says "at most max_age_days old passes (30 days passes, 31 fails)." If today is Dec 9 and the expense is Nov 9, is that 30 days?

A. Yes, Nov 9 to Dec 9 is exactly 30 days (inclusive counting)  
B. No, that's 31 days  
C. Calculate as `(today - expense_date).days <= 30`  
D. Other (please describe)

**Recommended:** C — The test `test_thirty_days_old_passes` has expense_date "2026-11-09" with today as 2026-12-09, which is exactly 30 days using `(today - expense_date).days`.

[C]:

---

## Question 4: Check structure details
Each check dictionary should contain what fields?

A. `{"rule_id": str, "name": str, "checked": str, "passed": bool}`  
B. `{"rule_id": str, "name": str, "checked": str, "passed": bool, "reason": str}`  
C. `{"rule_id": str, "passed": bool}`  
D. Other (please describe)

**Recommended:** A — The docstring specifies this exact structure, and `test_each_check_says_what_was_compared` verifies it.

[A]:

---

## Question 5: What to return when a claim is exactly at the meal limit
If an employee with grade "3" submits a claim for exactly ₹2,500 (the grade 3 limit), should this be approved or sent to manager review?

A. Approved (at or under the limit passes)  
B. Manager review (only under the limit passes)  
C. Other (please describe)

**Recommended:** A — The docstring says "at or under the limit" and `test_exactly_at_the_meal_limit_passes` confirms ₹2,500 for grade 3 is approved.

[A]:

---

## Assumptions

1. **The three checks always run:** Even if FIN-001 fails, we still run FIN-003 and FIN-008 to populate the full `checks` list, because `claim_decision.py` displays all checks to the user.

2. **Empty grade string means unknown:** When `grade` is `""` (empty string), there's no meal limit to check against, so the claim goes to manager review.

3. **Earlier claims list structure:** Each item in `earlier_claims` has at least `vendor` (string) and `expense_date` (string in "YYYY-MM-DD" format).

4. **Date format in claim:** The `expense_date` field in both `claim` and `earlier_claims` is a string in "YYYY-MM-DD" format that we'll parse using `datetime.date.fromisoformat()`.

5. **The `checks` list order:** The checks appear in the order the rules are evaluated: FIN-001, FIN-003, FIN-008.

Please fill in [Answer]: for each question. If all answers are the recommended option, just reply "all recommended."
