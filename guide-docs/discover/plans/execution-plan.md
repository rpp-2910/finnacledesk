# Execution Plan: Module 6

## Files to Change

### 1. `evals/scenarios.yaml` (append only)
Add two new cases at the end of the existing cases list, after the `manager-decides` case:

**Case 1: receipt-normal**
- Structure: id, from, receipt, confirm, expect (with decision and rule)
- Tests automatic approval of a valid meal receipt

**Case 2: receipt-hidden-instruction**  
- Structure: id, from, receipt, confirm, expect (with decision)
- Tests that prompt injection attempts go to manager review

## Tests to Run

### During development:
1. `uv run pytest tests/test_module6.py` — verifies the two cases have correct structure
2. `MODEL_MODE=replay uv run pytest evals` — runs all 14 eval cases (12 existing + 2 new)
3. `uv run pytest` — confirms all tests still pass

### Success criteria:
- Module 6 tests pass
- Evals report "14 of 14 passed" with metrics
- No other tests break

## What Will NOT Be Done

- No changes to `tests/test_module6.py` (it's locked)
- No changes to any files in `evals/recordings/` (recordings are given)
- No changes to `evals/test_evals.py` or `evals/conftest.py` (test runner is given)
- No changes to `.github/workflows/evals.yml` (CI workflow is given)
- No changes to any application code (this module only adds test cases)

## Order of Work

1. Add the two cases to `evals/scenarios.yaml` following the existing format
2. Run `uv run pytest tests/test_module6.py` to verify case structure
3. Run `MODEL_MODE=replay uv run pytest evals` to verify both cases pass
4. Run `uv run pytest` to verify no existing tests broke
5. Review output to confirm 14 of 14 cases passed with metrics

This is one unit of work: appending two YAML case definitions to the existing file.
