# Module 5: Execution Plan

## Files to change

### 1. `links.py` (the only file that changes)
Implement the four functions that are currently raising `NotImplementedError`:

**`sign(payload, key)`**
- Import `hmac` and `hashlib` at the top of the file
- Compute HMAC-SHA256 of payload (encoded as UTF-8 bytes) using the key
- Return the digest as 64 lowercase hexadecimal characters

**`make_token(claim_id, decision, expires_at, key)`**
- Build the payload by joining claim_id, decision, and expires_at (as a string) with dots
- Call `sign(payload, key)` to get the signature
- Return the four-part token: `payload.signature`

**`check_token(token, key, now)`**
- Split the token by dots; expect exactly 4 parts
- Validate the claim_id matches pattern `EXP-\d+` (EXP- followed by one or more digits)
- Validate the decision is exactly "approve" or "reject"
- Validate the expiry is 1-12 digits (and can be parsed as int)
- Validate the signature is exactly 64 hexadecimal characters
- If any validation fails, return `("invalid", "", "")`
- Recompute the signature for the first three parts
- Compare with `hmac.compare_digest(computed, provided)`
- If signatures don't match, return `("invalid", "", "")`
- Parse expiry as int and compare with now
- If `now >= expiry`, return `("expired", claim_id, decision)`
- Otherwise return `("ok", claim_id, decision)`

**`record_decision(conn, claim_id, new_status)`**
- Execute one UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- Check the cursor's rowcount
- Return `True` if rowcount is 1 (first click), `False` if 0 (second click or claim not waiting)
- Do not commit (the caller manages the transaction)

## Tests to run

1. **`uv run pytest tests/test_module5.py`** — all 9 tests in the locked test file must pass
2. **`uv run pytest`** — all tests including earlier modules must pass
3. **`uv run approvals.py list`** — verify a claim is waiting with Approve/Reject links (RC-10 from Module 4)
4. **`uv run approvals.py decide "<approve_link>"`** — verify decision recorded, second call reports "already recorded"
5. **`uv run check.py`** — verify code quality passes all checks

## What will not be done

- No changes to `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (these are given and locked)
- No new web routes or pages
- No changes to database schema
- No logging or printing of the secret key
- No commit of `data/approval.key` (it's already in `.gitignore`)

## Implementation order

1. Import `hmac` and `hashlib` at the top of `links.py`
2. Implement `sign()` first (it's needed by the other functions)
3. Implement `make_token()` (uses `sign()`)
4. Implement `check_token()` (uses `sign()` to verify)
5. Implement `record_decision()` (independent, database operation)
6. Run all tests to verify

## Security considerations

- Use `hmac.compare_digest()` for all signature comparisons to prevent timing attacks
- The WHERE clause `status = 'manager_review'` ensures atomic first-click wins
- No separate read-then-write pattern that could race
- The key never appears in logs, output, or version control
