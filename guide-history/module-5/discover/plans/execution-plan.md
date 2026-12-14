# Module 5: Execution Plan

## Files to Change

### 1. `links.py` (modify)
Fill in the four empty functions with their implementations:
- `sign()`: Use `hmac.HMAC()` with `hashlib.sha256` to create the signature, then return `.hexdigest()`
- `make_token()`: Call `sign()` on the payload `f"{claim_id}.{decision}.{expires_at}"`, then return the payload with signature appended
- `check_token()`: Use regex to parse and validate the token format, verify the signature with `hmac.compare_digest()`, check expiry against `now`
- `record_decision()`: Execute one UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`, return `cursor.rowcount == 1`

**Order:** I'll implement them in dependency order: `sign()` first (no dependencies), then `make_token()` (uses `sign()`), then `check_token()` (uses `sign()`), then `record_decision()` (independent).

## Tests to Write

No new test files. The locked tests in `tests/test_module5.py` already cover all requirements. I will run:
1. `uv run pytest tests/test_module5.py` to verify the four functions
2. `uv run pytest` to ensure no regression in earlier modules
3. `uv run approvals.py list` to see live links
4. `uv run approvals.py decide "<link>"` to test the full flow
5. `uv run check.py` to verify code style

## What We Will Not Do

- Not changing any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Not adding new features beyond the four required functions
- Not creating extra test files (the locked tests are sufficient)
- Not modifying the database schema or the key file location
- Not adding logging or printing inside the functions (keep them pure)
- Not optimizing or refactoring code outside `links.py`

## Implementation Notes

**Why this order works:** `sign()` and `make_token()` are straightforward (hash and concatenate). `check_token()` needs the same hash logic as `sign()` to verify. `record_decision()` is independent database logic. Implementing in this order means each function can be tested immediately after writing it.

**Human control point:** You approved the requirements, which lock in the security decisions (timing-safe comparison, atomic UPDATE). The code I write will follow those requirements exactly—no guessing, no "improvements" beyond what you've approved.
