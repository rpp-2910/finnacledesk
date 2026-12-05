# Execution Plan - Module 2: RAG over the handbook

## Overview
Fill three functions in two existing files to implement retrieval-augmented generation. No new files, no changes to given helpers or tests.

## Files to Change

### 1. `build_index.py` - Split handbook into rules
**Function:** `split_into_rules(text)` (line ~72)

**Current state:** Raises `NotImplementedError`

**What to implement:**
- Use the given `RULE_ID_PATTERN` regex to find all rule headings (e.g., `### **FIN-001 Meals**`)
- Extract rule_id (group 1) and title (group 2) from each match
- For each rule, capture text from the end of its heading to the start of the next heading (or end of text)
- Strip leading/trailing whitespace from each rule's text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

**How to verify:** 
- `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` - confirms 12 rules with valid IDs
- `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text` - confirms FIN-001 has "2,500" but not "FIN-003"
- `uv run build_index.py` - should end with "Rules indexed: 12"

### 2. `handbook_search.py` - Search for similar passages
**Function:** `search(question)` (line ~52)

**Current state:** Raises `NotImplementedError`

**What to implement:**
- Call `embed_question(question)` to get the question's embedding vector
- Call `open_collection()` to get the ChromaDB collection
- Call `collection.query(query_embeddings=[vector], n_results=TOP_K)` to find closest passages
- Extract results from the query response (ids, distances, metadatas)
- For each result, build a passage dict with:
  - rule_id, title, text, source from metadata
  - score = max(0.0, min(1.0, 1 - distance)) clipped to [0, 1]
- Return passages sorted best-first (highest score first)

**How to verify:**
- `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` - FIN-003 first with score > 0.99
- `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields` - descending scores, all in [0, 1]
- With `RUN_LIVE=1`: meal question returns FIN-001 in top 3

### 3. `handbook_search.py` - Filter to real rule IDs only
**Function:** `found_rule_ids(reply, passages)` (line ~66)

**Current state:** Raises `NotImplementedError`

**What to implement:**
- Use the given `RULE_ID` regex to find all rule IDs in the reply text (pattern `\b[A-Z]+-\d{3}\b`)
- Create a set of rule IDs that the search actually found: `{p["rule_id"] for p in passages}`
- Iterate through the reply's IDs in the order they appear
- Keep only IDs that are in the found set
- Remove duplicates (each ID appears only once, first mention wins)
- Return as a list in order of first mention

**How to verify:**
- `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` - FIN-099 filtered out
- `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source` - integration test with handler
- `uv run ask.py "What does rule FIN-099 say?" --as E012` - no citation for non-existent FIN-099

## Files That Will NOT Change

- `build_index.py` - download, clean, embed, build_index functions (given)
- `handbook_search.py` - open_collection, embed_question (given)
- `handler.py` - all code (uses our functions but doesn't change)
- `tests/test_module2.py` - locked, do not modify
- `main.py`, `ui/`, `gemini_client.py`, `ask.py`, `check.py` - no changes
- `pyproject.toml` - ChromaDB stays at 1.5.9

## Test Strategy

### Unit tests (no API key needed)
1. Split 12 rules from saved handbook
2. Search with fake embedder returns FIN-003 first
3. Filter keeps only found IDs in reply order

### Integration test (mocked)
4. Handler citations show only FIN-001, not hallucinated FIN-099

### Live test (requires API key, run with RUN_LIVE=1)
5. Real search finds FIN-001 for meal question

### End-to-end verification
6. `uv run build_index.py` - builds index with 12 rules
7. `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
8. `uv run ask.py "What does rule FIN-099 say?" --as E012` - no FIN-099 citation
9. `uv run check.py` - all 8 checks pass

## What We Will NOT Do

- Change the download or embedding logic (given)
- Modify ChromaDB version or configuration (pinned at 1.5.9)
- Add new test files (locked tests are sufficient)
- Change handler.py's search integration (already correct)
- Add logging or caching (keep it simple)
- Optimize performance (12 rules is small enough)

## Estimated Work

- `split_into_rules()`: ~15 lines (regex finditer, loop, dict building)
- `search()`: ~15 lines (call helpers, loop results, build dicts)
- `found_rule_ids()`: ~10 lines (regex findall, set intersection, deduplication)

Total: ~40 lines of Python, all in existing functions.
