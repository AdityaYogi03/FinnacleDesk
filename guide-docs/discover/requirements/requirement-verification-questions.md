# Module 5: Requirements Verification Questions

## Question 1: HMAC signature validation approach
When checking a token's signature, should we reject tokens where the signature part has the right length (64 characters) but contains non-hexadecimal characters, or should we let `hmac.compare_digest()` handle the comparison regardless?

**Options:**
- A) Reject if signature contains non-hex characters (validate form strictly before comparison)
- B) Let `hmac.compare_digest()` compare even if signature has non-hex characters (simpler, still secure)
- C) Accept uppercase hex digits as valid (A-F) in addition to lowercase
- D) Other (please describe)

**Recommended:** A
**Why:** The docstring says "64 hex characters" and the test verifies this. Strict validation matches the specification and fails fast on malformed input.

[A]:

---

## Question 2: Token parsing strategy
When a token doesn't match the expected four-part format (claim_id.decision.expiry.signature), should we validate each part's format individually (e.g., claim_id looks like "EXP-\d+", decision is "approve" or "reject"), or just split on dots and check the count?

**Options:**
- A) Validate each part's format strictly (claim ID pattern, decision in allowed list, expiry all digits, signature 64 hex)
- B) Only check that there are exactly 4 parts separated by dots, let other checks happen later
- C) Use regex to parse and validate the entire token in one step
- D) Other (please describe)

**Recommended:** C
**Why:** The docstring describes the exact format. A single regex (the one in `approvals.py`) parses and validates atomically, making the code clear and preventing partial validation.

[C]:

---

## Question 3: Expiry boundary condition
When checking if a token is expired, the docstring says "now is at or after the expiry". Should we treat the expiry timestamp as the last valid second (expires at expiry+1) or the first invalid second (expires at expiry)?

**Options:**
- A) Expired when `now >= expiry` (expiry timestamp is first invalid second)
- B) Expired when `now > expiry` (expiry timestamp is last valid second)
- C) Other (please describe)

**Recommended:** A
**Why:** The test `test_an_expired_link_is_refused()` explicitly checks both `NOW - 1` (expired) and `NOW` (also expired), confirming that expiry is the first invalid second.

[A]:

---

## Question 4: Empty or whitespace-only tokens
How should `check_token()` handle empty strings, None, or whitespace-only input?

**Options:**
- A) Return ("invalid", "", "") for all malformed input including empty/None
- B) Raise an exception for None, return invalid for empty string
- C) Strip whitespace before checking, so "  valid-token  " works
- D) Other (please describe)

**Recommended:** A
**Why:** The test passes `""` and expects `("invalid", "", "")`. Treating all bad input uniformly (no exceptions) keeps the calling code simple.

[A]:

---

## Question 5: Database transaction behavior in record_decision()
The rule says `record_decision()` doesn't commit because `approvals.py` manages the transaction. Should we set any isolation level or pragma, or just run the UPDATE and return?

**Options:**
- A) Just run the UPDATE and check rowcount; no transaction commands
- B) Run BEGIN before UPDATE to ensure atomic operation
- C) Set PRAGMA or isolation level for safety
- D) Other (please describe)

**Recommended:** A
**Why:** The docstring says "approvals.py runs this inside its own transaction", and looking at `approvals.py`, it already does `BEGIN IMMEDIATE` and `COMMIT`/`ROLLBACK`. Adding transaction control here would conflict.

[A]:

---

## Question 6: Row count interpretation
When the guarded UPDATE returns rowcount 1, it means this click was first. Should we explicitly check `== 1`, or treat any non-zero as success?

**Options:**
- A) Return `rowcount == 1` (exactly one row changed means success)
- B) Return `rowcount > 0` (any rows changed means success)
- C) Check that rowcount is 0 or 1, raise exception if it's something else
- D) Other (please describe)

**Recommended:** A
**Why:** The claim_id is a primary key, so at most one row can match. Checking `== 1` is precise and matches the "this click was first" semantics exactly.

[A]:

---

## Assumptions

1. The secret key in `data/approval.key` is always exactly 32 bytes (the test uses 32-byte keys).
2. Claim IDs follow the pattern `EXP-\d+` (uppercase EXP, hyphen, one or more digits).
3. The only valid decisions are "approve" and "reject" (lowercase).
4. The expiry timestamp is a Unix timestamp (seconds since 1970-01-01 UTC) that fits in a 12-digit decimal string.
5. The database schema has `claim_id` as primary key and `status` as a column, so the WHERE clause `claim_id = ? AND status = 'manager_review'` can match at most one row.
