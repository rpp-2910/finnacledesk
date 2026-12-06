# Module 4: Execution Plan

## Files to Change

### `claim_rules.py`
Replace the `raise NotImplementedError` line in `decide_claim()` with the implementation. The function signature and docstring stay as they are. Add a helper function `_normalize_vendor(vendor: str) -> str` above `decide_claim()` to handle the uppercase conversion and space collapsing for duplicate detection.

## Tests to Write

No new test files. The locked test suite `tests/test_module4.py` has 11 tests covering all requirements. I will not change that file.

## Tests to Run

1. **Unit tests for the module**: `uv run pytest tests/test_module4.py` — must pass all 11 tests.
2. **Full test suite**: `uv run pytest` — must pass all tests including earlier modules.
3. **End-to-end through the chat route**: 
   - `uv run ask.py --receipt receipts/RC-14.png --as E012` to upload a receipt
   - `uv run ask.py "Yes, file it" --as E012` to file it
   - Expect output showing "Approved automatically (AUTO-001)"
4. **Code quality**: `uv run check.py` — must pass all checks (type hints, formatting, linting).

## What Will Not Be Done

- No changes to the given files: `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, or any other existing file.
- No changes to the locked test file `tests/test_module4.py`.
- No new test file unless extra tests are needed after the main implementation (and only if time permits).
- No optimization beyond what the requirements specify (the duplicate set is already O(1) lookup, which is sufficient).

## Implementation Order

1. Write `_normalize_vendor()` helper function
2. Implement the three rule checks (FIN-001, FIN-003, FIN-008) in `decide_claim()`
3. Implement the decision logic that chooses approved/refused/manager_review
4. Build the checks array with all required fields
5. Run the tests and fix any failures
6. Run the end-to-end test through ask.py
7. Run check.py for code quality

This is one unit of work: filling in a single function with its helper.
