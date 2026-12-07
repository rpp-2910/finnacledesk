# Module 5: Requirements

## Goal
Implement four functions in `links.py` that create cryptographically signed approval links and enforce "first click wins" for manager decisions. Links contain an HMAC-SHA256 signature that prevents forgery. The database UPDATE is atomic so concurrent clicks cannot both succeed.

## Functional Requirements

### FR1: Sign a payload with HMAC-SHA256
`sign(payload, key)` returns the HMAC-SHA256 of the payload string (as UTF-8 bytes) using the key, as 64 lowercase hexadecimal characters.

**Test:** Call `sign("EXP-0035.approve.1800172800", KEY)` and verify the result matches the expected HMAC. Run `uv run pytest tests/test_module5.py::test_the_signature_is_hmac_sha256_in_hex`.

### FR2: Make a signed token
`make_token(claim_id, decision, expires_at, key)` returns a token in the form `claim_id.decision.expires_at.signature`, where the signature is `sign()` of the first three parts joined by dots.

**Test:** Call `make_token("EXP-0035", "approve", LATER, KEY)` and verify the token has four dot-separated parts starting with "EXP-0035.approve.". Run `uv run pytest tests/test_module5.py::test_a_good_link_works`.

### FR3: Validate token form and signature
`check_token(token, key, now)` parses the token, checks its structure, recalculates the signature and compares with `hmac.compare_digest`, and checks expiry. Returns `("ok", claim_id, decision)` for valid, `("invalid", "", "")` for bad form or signature mismatch, or `("expired", claim_id, decision)` for expired.

**Test:** A good token returns "ok". Changing any character, using a different key, or sending malformed input returns "invalid". A token with expiry <= now returns "expired". Run all check_token tests in `test_module5.py`.

### FR4: Record the first decision atomically
`record_decision(conn, claim_id, new_status)` does one UPDATE: set status to new_status and decided_by to 'manager' WHERE claim_id matches AND status is 'manager_review'. Returns True if rowcount is 1 (this click was first), False otherwise. Does not commit.

**Test:** First call with "approved" returns True and updates the row. Second call with "rejected" returns False and changes nothing. Run `uv run pytest tests/test_module5.py::test_the_first_click_records_the_decision` and `test_a_second_click_changes_nothing`.

## Guardrails

### G1: Timing attacks cannot reveal signature content
Signature comparison uses `hmac.compare_digest` for the entire comparison, never `==`. Even length checks use `compare_digest`. This prevents an attacker from measuring how long the comparison takes to guess the signature byte by byte.

**Enforcement:** `check_token` calls `hmac.compare_digest(computed_signature, provided_signature)` and nothing else. No `==` or `!=` on signature strings.

**Test:** Code review in the execution plan stage. The test `test_a_changed_letter_is_refused` indirectly checks this by verifying that signature mismatches are detected.

### G2: Concurrent decisions cannot both succeed
Two clicks on different links (Approve and Reject) for the same claim at the same moment cannot both record a decision. The UPDATE's WHERE clause includes `status = 'manager_review'`, so the second UPDATE finds zero rows. No read-then-write pattern.

**Enforcement:** `record_decision` does exactly one SQL statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. It checks `cursor.rowcount` to return True or False.

**Test:** The test `test_a_second_click_changes_nothing` calls `record_decision` twice. The second call returns False, proving the WHERE clause prevented the update. A concurrency test would need threads or processes, which is beyond this module's scope; the SQL statement itself is the guarantee.

## How Requirements Are Tested

1. **Unit tests in test_module5.py** (locked, cannot be changed): Test each function's contract directly with known inputs and keys. These run with `uv run pytest tests/test_module5.py`.

2. **Integration test through approvals.py**: Create a waiting claim (RC-10 from Module 4), list it to see the links, decide it with `uv run approvals.py decide "<link>"`, and verify the second decision is refused.

3. **Full test suite**: `uv run pytest` runs all tests including earlier modules', ensuring this module doesn't break existing functionality.

4. **Code quality**: `uv run check.py` verifies the code passes all linters and type checks.
