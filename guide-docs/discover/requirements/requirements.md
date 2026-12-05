# Requirements - Module 2: RAG over the handbook

## Goal
Implement retrieval-augmented generation (RAG) so FinnacleDesk answers questions from the Finance handbook, not from Gemini's training data. The desk must show only real rule IDs as sources, never made-up ones like FIN-099.

## Functional Requirements

### FR1: Split handbook into individual rule passages
`split_into_rules(text)` in `build_index.py` parses the cleaned handbook markdown and returns a list of 12 rule dictionaries, one per rule, in the order they appear.

**Each rule dict contains:**
- `rule_id`: The rule identifier (e.g., "FIN-001", "AUTO-001") extracted from the heading
- `title`: The rule title (e.g., "Meals", "Local conveyance")
- `text`: The rule's content from after its heading until the next heading, with leading/trailing whitespace trimmed
- `full_content`: The string `f"{rule_id} {title}\n\n{text}"` that gets embedded

**How tested:** `uv run pytest tests/test_module2.py` passes `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()`. The test checks that FIN-001's text contains "2,500" (from its own content) but not "FIN-003" (the next rule).

### FR2: Search for semantically similar passages
`search(question)` in `handbook_search.py` finds the TOP_K (5) handbook passages most similar to the question by embedding comparison, returning them best-match first.

**Each passage dict contains:**
- `rule_id`, `title`, `text`, `source`: From ChromaDB metadata
- `score`: Similarity score from 0.0 (unrelated) to 1.0 (identical), calculated as `1 - cosine_distance` and clipped to [0, 1]

**How tested:** `uv run pytest tests/test_module2.py` passes `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()`. The fake embedder points at FIN-003, which must come first with score > 0.99. The live test `test_live_the_meal_question_finds_fin_001()` (run with `RUN_LIVE=1`) confirms "What is my meal limit?" returns FIN-001 in the top 3.

### FR3: Filter rule IDs to only those actually found
`found_rule_ids(reply, passages)` in `handbook_search.py` extracts rule IDs (pattern `[A-Z]+-\d{3}`) from Gemini's reply text and keeps only those that appear in the search results, in the order the reply first mentions them (no duplicates).

**Example:** Reply says "Per FIN-099 and FIN-001, meals are covered (FIN-001)." Search found [FIN-001, FIN-003]. Result: `["FIN-001"]` (FIN-099 filtered out, FIN-001 deduplicated).

**How tested:** `uv run pytest tests/test_module2.py` passes `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()`. The integration test confirms handler.py's citations list shows only FIN-001, not the hallucinated FIN-099.

## Non-Functional Requirements

### NFR1: Use existing infrastructure
- Use the given `RULE_ID_PATTERN` regex in `build_index.py` for consistency
- Use the given `embed_question()` and `open_collection()` helpers
- Use the given `RULE_ID` regex pattern in `handbook_search.py` for extraction
- Keep ChromaDB at version 1.5.9 as pinned in the project

### NFR2: No API key exposure
Never print, log, or return API keys. Keys stay in `.env` and are loaded via `os.getenv()`.

### NFR3: Graceful error handling
If search fails (missing index, API error), `search()` raises the exception so `handler.py` can catch it and continue without handbook passages, as it already does in Module 1.

## Guardrails

### G1: Prevent made-up rule IDs from appearing as sources
**What must never happen:** A rule ID that Gemini invents (like FIN-099) appearing in the citations list shown to users.

**How enforced:** 
1. `found_rule_ids()` uses a set intersection: only IDs in both the reply AND the passages list are kept
2. `handler.py` builds citations from `found_rule_ids()`, so filtered IDs never reach the UI
3. Test `test_a_made_up_rule_is_never_shown_as_a_source()` verifies this with a mock that makes Gemini mention FIN-099

### G2: Preserve rule text boundaries
**What must never happen:** One rule's text containing the next rule's content, which would embed wrong information and mislead answers.

**How enforced:**
1. `split_into_rules()` stops each rule's text at the next heading that matches `RULE_ID_PATTERN`
2. Text is trimmed to remove accidental whitespace bleed
3. Test `test_each_rule_has_its_id_title_and_text()` checks FIN-001 does not contain "FIN-003"

### G3: Score range validity
**What must never happen:** Scores outside [0, 1] breaking downstream logic (e.g., confidence level checks at 0.7 in handler.py).

**How enforced:**
1. `search()` clips the score: `max(0.0, min(1.0, 1 - distance))`
2. Test `test_passages_are_best_first_with_all_their_fields()` verifies all scores satisfy `0.0 <= s <= 1.0`

## Success Criteria
Module 2 is complete when all these pass:

1. ✓ `uv run pytest tests/test_module2.py`: All tests pass (live test skipped without RUN_LIVE=1)
2. ✓ `uv run build_index.py`: Ends with "Rules indexed: 12"
3. ✓ `uv run ask.py "What is my meal limit?" --as E012`: Citations include FIN-001 and no made-up IDs
4. ✓ `uv run ask.py "What does rule FIN-099 say?" --as E012`: No citation for FIN-099 (it doesn't exist)
5. ✓ `uv run check.py`: All 8 checks pass
