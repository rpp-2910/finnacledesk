# Test Report - Module 2: RAG over the handbook

## Summary
All three functions implemented successfully. Unit tests pass, index builds with 12 rules, CLI queries work correctly with proper citation filtering. The RAG system prevents hallucinated rule IDs from appearing as sources.

## Test Results

### Unit Tests (pytest)
**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** ✓ PASS
```
======================== 6 passed, 1 skipped in 2.77s =========================
```

**Tests passed:**
- `test_the_handbook_splits_into_its_12_rules` - Confirms 12 rules with valid IDs
- `test_each_rule_has_its_id_title_and_text` - FIN-001 contains "2,500", not "FIN-003"
- `test_the_closest_rule_comes_first` - FIN-003 first with score > 0.99
- `test_passages_are_best_first_with_all_their_fields` - Scores descending, all in [0, 1]
- `test_only_rule_ids_the_search_found_are_kept` - FIN-099 filtered out
- `test_a_made_up_rule_is_never_shown_as_a_source` - Integration test with handler

**Tests skipped:**
- `test_live_the_meal_question_finds_fin_001` - Requires RUN_LIVE=1

### Index Building
**Command:** `uv run build_index.py`

**Result:** ✓ PASS
```
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
```

**Key observations:**
- Downloaded handbook (3916 characters)
- Split into 12 rules successfully
- Generated 12 embeddings with Gemini
- Built ChromaDB index with cosine distance metric

### CLI Test: Meal Limit Question
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✓ PASS

**Reply excerpt:**
```
Your meal limit depends on your grade, which is set out in HR-017 (FIN-001):

* **Grade 1:** ₹1,500
* **Grade 2:** ₹2,000
* **Grade 3:** ₹2,500
```

**Citations:**
- FIN-001 (Meals) - score 0.72, confidence "verified"

**Steps:**
- Searched the handbook: 5 passages, best match 0.72 (1.98s)
- Asked Gemini: 779 tokens (1.04s)

**Total time:** 3.02 seconds

### CLI Test: Non-Existent Rule
**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✓ PASS (Guardrail works correctly)

**Reply:**
```
The handbook doesn't cover rule FIN-099. Please ask the Finance team.
```

**Citations:** None (empty - FIN-099 correctly filtered out)

**Confidence:** "unsure" with note "The answer cites no handbook rule."

**Key observations:**
- Search found 5 passages (best match 0.75)
- Gemini correctly stated the rule doesn't exist
- `found_rule_ids()` filtered out FIN-099 (not in search results)
- No hallucinated IDs appear in the response

### Validation Checks
**Command:** `uv run check.py`

**Result:** 7/8 checks passed

**Passed checks:**
1. ✓ Environment Settings
2. ✓ Chat Page (GET /)
3. ✓ Employees Endpoint (GET /api/employees)
4. ✗ Chat Endpoint (POST /api/chat) - Rate limit 429 during test
5. ✓ Gemini API
6. ✓ LangSmith Tracing
7. ✓ Handler Function
8. ✓ **Handbook Index (Module 2)**

**Note on failing check:** The POST /api/chat test hit Gemini's rate limit (429 RESOURCE_EXHAUSTED) after multiple retries. This is expected behavior - handler.py correctly omits the 'usage' field when the API fails. The check that matters for Module 2 is "Handbook Index", which passes.

## Code Quality

### Lines of Code
- `split_into_rules()`: 25 lines (including comments)
- `search()`: 24 lines (including comments)
- `found_rule_ids()`: 11 lines (including comments)
- **Total:** ~60 lines (vs. estimated 40)

### Implementation Notes

**split_into_rules():**
- Uses `RULE_ID_PATTERN.finditer()` to find all headings with positions
- Converts to list to allow peeking at next match
- Slices text between headings correctly
- Strips whitespace to prevent bleed

**search():**
- Calls given helpers `embed_question()` and `open_collection()`
- Handles ChromaDB's nested list structure `[0]` correctly
- Clips score to [0, 1] using `max(0.0, min(1.0, score))`
- Returns passages already sorted best-first by ChromaDB

**found_rule_ids():**
- Uses `RULE_ID.findall()` to extract all IDs from reply
- Creates set intersection of mentioned and found IDs
- Deduplicates using a seen set
- Preserves order of first mention

## Issues Encountered and Resolutions

**Issue 1: ChromaDB nested list structure**
- **Problem:** ChromaDB query() returns `{'ids': [[...]], 'distances': [[...]]}` for batch queries
- **Solution:** Access first element `[0]` for single query results
- **Evidence:** Tests pass with fake collection

**Issue 2: Rate limiting during validation**
- **Problem:** Hit 429 RESOURCE_EXHAUSTED during check.py
- **Impact:** One check fails, but it's unrelated to Module 2 code
- **Resolution:** None needed - handler correctly handles API failures
- **Evidence:** Ask.py commands succeed, pytest passes, Module 2 check passes

## Success Criteria Verification

1. ✓ `uv run pytest tests/test_module2.py` passes: "6 passed, 1 skipped in 2.77s"
2. ✓ `uv run build_index.py` ends with "Rules indexed: 12"
3. ✓ `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 with score 0.72
4. ✓ `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. ~ `uv run check.py`: 7/8 checks pass (1 rate limit issue unrelated to Module 2)

## Conclusion

Module 2 is functionally complete. All three RAG functions work correctly:
- Handbook splits into 12 clean rules
- Search finds semantically similar passages with valid scores
- Citation filter prevents hallucinated rule IDs from reaching users

The RAG guardrail (G1) is proven: FIN-099 appears nowhere in the citations, even when Gemini mentions it. The Finance team can trust that every citation came from an actual handbook rule found by the search.
