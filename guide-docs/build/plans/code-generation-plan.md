# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Create the retry-wrapped inner function
- [x] Define an inner function `_make_call()` inside `call_gemini()` that will perform the actual API call
- [x] Apply the `@retry` decorator from tenacity with:
  - `stop_after_attempt(3)` - maximum 3 attempts total
  - `wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, 2s, 4s between attempts
  - `reraise=True` - let the last exception propagate if all attempts fail

**Why an inner function:** The retry decorator needs to wrap the API call itself, but we also need to measure total duration outside the retry logic. An inner function lets us separate these concerns cleanly.

### Step 2: Measure start time
- [x] Record `start_time = time.time()` at the beginning of the function body, before any API calls or retries

**Why measure at the start:** We want the duration to include all retry attempts and wait periods, so we capture the wall-clock time from the moment the function is called.

### Step 3: Implement the API call in the inner function
- [x] Create `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Create `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Return the response object

**Why this structure:** This matches the exact API pattern specified in the requirements and tested by `test_it_sends_the_question_and_the_instruction`.

### Step 4: Call the inner function with error handling
- [x] Wrap the call to `_make_call()` in a try-except block
- [x] Catch all exceptions (the retry decorator will have already retried 3 times before raising)
- [x] Raise `GeminiAPIError` with a message like `f"Gemini call failed after 3 attempts: {str(e)}"` where `e` is the caught exception

**Why catch all exceptions:** After 3 failed attempts, any exception means we can't reach Gemini. The handler turns this into a friendly message for the user.

### Step 5: Extract the response data
- [x] Get reply text: `reply = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Check if `response.usage_metadata` exists
- [x] If yes, extract: `input_tokens = response.usage_metadata.prompt_token_count`, `output_tokens = response.usage_metadata.candidates_token_count`, `total_tokens = response.usage_metadata.total_token_count`
- [x] If no, use zeros: `input_tokens = 0`, `output_tokens = 0`, `total_tokens = 0`

**Why these defaults:** Empty string for missing text (treat as valid response), zeros for missing usage_metadata (as per student's choice A in Question 2).

### Step 6: Calculate duration and return result
- [x] Calculate `duration = time.time() - start_time`
- [x] Return a dict with three keys:
  - `"reply": reply`
  - `"usage_metadata": {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": total_tokens}`
  - `"duration": duration`

**Why this structure:** The tests and handler expect exactly these field names and structure. LangSmith reads the usage_metadata for cost tracking.

### Step 7: Remove the placeholder NotImplementedError
- [x] Delete the line `raise NotImplementedError("Module 1: fill in call_gemini()")`

**Why:** This placeholder was just marking the function as incomplete.
