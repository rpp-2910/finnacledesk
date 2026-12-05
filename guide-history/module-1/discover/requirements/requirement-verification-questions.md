# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on empty responses
If Gemini returns a response with empty text (`response.text` is empty or whitespace), should we:

**A.** Return an empty string in the `reply` field (treat it as a valid response)  
**B.** Retry the call (treat it as a failure)  
**C.** Raise a `GeminiAPIError` immediately  
**D.** Other (please describe)

**Recommended:** A - The tests and handler don't show special handling for empty replies, so treating it as valid keeps the implementation simple.

[Answer]: A

---

## Question 2: Token count handling when response has no usage_metadata
If Gemini's response doesn't include `usage_metadata` (edge case), should we:

**A.** Return zeros for all token counts  
**B.** Raise a `GeminiAPIError`  
**C.** Retry the call  
**D.** Other (please describe)

**Recommended:** B - LangSmith relies on accurate token counts for cost tracking, so a missing metadata field indicates an unexpected API response that should be treated as an error.

[Answer]: A

---

## Question 3: Duration measurement across retries
The `duration` field should measure:

**A.** Only the final successful call's time  
**B.** The total time including all retry attempts and wait periods  
**C.** The sum of only the actual API call times (excluding waits)  
**D.** Other (please describe)

**Recommended:** B - This gives the user the real wall-clock time from when they sent the message to when they got an answer, which is what matters for user experience.

[Answer]: B

---

## Question 4: Which exceptions should trigger a retry?
The retry decorator should catch and retry on:

**A.** All exceptions from `generate_content()`  
**B.** Only network-related exceptions (connection errors, timeouts)  
**C.** Only specific Gemini API errors (rate limits, overload)  
**D.** Other (please describe)

**Recommended:** A - The tests show `RuntimeError("503 The model is overloaded")` being retried, and we don't know all the exception types Gemini might raise. Catching all exceptions and retrying up to 3 times is safest for reliability.

[Answer]: A

---

## Question 5: Final error message content
When all 3 retry attempts fail, the `GeminiAPIError` message should:

**A.** Include the last exception's message (e.g., "Gemini call failed after 3 attempts: 503 The model is overloaded")  
**B.** Be a generic message only (e.g., "Gemini call failed after 3 attempts")  
**C.** Include detailed debug information (all attempts, timings)  
**D.** Other (please describe)

**Recommended:** A - Gives enough information for debugging while keeping it short. The handler turns it into a friendly message anyway.

[Answer]: A

---

## Assumptions

1. **Environment**: The `GEMINI_API_KEY` is always present in `.env` when calling the live API (the tests mock it, so they don't need a real key).

2. **Response structure**: Gemini's response will have a `.text` attribute for the answer and `.usage_metadata` with `prompt_token_count`, `candidates_token_count`, and `total_token_count` as integers.

3. **Model availability**: The `MODEL_NAME` constant (`gemini-3.5-flash-lite`) is a valid, available model in the Gemini API.

4. **Timing precision**: Measuring duration with `time.time()` or similar gives sufficient precision (sub-second accuracy).

5. **No streaming**: The function uses standard (non-streaming) `generate_content()`, so we get one complete response, not chunks.

6. **System instruction format**: Passing `system_instruction` as a string in `GenerateContentConfig` is the correct way to send it to Gemini (as shown in the test expectations).
