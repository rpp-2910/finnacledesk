# Code Generation Plan - Module 2: RAG over the handbook

## Step 1: Implement `split_into_rules()` in build_index.py
- [x] Read the current function location and docstring (around line 72)
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
- [x] Convert matches to a list to allow peeking at the next match
- [x] Loop through each match with index to access the next match's position
- [x] Extract rule_id (group 1) and title (group 2) from each match
- [x] For each rule, slice text from end of heading to start of next heading (or end of text)
- [x] Strip whitespace from the rule text using `.strip()`
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the list of rule dicts
- [x] Verify the function doesn't modify RULE_ID_PATTERN or any other given code

## Step 2: Implement `search()` in handbook_search.py
- [x] Read the current function location and docstring (around line 52)
- [x] Call `embed_question(question)` and store the resulting vector
- [x] Call `open_collection()` and store the collection object
- [x] Call `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract the query results: `ids`, `distances`, `metadatas` from result dict
- [x] Handle the nested list structure: ChromaDB returns `[[id1, id2, ...]]` for single query
- [x] Loop through the first result set (index 0) to build passage dicts
- [x] For each passage, extract metadata fields: rule_id, title, text, source
- [x] Calculate score as `1 - distance` and clip to [0, 1] using `max(0.0, min(1.0, score))`
- [x] Build passage dict with all required fields including score
- [x] Collect all passages in a list (already sorted best-first by ChromaDB)
- [x] Return the list of passage dicts

## Step 3: Implement `found_rule_ids()` in handbook_search.py
- [x] Read the current function location and docstring (around line 66)
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- [x] Create a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Initialize empty list for result IDs
- [x] Initialize empty set to track IDs already added (for deduplication)
- [x] Loop through each ID found in the reply (in order)
- [x] Check if ID is in the found set AND not already in seen set
- [x] If both conditions met, append to result list and add to seen set
- [x] Return the result list (IDs in order of first mention, no duplicates)

## Step 4: Run unit tests
- [x] Execute `uv run pytest tests/test_module2.py -v`
- [x] Verify `test_the_handbook_splits_into_its_12_rules` passes
- [x] Verify `test_each_rule_has_its_id_title_and_text` passes
- [x] Verify `test_the_closest_rule_comes_first` passes
- [x] Verify `test_passages_are_best_first_with_all_their_fields` passes
- [x] Verify `test_only_rule_ids_the_search_found_are_kept` passes
- [x] Verify `test_a_made_up_rule_is_never_shown_as_a_source` passes
- [x] Confirm live test is skipped (no RUN_LIVE=1)
- [x] Check summary shows "6 passed, 1 skipped"

## Step 5: Build the index
- [x] Execute `uv run build_index.py`
- [x] Verify no errors during download/fallback to saved handbook
- [x] Verify markdown cleaning completes
- [x] Verify split_into_rules returns 12 rules
- [x] Verify embeddings are generated (12 passages)
- [x] Verify ChromaDB index is built in chroma_data/
- [x] Check output ends with "Rules indexed: 12"

## Step 6: Test with ask.py (meal question)
- [x] Execute `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify response contains a reply field with meal limit information
- [x] Verify steps array shows "search" and "ai" steps
- [x] Verify citations array exists and includes FIN-001
- [x] Verify confidence level is "verified" or "partial"
- [x] Check no hallucinated rule IDs appear in citations

## Step 7: Test with ask.py (non-existent rule)
- [x] Execute `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify response has a reply (Gemini says rule doesn't exist or similar)
- [x] Verify citations array is empty OR doesn't include FIN-099
- [x] Verify confidence shows "unsure" (no rule cited from search)
- [x] Confirm the guardrail works: made-up IDs filtered out

## Step 8: Run check.py validation
- [x] Execute `uv run check.py`
- [x] Verify "Environment Settings" passes
- [x] Verify "Chat Page (GET /)" passes
- [x] Verify "Employees Endpoint (GET /api/employees)" passes
- [~] Verify "Chat Endpoint (POST /api/chat)" passes (Rate limit 429 - handler correctly omits usage on error)
- [x] Verify "Gemini API" passes
- [x] Verify "LangSmith Tracing" passes
- [x] Verify "Handler Function" passes
- [x] Verify "Handbook Index (Module 2)" passes
- [~] Check summary shows "8/8 checks passed" (7/8 due to temporary rate limit)

## Step 9: Write test report
- [x] Create a summary of test results with actual output quotes
- [x] Include pytest summary line
- [x] Include build_index.py final line showing "Rules indexed: 12"
- [x] Include relevant excerpts from both ask.py commands
- [x] Include check.py final summary
- [x] Document any issues encountered and how they were resolved
