# Module 4: Requirements

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim should be approved, refused, or sent to a manager for review. The decision applies three finance rules in pure Python code, with no AI call, no file access, no database query, and no clock. This keeps the decision logic testable and safe from prompt injection.

## Functional Requirements

### FR1: Check FIN-001 meal limit by grade
The claim amount must be at or under the meal limit for the employee's grade. The limits are in the `rules` dict: grade "1" allows ₹1,500, grade "2" allows ₹2,000, and grade "3" allows ₹2,500 per meal. A claim exactly at the limit passes. A claim one rupee over goes to manager review, not approval.

**Test:** Claims at ₹2,500 for grade "3" are approved; ₹2,501 goes to manager review. Claims at ₹1,800 for grade "1" go to manager review (over limit), but pass for grade "2" (under limit).

### FR2: Check FIN-003 submission deadline
The expense must be at most `max_age_days` old (30 days). Calculate age as `(today - expense_date).days`. An expense exactly 30 days old passes. An expense 31 days old is refused with decided_by "FIN-003". Parse the expense_date string (YYYY-MM-DD) to a date object using `date.fromisoformat()` before comparing.

**Test:** With today as 2026-12-09, an expense_date of "2026-11-09" (30 days) passes. "2026-11-08" (31 days) is refused.

### FR3: Check FIN-008 duplicate detection
Refuse the claim if any item in `earlier_claims` has the same vendor and expense_date. Normalize vendor names by converting to uppercase and collapsing multiple spaces to single spaces, with leading and trailing spaces trimmed. Build a set of `(normalized_vendor, expense_date)` pairs once from `earlier_claims` at the start, so each lookup is O(1). A duplicate is refused with decided_by "FIN-008".

**Test:** A claim for vendor "Cafe  Aroma " on "2026-12-07" is refused if earlier_claims contains vendor "CAFE AROMA" on "2026-12-07". The same vendor on a different date is not a duplicate.

### FR4: Decision logic
Return one of three decisions:
- **"approved"** with decided_by "AUTO-001" only if all three rules pass.
- **"refused"** with decided_by "FIN-008" if a duplicate is found, else "FIN-003" if past the deadline. A duplicate takes priority over the deadline.
- **"manager_review"** with decided_by "" (empty string) for anything not clearly fine: amount over the meal limit, or no limit known for the grade (empty grade string or grade not in the rules dict).

**Test:** A claim that is both a duplicate and past the deadline returns decided_by "FIN-008". A claim with grade "" (unknown) goes to manager review even if the amount is small.

### FR5: Return complete check details
Return a dict with keys `decision`, `decided_by`, and `checks`. The `checks` list has three items, one per rule, in order: FIN-001, FIN-003, FIN-008. Each check is a dict with:
- `rule_id`: the rule identifier (string)
- `name`: a short description of what the rule checks (string)
- `checked`: what was compared, written as a human-readable sentence (string)
- `passed`: True if the check passed, False otherwise (boolean)

**Test:** Every check in the returned list has a non-empty "checked" string and a boolean "passed" value.

## Guardrails

**G1: No side effects**  
`decide_claim()` is a pure function. It reads only its arguments and returns only its result. It does not call an AI model, read files, query a database, or access the system clock. This makes it easy to test, and impossible for an attacker to inject a prompt that changes the decision.

**How enforced:** The function signature takes all inputs as arguments. The tests run without any keys, files, or database setup.

**G2: Fail safe to manager review**  
If any condition is unclear or unexpected (grade not in the rules dict, grade is an empty string, amount is over the limit), the decision is "manager_review", never "approved". Only claims that clearly pass all three rules are approved automatically.

**How enforced:** The decision logic checks for a known grade with a known limit before approving. Any missing or failed check triggers manager_review.

**G3: Duplicate detection is case-insensitive and space-tolerant**  
Vendors match even if one has extra spaces or different capitals. This prevents an employee from filing the same receipt twice by changing "Cafe Aroma" to "CAFE  AROMA".

**How enforced:** Normalize all vendor names to uppercase with collapsed spaces before comparing. The normalization function applies to both the current claim and all earlier claims.

## How Each Requirement Will Be Tested

- **FR1 (meal limit):** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager` in `tests/test_module4.py`.
- **FR2 (deadline):** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.
- **FR3 (duplicate):** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`.
- **FR4 (decision logic):** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`.
- **FR5 (check details):** `test_each_check_says_what_was_compared`.
- **All requirements together:** Run `uv run pytest tests/test_module4.py` and verify all tests pass. Then run the full suite with `uv run pytest` to ensure earlier modules still work. Finally, test through the chat page route with `uv run ask.py --receipt receipts/RC-14.png --as E012` followed by `uv run ask.py "Yes, file it" --as E012`, expecting "Approved automatically (AUTO-001)".
