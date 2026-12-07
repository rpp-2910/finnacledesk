# Module 5: Code Generation Plan

## Step 1: Add imports to links.py
- [x] Add `import hmac` at the top
- [x] Add `import hashlib` at the top
- [x] Keep the existing `import sqlite3`

## Step 2: Implement sign()
- [x] Remove the `raise NotImplementedError` line
- [x] Encode the payload string as UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC object: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Get the hexadecimal digest: `h.hexdigest()`
- [x] Return the digest (already lowercase)

## Step 3: Implement make_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`

## Step 4: Implement check_token()
- [x] Remove the `raise NotImplementedError` line
- [x] Split the token by dots: `parts = token.split(".")`
- [x] Check there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Unpack parts: `claim_id, decision, expiry_str, provided_sig = parts`
- [x] Validate claim_id matches `EXP-\d+` pattern using regex or manual check
- [x] Validate decision is "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits and can be parsed as int
- [x] Validate provided_sig is exactly 64 hex characters (all in `0-9a-fA-F`)
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Build the payload from first three parts: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute the expected signature: `computed_sig = sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(computed_sig, provided_sig)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Parse expiry as int: `expiry = int(expiry_str)`
- [x] Check if expired: `if now >= expiry: return ("expired", claim_id, decision)`
- [x] Return `("ok", claim_id, decision)`

## Step 5: Implement record_decision()
- [x] Remove the `raise NotImplementedError` line
- [x] Execute the UPDATE statement: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?", (new_status, "manager", claim_id, "manager_review"))`
- [x] Check the rowcount: `return cursor.rowcount == 1`
- [x] Do not commit (caller manages transaction)

## Step 6: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` and verify all pass
- [x] Run `uv run pytest` and verify all tests including earlier modules pass
- [x] Run `uv run approvals.py list` and verify a claim is waiting with links
- [x] Run `uv run approvals.py decide "<approve_link>"` and verify "Decision recorded: approved"
- [x] Run the same decide command again and verify "Decision already recorded"
- [x] Run `uv run check.py` and verify all checks pass
- [x] Write test report with actual output from each command
