# Execution Plan - Module 1: Gemini API Call

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill the body of `call_gemini(message_text, system_instruction)` function (currently raises `NotImplementedError`).

**What stays the same:** 
- All imports at the top
- `MODEL_NAME` constant
- `GeminiAPIError` class definition  
- The `@traceable` decorator line above the function
- The function signature and docstring

**Implementation approach:**
1. Add a retry decorator using `@retry` from tenacity with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
2. Create an inner function that makes the actual API call
3. Measure total duration from start to finish
4. Create the Gemini client with the API key from environment
5. Call `generate_content()` with model, contents, and config
6. Extract reply text and token counts from the response
7. Return the dict with reply, usage_metadata, and duration
8. Catch any exception after retries exhausted and raise `GeminiAPIError` with details

## Tests to Run

### Unit tests (fake Gemini, no key needed)
Run `uv run pytest tests/test_module1.py` - all 6 non-live tests must pass:
- `test_it_returns_the_answer` - reply field contains response text
- `test_it_returns_the_real_token_counts` - usage_metadata has correct structure
- `test_it_sends_the_question_and_the_instruction` - API called with right params
- `test_it_reports_how_long_the_call_took` - duration is a non-negative number
- `test_a_failure_is_retried` - one failure triggers retry, succeeds on attempt 2
- `test_it_gives_up_after_three_attempts` - exactly 3 attempts before GeminiAPIError

The live test (`test_live_gemini_answers`) will be skipped unless `RUN_LIVE=1`.

### CLI test (real Gemini, needs key)
Run `uv run ask.py "What is FinnacleDesk?" --as E012` - must print JSON response with:
- Non-empty reply field
- usage object with token counts > 0

### Integration check
Run `uv run check.py` - all 7 checks must pass, including "Gemini API" and "Handler Function".

## What We Will Not Do

- **Not changing** any other files: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or `tests/test_module1.py` are locked
- **Not adding** multimodal support (images) - Module 1 is text-only
- **Not adding** conversation history - that comes in Module 3
- **Not changing** the library versions in `pyproject.toml`
- **Not adding** custom logging beyond what's already in the file
- **Not creating** a new test file (the existing tests are sufficient for Module 1)
