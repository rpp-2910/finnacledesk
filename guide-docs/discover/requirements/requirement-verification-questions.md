# Module 5: Requirement Verification Questions

## Questions

### 1. Token expiry boundary: when exactly does a link expire?
The docstring says "expired" when `now` is at or after the expiry. So a link with expiry 1800172800 is expired at exactly 1800172800, not one second later?

A. Yes, expired at exactly the expiry timestamp (now >= expiry)  
B. Expired one second after (now > expiry)  
C. Other (please describe)

**Recommended:** A — the test checks `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, which passes NOW as both expiry and now, so "at or after" means `>=`.

[Answer]: A

---

### 2. Invalid token: what should check_token return for empty claim_id or decision in invalid cases?
When a token is invalid (bad form or bad signature), the function returns `("invalid", "", "")` per the docstring. Should this apply to all invalid cases, including when parsing fails?

A. Yes, return empty strings for claim_id and decision in all invalid cases  
B. Return the parsed values even if signature fails  
C. Other (please describe)

**Recommended:** A — the docstring says "For 'invalid', return '' for claim_id and decision", and the tests check this.

[Answer]: A

---

### 3. Claim ID validation: should check_token verify the claim ID format (EXP-####)?
The docstring says "claim IDs look like EXP-0035". Should check_token reject tokens where the claim_id part doesn't match this pattern?

A. Yes, check that claim_id matches the pattern EXP-\d+ (one or more digits)  
B. No, only check the overall token structure (four dot-separated parts with right lengths)  
C. Other (please describe)

**Recommended:** A — the docstring explicitly says "wrong form: claim IDs look like EXP-0035", and test_a_badly_formed_token_is_refused tests `"EXP-0035.pay.1800172800." + "a" * 64` as badly formed (the decision "pay" is wrong), suggesting strict validation.

[Answer]: A

---

### 4. Decision validation: are only "approve" and "reject" valid?
The token format includes decision as approve or reject. Should check_token reject other values like "pay" or "deny"?

A. Yes, only "approve" and "reject" are valid  
B. Accept any non-empty decision value  
C. Other (please describe)

**Recommended:** A — `approvals.py` has `DECISIONS = {"approve": "approved", "reject": "rejected"}`, and the test rejects "pay" as badly formed.

[Answer]: A

---

### 5. Signature comparison: the rule says use hmac.compare_digest. Should this apply even for obviously wrong signatures (wrong length)?
The rule says "Compare signatures with hmac.compare_digest, never with ==". Should we use it for all comparisons, or is it safe to do a quick length check first with ==?

A. Use hmac.compare_digest for all signature comparisons, even length checks  
B. Check length with ==, then use compare_digest for the actual value  
C. Other (please describe)

**Recommended:** B — checking length with `==` doesn't reveal timing information about the signature's content. We use `compare_digest` for the actual signature bytes to prevent timing attacks that could guess the signature byte by byte.

[Answer]: A

---

### 6. Database transaction: should record_decision validate that claim_id exists before the UPDATE?
The rule says "Don't read the status first and then write". Should we check that the claim exists, or just rely on the UPDATE's WHERE clause?

A. Just do the UPDATE; if the claim doesn't exist or isn't waiting, rowcount will be 0  
B. Check that the claim exists first, then do the guarded UPDATE  
C. Other (please describe)

**Recommended:** A — the guarded UPDATE with WHERE status = 'manager_review' handles all cases: non-existent claim, already-decided claim, or claim waiting for a different approver. The rowcount tells us whether this click was first.

[Answer]: A

---

## Assumptions

1. **HMAC-SHA256 produces 64 hexadecimal characters** (256 bits = 32 bytes = 64 hex chars). The signature part of the token is exactly 64 characters of lowercase hex.

2. **The expiry timestamp is in seconds since Unix epoch (1970-01-01 00:00:00 UTC)**, matching Python's `int(datetime.timestamp())` format. It fits in a 32-bit or 64-bit integer; the docstring says 1 to 12 digits (`\d{1,12}`).

3. **The key is a bytes object** (not a string), passed directly to hmac without encoding.

4. **The payload to sign is the first three parts joined by dots**, exactly as they appear in the token: `"EXP-0035.approve.1795755245"` (claim_id, decision, expiry as a decimal integer string, with two dots).

5. **record_decision updates only the status and decided_by columns**; it doesn't touch other columns like submitted_on or amount.

6. **The database connection is already in a transaction** (or will be wrapped by the caller in approvals.py), so record_decision only does the UPDATE and returns the result. It doesn't BEGIN or COMMIT.
