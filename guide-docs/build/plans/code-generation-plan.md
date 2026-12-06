# Module 4: Code Generation Plan

## Implementation Steps

### Step 1: Write the vendor normalization helper function
- [x] Add `_normalize_vendor(vendor: str) -> str` above `decide_claim()`
- [x] Convert vendor to uppercase with `.upper()`
- [x] Split into words, rejoin with single spaces: `" ".join(vendor.split())`
- [x] Return the normalized string

**Why:** This handles "Cafe  Aroma " becoming "CAFE AROMA", which is what the duplicate detection needs. Building it once as a helper means both the current claim and earlier claims use the same logic.

### Step 2: Parse the expense date and build the duplicate set
- [x] Parse `claim["expense_date"]` to a date object using `date.fromisoformat()`
- [x] Build a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims`
- [x] For each item in earlier_claims, normalize the vendor and add `(normalized, item["expense_date"])` to the set

**Why:** Parsing the date once at the start avoids repeating it. The set gives O(1) lookup for duplicates. We store the date string in the set, not a parsed date, because that's what we're comparing.

### Step 3: Check FIN-001 meal limit
- [x] Get the employee's grade from `claim["grade"]`
- [x] Look up the grade in `rules["meal_limit"]` to get the limit (or None if not found)
- [x] Check if the grade exists and `claim["amount"] <= limit`
- [x] Build the check dict with rule_id "FIN-001", name "Meal limit for grade", checked showing grade/amount/limit, passed True/False
- [x] Store the passed result in a variable `meal_ok`

**Why:** We need to know if the grade has a limit before we can approve. The "checked" string must show what was compared so a person can review it.

### Step 4: Check FIN-003 submission deadline
- [x] Calculate age in days: `age_days = (today - expense_date).days`
- [x] Check if `age_days <= rules["max_age_days"]`
- [x] Build the check dict with rule_id "FIN-003", name "Submitted within deadline", checked showing expense_date/today/age, passed True/False
- [x] Store the passed result in a variable `deadline_ok`

**Why:** We compare date objects, not strings. The age calculation is the number of whole days between the two dates.

### Step 5: Check FIN-008 duplicate detection
- [x] Normalize the current claim's vendor
- [x] Look up `(normalized_vendor, claim["expense_date"])` in the duplicate set
- [x] Check passes if the tuple is NOT in the set (not a duplicate)
- [x] Build the check dict with rule_id "FIN-008", name "Not a duplicate", checked showing vendor/date, passed True/False
- [x] Store the passed result in a variable `duplicate_ok`

**Why:** A tuple lookup in a set is O(1). We use the original expense_date string from the claim, not the parsed date object.

### Step 6: Decide the outcome
- [x] If `duplicate_ok` is False, return decision "refused" with decided_by "FIN-008"
- [x] Else if `deadline_ok` is False, return decision "refused" with decided_by "FIN-003"
- [x] Else if `meal_ok` is False (over limit or no limit for grade), return decision "manager_review" with decided_by ""
- [x] Else all three passed, return decision "approved" with decided_by "AUTO-001"

**Why:** This implements FR4 decision logic. Duplicate wins over deadline (both are refusals). Anything not clearly approved goes to manager review.

### Step 7: Return the result dict
- [x] Build the result dict with keys "decision", "decided_by", "checks"
- [x] The checks list has the three check dicts in order: FIN-001, FIN-003, FIN-008
- [x] Return the result

**Why:** The contract specifies the return shape. The caller (claim_decision.py) expects these exact keys.

### Step 8: Run the tests and verify
- [x] Run `uv run pytest tests/test_module4.py` and check all 11 tests pass
- [x] Run `uv run pytest` and check all tests pass (including earlier modules)
- [x] Run the end-to-end test with RC-14.png
- [x] Run `uv run check.py` and verify no errors

**Why:** The tests confirm the logic is correct. The end-to-end test proves it works through the full flow. check.py confirms code quality.
