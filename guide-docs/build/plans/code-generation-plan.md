# Module 5: Code Generation Plan

## Step 1: Import the required modules
- [x] Add `import hmac` and `import hashlib` at the top of `links.py`
- [x] Add `import re` for regex-based token parsing

**Why:** We need `hmac` and `hashlib` for HMAC-SHA256 signatures, and `re` to parse and validate the token format atomically (as approved in Question 2).

---

## Step 2: Implement `sign()` function
- [x] Create HMAC object with `hmac.HMAC(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return `hexdigest()` to get the 64-character lowercase hex string

**Why:** This is the foundation for both creating and verifying signatures. The docstring specifies UTF-8 encoding and lowercase hex output.

---

## Step 3: Implement `make_token()` function
- [x] Build the payload string as `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`

**Why:** Simple concatenation. The token structure is fixed by the requirements (claim_id.decision.expiry.signature).

---

## Step 4: Implement `check_token()` function
- [x] Handle edge cases: if `token` is None or empty, return `("invalid", "", "")`
- [x] Use regex pattern `r'^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$'` to match and extract parts
- [x] If regex doesn't match, return `("invalid", "", "")`
- [x] Extract claim_id, decision, expiry_str, provided_signature from regex groups
- [x] Convert expiry_str to int
- [x] Reconstruct payload as `f"{claim_id}.{decision}.{expiry_str}"` and compute expected signature with `sign()`
- [x] Compare signatures using `hmac.compare_digest(provided_signature, expected_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Check if `now >= int(expiry_str)`; if so, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

**Why:** This follows the approved strategy (Question 2: use regex to parse atomically, Question 1: validate hex format, Question 3: expired when now >= expiry, Question 4: handle empty input). Using `hmac.compare_digest()` enforces Guardrail G1 (timing-safe comparison).

---

## Step 5: Implement `record_decision()` function
- [x] Execute UPDATE query: `"UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'"`
- [x] Bind parameters: `(new_status, claim_id)`
- [x] Get the cursor and check `cursor.rowcount`
- [x] Return `cursor.rowcount == 1`

**Why:** The WHERE clause includes `status = 'manager_review'` to implement "first click wins" (Guardrail G2). No transaction control code, as `approvals.py` manages transactions (Guardrail G3). Returning `rowcount == 1` matches the approved strategy (Question 6).

---

## Step 6: Run Module 5 tests
- [x] Execute `uv run pytest tests/test_module5.py -v` and verify all 10 tests pass

**Why:** These locked tests validate each function's contract directly. If they pass, the functions work correctly in isolation.

---

## Step 7: Run all tests for regression check
- [x] Execute `uv run pytest` and verify all tests (Modules 1-5) pass

**Why:** Ensures we haven't broken any existing functionality from earlier modules.

---

## Step 8: Test live integration with approvals CLI
- [x] Run `uv run approvals.py list` and verify it shows waiting claim(s) with Approve/Reject links
- [x] Copy one Approve link
- [x] Run `uv run approvals.py decide "<link>"` and verify output "Decision recorded: approved"
- [x] Run the same command again and verify output "Decision already recorded"

**Why:** These integration tests prove the full flow works: link generation, validation, and "first click wins" behavior in the real system.

---

## Step 9: Run code quality check
- [x] Execute `uv run check.py` and verify all checks pass

**Why:** Ensures code style and catches common errors.

---

## Step 10: Write test report
- [x] Document all test results with quoted output
- [x] Confirm each success criterion from the module prompt

**Why:** You need real evidence that everything works before approval. No summaries—actual command output.
