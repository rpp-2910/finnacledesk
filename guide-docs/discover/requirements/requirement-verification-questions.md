# Module 4: Requirement Verification Questions

Please answer each question below. Mark your choice (A, B, C, D, or Other) on the [Answer]: line.

---

## Question 1: Vendor normalization for duplicate detection

When comparing vendors to detect duplicates, how should we normalize the vendor name?

**Options:**
- A. Convert to uppercase and collapse multiple spaces to single spaces, trim leading/trailing spaces
- B. Convert to lowercase and remove all spaces
- C. Convert to uppercase and remove all spaces
- D. Case-insensitive comparison only, preserve spacing

**Recommendation:** A — This matches the docstring example ("Cafe  Aroma" becomes "CAFE AROMA") and handles real-world variations like extra spaces while remaining readable.

**Why:** The docstring shows "Cafe  Aroma" matching "CAFE AROMA", which means uppercase + collapsed spaces.

[Answer]: A

---

## Question 2: Date comparison for the deadline rule

The rule says "at most max_age_days old" (30 days passes, 31 fails). Should we calculate age as:

**Options:**
- A. `(today - expense_date).days <= max_age_days` — 30 days old means exactly 30 days between dates
- B. `(today - expense_date).days < max_age_days` — 30 days old means less than 30 days
- C. Compare calendar days, counting the expense date as day 0
- D. Compare calendar days, counting the expense date as day 1

**Recommendation:** A — The test shows expense_date="2026-11-09" passes when today="2026-12-09", which is exactly 30 days. And "2026-11-08" (31 days) fails.

**Why:** The test `test_thirty_days_old_passes` uses 2026-11-09 (30 days before 2026-12-09) and expects it to pass.

[Answer]: A

---

## Question 3: Order of refusal reasons

If a claim fails both FIN-003 (deadline) and FIN-008 (duplicate), which decided_by value should be returned?

**Options:**
- A. FIN-008 (duplicate wins over deadline)
- B. FIN-003 (deadline wins over duplicate)
- C. Whichever rule is checked first
- D. Return both rule IDs

**Recommendation:** A — The test `test_a_duplicate_wins_over_the_deadline` explicitly checks this and expects "FIN-008".

**Why:** The docstring says "refused ... 'FIN-008' if a duplicate, else 'FIN-003' if past the deadline", which makes duplicate the priority.

[Answer]: A

---

## Question 4: When a claim goes to manager review

If the employee's grade has no known meal limit in the rules dict, what should decide_claim return?

**Options:**
- A. ("manager_review", "") — anything not clearly fine goes to a person
- B. ("refused", "FIN-001") — no limit means it fails the meal limit rule
- C. Skip the FIN-001 check and only check FIN-003 and FIN-008
- D. Use a default limit of 0

**Recommendation:** A — The docstring says "otherwise 'manager_review' with decided_by '' (for example ... no limit known for the grade)" and the test `test_no_known_limit_for_the_grade_goes_to_the_manager` expects manager_review.

**Why:** Explicitly stated in docstring and tested.

[Answer]: A

---

## Question 5: Structure of the checks array

Each check in the returned list should include which fields?

**Options:**
- A. rule_id, name, checked, passed — exactly as specified in the docstring
- B. rule_id, checked, passed — omit the name field
- C. rule_id, name, description, checked, passed — add a description
- D. rule_id, result — simplified structure

**Recommendation:** A — The docstring specifies the exact structure, and the test `test_each_check_says_what_was_compared` verifies that "checked" exists and "passed" is a boolean.

**Why:** Contract is clear and tested.

[Answer]: A

---

## Question 6: Expense date input format

The claim dict contains expense_date as a string in YYYY-MM-DD format. Should we:

**Options:**
- A. Parse it to datetime.date using date.fromisoformat() for comparison
- B. Keep it as a string and compare strings
- C. Assume it's already a date object
- D. Parse it with strptime

**Recommendation:** A — The docstring specifies "expense_date (YYYY-MM-DD)" as a string, the rules say "Compare dates as dates (datetime.date), never as text", and date.fromisoformat() is the standard way to parse ISO format.

**Why:** The rules explicitly require date comparison, not text comparison.

[Answer]: A

---

## Assumptions

Based on the docstring, tests, and task rules, I am making these assumptions:

1. **All three rules are always checked** — The result always includes three checks in the checks array (FIN-001, FIN-003, FIN-008), regardless of whether earlier rules failed. This gives complete visibility into what was evaluated.

2. **The checks appear in rule order** — FIN-001, then FIN-003, then FIN-008, as listed in the docstring.

3. **Earlier claims vendor and date are already strings** — The earlier_claims list contains dicts with "vendor" (string) and "expense_date" (string in YYYY-MM-DD format).

4. **Empty grade string means unknown** — An empty string "" for grade means the employee's grade is not known, triggering manager_review.

5. **The duplicate set is case-insensitive** — We build the set once with normalized vendor names, so the lookup is O(1) per claim.

Please confirm your answers above or note if any assumption should change.
