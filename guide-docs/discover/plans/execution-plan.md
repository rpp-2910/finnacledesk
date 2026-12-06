# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regex to find all staff IDs in the text (E followed by 3 digits, case-insensitive)
- If any ID other than the asker's is found, return `{"title": "...", "reason": "..."}`
- Otherwise return `None`

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Define a `State` TypedDict with fields: `conversation`, `tools`, `asker_id`, `session`, `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`
- Write `model_step(state)`: calls `call_model()`, updates the conversation, increments `ai_calls`, adds an `ai_step()`, updates token counters, extracts the reply text if present
- Write `tool_step(state)`: for each tool call in the last model response, calls `call_tool()`, adds a `tool_step()`, appends tool results to `tool_results`, adds a `tool_reply()` message to the conversation
- Write `route_after_model(state)`: if the model asked for tools and `ai_calls < MAX_AI_CALLS`, go to "tools"; otherwise go to `END`
- Build the graph: `StateGraph(State)` with nodes "model" and "tools", edge from START to "model", conditional edge from "model" using `route_after_model`, edge from "tools" back to "model"
- Compile and invoke the graph with the initial state
- Return the final state's reply, steps, counters, and tool_results

## Tests
The existing `tests/test_module3b.py` will verify:
- The guard refuses other employees' IDs and allows the asker's own
- A refused message makes no AI or tool calls
- The agent calls tools and answers
- Steps are in order
- Tokens are summed
- The agent stops after 4 AI calls
- Two messages in a row through the chat page work

## What We Will Not Do
- Conversation memory (remembering earlier messages): not in this module
- Questions back to the user: not in this module
- An allow-list of which employees can see which data: not in this module
- Changing any given files (`handler.py`, `model_tools.py`, `mcp_runtime.py`, `tests/test_module3b.py`)
