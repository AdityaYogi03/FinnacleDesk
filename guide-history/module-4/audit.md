# Module 4 Audit Trail

## Start, 2026-12-13T15:19:38Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the module prompt, existing code (`claim_rules.py`, `claim_decision.py`, `tests/test_module4.py`), checklist, and G.U.I.D.E. workflow. Created folder structure and audit trail.
**Decision:** Starting Module 4. This module builds `decide_claim()` in `claim_rules.py`, a pure Python function that decides whether a claim is approved, refused, or needs manager review using three rules: FIN-001 (meal limit by grade), FIN-003 (30-day deadline), and FIN-008 (duplicates).


## Requirements, 2026-12-13T15:21:47Z
**Student said:** "ok continue"
**Done:** Moving to Requirements stage. Writing verification questions.
**Decision:** Proceeding to gather requirements clarifications.


## Requirements, 2026-12-13T15:28:37Z
**Student said:** "i updated the requirnment and gave my answers now proceed"
**Done:** Received answers to verification questions (all recommended options: A, A, C, A, A). Writing requirements document.
**Decision:** Proceeding to write requirements.md with the confirmed design.


## Requirements approved, 2026-12-13T15:32:19Z
**Student said:** "approved move ahead"
**Done:** Requirements document approved with all checklist items passing.
**Decision:** Requirements complete. Moving to Execution Plan stage.


## Execution Plan approved, 2026-12-13T15:33:26Z
**Student said:** "approved move ahead"
**Done:** Execution plan approved with all checklist items passing.
**Decision:** Execution plan complete. Moving to Code Generation Plan stage.


## Code Generation Plan approved, 2026-12-13T15:34:53Z
**Student said:** "approved move ahead"
**Done:** Code generation plan approved with all checklist items passing.
**Decision:** Code generation plan complete. Moving to Code and Test Run stage.


## Code and Test Run approved, 2026-12-13T15:43:28Z
**Student said:** "yes finish"
**Done:** Code implementation complete. All tests passed: 11 module tests, 43 total tests, manual test approved RC-14 as AUTO-001, all check.py quality checks passed.
**Decision:** Moving to Finish stage. Writing final audit entry and preparing for commit.


## Finish, 2026-12-13T15:44:01Z
**Student said:** Proceeding to final checks before commit
**Done:** Module 4 complete. Implemented `decide_claim()` in `claim_rules.py` with three financial rules (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicates) in pure Python. All 11 module tests pass, all 43 project tests pass, manual test approved RC-14 automatically, all quality checks pass.
**Decision:** Module 4 complete and ready for commit. The function is 47 lines of pure Python that decides claims based on facts, not AI output, making it immune to manipulation by malicious receipt text.

## Deliverable Summary

**File changed:** `claim_rules.py` — implemented `decide_claim()` function

**What it does:**
1. Builds a set of normalized (vendor, date) pairs from earlier claims for O(1) duplicate detection
2. Parses dates as `datetime.date` objects and calculates age in days
3. Checks FIN-001: amount ≤ meal limit for grade (₹1,500/₹2,000/₹2,500)
4. Checks FIN-003: expense age ≤ 30 days
5. Checks FIN-008: not a duplicate (same normalized vendor + date)
6. Returns structured decision: approved (AUTO-001) if all pass, refused (FIN-008/FIN-003) if rule fails, manager_review if ambiguous
7. Each check includes rule_id, name, description of what was compared, and pass/fail status

**Why it's trustworthy:**
- Pure function: no AI calls, no file I/O, no database, no system clock
- Deterministic vendor matching: uppercase + collapse whitespace
- Date arithmetic, not string comparison
- Fail-safe: anything unclear goes to manager, never to automatic approval

**Tests passed:**
- 11/11 module tests (test_module4.py)
- 43/43 total tests (including earlier modules)
- Manual test: RC-14 approved as AUTO-001
- 8/8 quality checks (check.py)
