# Requirement Verification Questions - Module 2

## Question 1: Handling rule text boundaries
When splitting rules, should a rule's text include everything until the next rule heading (including blank lines), or should trailing whitespace be trimmed?

**Options:**
- A) Include all text including trailing blank lines (preserve exact spacing)
- B) Strip leading and trailing whitespace from each rule's text ✓ (Recommended)
- C) Keep trailing whitespace but strip leading
- D) Other (please describe)

**Why B:** The tests check that FIN-001's text contains "2,500" but not "FIN-003", which means we need clean boundaries. Trimming whitespace makes the text cleaner for embedding and display, and matches typical text processing practice.

[Answer]: B

---

## Question 2: Score range when distance is negative or greater than 1
ChromaDB can sometimes return negative distances or distances > 1 due to floating-point rounding. How should we handle this when calculating score = 1 - distance?

**Options:**
- A) Clip to [0, 1] range using max(0, min(1, score)) ✓ (Recommended)
- B) Use absolute value: score = 1 - abs(distance)
- C) Trust ChromaDB's values without bounds checking
- D) Other (please describe)

**Why A:** The requirement states "score from 0 to 1". Clipping ensures we always stay in that range even with floating-point edge cases, which makes the score reliable for downstream logic (like the confidence level check at 0.7).

[Answer]: A

---

## Question 3: Order of rule IDs when reply mentions the same ID multiple times
If a reply says "Per FIN-001... and later FIN-003... also FIN-001 again", should found_rule_ids() return FIN-001 once or twice?

**Options:**
- A) Return each ID only once, in order of first mention ✓ (Recommended)
- B) Return IDs every time they appear (with duplicates)
- C) Return alphabetically sorted unique IDs
- D) Other (please describe)

**Why A:** The requirement says "in the order the reply first names them", which implies each ID appears once. The citation list in handler.py uses this to show sources, and duplicate sources would be confusing. The test shows ["FIN-001"] not ["FIN-001", "FIN-001"].

[Answer]: A

---

## Question 4: Case sensitivity for rule ID matching
Should we match rule IDs case-sensitively (FIN-001) or also accept fin-001, Fin-001?

**Options:**
- A) Case-sensitive: only FIN-001, AUTO-001 (uppercase) ✓ (Recommended)
- B) Case-insensitive: match fin-001, FIN-001, etc.
- C) Normalize Gemini's reply to uppercase before matching
- D) Other (please describe)

**Why A:** The handbook uses uppercase (FIN-001, AUTO-001), the given RULE_ID pattern matches uppercase letters `[A-Z]+`, and the tests use uppercase. Gemini typically preserves the casing from the context passages, so this should work naturally.

[Answer]: A

---

## Question 5: What if no rules match the RULE_ID_PATTERN?
In split_into_rules(), what should happen if the handbook text has no matches for RULE_ID_PATTERN?

**Options:**
- A) Return an empty list [] ✓ (Recommended)
- B) Raise an exception
- C) Return the entire text as one rule with id "UNKNOWN"
- D) Other (please describe)

**Why A:** The calling code in build_index.py already checks `if not rules:` and exits with an error message. Returning [] lets the caller decide how to handle it, following the principle of separation of concerns.

[Answer]: A

---

## Question 6: Embedding dimension mismatch or search failures
If open_collection() or embed_question() fails in search(), should we raise the exception or return an empty list?

**Options:**
- A) Raise the exception and let handler.py catch it ✓ (Recommended)
- B) Return an empty list []
- C) Log the error and return empty list
- D) Other (please describe)

**Why A:** handler.py already has a try/except around search_handbook() that continues without passages on error. Raising the exception provides better error messages for debugging, and the caller already handles it gracefully.

[Answer]: A

---

## Assumptions
1. The handbook format is stable: rules always start with `### **RULE-ID Title**` matching RULE_ID_PATTERN
2. Rule IDs are unique in the handbook (no duplicate FIN-001 entries)
3. ChromaDB query() returns results with 'distances' and 'metadatas' fields as documented
4. The passages list from search() has at least one passage when non-empty (TOP_K >= 1)
5. Gemini's reply is plain text (no markdown formatting that would hide rule IDs)
6. The .env file contains a valid GEMINI_API_KEY (required for embed_question)
