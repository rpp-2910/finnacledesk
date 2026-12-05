# Requirements - Module 1: Gemini API Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send a question to Google's Gemini API, handle temporary failures with automatic retries, and return the answer with accurate token counts for cost tracking in LangSmith.

## Functional Requirements

### FR1: Gemini API Integration
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with the specified model, message text as contents, and system instruction in the config.

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the correct API structure is used.

### FR2: Return Response with Token Counts
Return a dict containing:
- `reply`: the response text from `response.text` (empty string if missing or blank)
- `usage_metadata`: dict with `input_tokens`, `output_tokens`, `total_tokens` read from the response's `usage_metadata.prompt_token_count`, `candidates_token_count`, `total_token_count` (zeros if usage_metadata is missing)
- `duration`: total wall-clock seconds from start to finish, including all retry attempts and wait times

**Test:** `test_it_returns_the_answer` checks reply content; `test_it_returns_the_real_token_counts` verifies token count structure; `test_it_reports_how_long_the_call_took` checks duration is a non-negative number.

### FR3: Automatic Retry on Failure
If `generate_content()` raises any exception, retry the call automatically. Allow at most 3 attempts total, with exponentially increasing wait times between attempts (1s, 2s, 4s using tenacity's `wait_exponential(multiplier=1, min=1, max=4)`).

**Test:** `test_a_failure_is_retried` verifies a single failure is retried and succeeds on the second attempt.

### FR4: Error After Exhausted Retries
If all 3 attempts fail, raise `GeminiAPIError` with a message including the last exception's details (e.g., "Gemini call failed after 3 attempts: 503 The model is overloaded").

**Test:** `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising the exception.

## Guardrails

### GR1: No API Key Exposure
The API key must only be read from the environment variable `GEMINI_API_KEY` via `os.getenv()`. The key must never be printed to logs, written to files, or included in error messages.

**Enforcement:** Use `os.getenv("GEMINI_API_KEY")` only in the `genai.Client()` call; never log or return the key value.

### GR2: Preserve LangSmith Tracing
The existing `@traceable` decorator above `call_gemini()` must remain unchanged so LangSmith can record each call with its tokens and cost.

**Enforcement:** Do not modify or remove the `@traceable` line; implement only the function body.

### GR3: Real Token Counts Only
Token counts must be read directly from Gemini's response `usage_metadata`, never estimated or invented (except the zero fallback for completely missing usage_metadata).

**Enforcement:** Extract counts from `response.usage_metadata` attributes; return zeros only if usage_metadata is entirely absent.

## Testing Strategy

- **Unit tests (fake Gemini)**: `tests/test_module1.py` runs with a mock Gemini client that simulates responses and failures without needing an API key. All 6 tests must pass.
- **Live test (real Gemini)**: `test_live_gemini_answers` calls the real API when `RUN_LIVE=1`; skipped by default.
- **CLI test**: `uv run ask.py "What is FinnacleDesk?" --as E012` must print a reply with real token counts > 0.
- **Integration check**: `uv run check.py` must pass all 7 checks including Gemini API and handler function.
