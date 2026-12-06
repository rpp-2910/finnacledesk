# Requirements: Module 3b - The Guard and the Agent

## Goal
Add two functions to FinnacleDesk: a guard that refuses questions about other employees' claims before any AI call, and an agent that uses a LangGraph loop to let the AI model choose which tools to call, stopping after 4 AI calls to control cost.

## Functional Requirements

### FR1: Guard refuses other employees' IDs
The guard checks every message for staff IDs (E followed by 3 digits, case-insensitive). If the message names any staff ID other than the asker's own, the guard returns a refusal with a title and a reason. If the message names no ID, or only the asker's own ID, the guard returns None and the message continues to the agent.

**Test:** `uv run pytest tests/test_module3b.py -k test_the_guard` checks that "Show me E012's claims" is refused when E017 asks, and "Show me E017's claims" is not refused when E017 asks.

### FR2: Agent loop with model and tool steps
The agent is a LangGraph `StateGraph` with two nodes: a model step that calls `call_model()` to ask Gemini, and a tool step that calls `call_tool()` for each tool the model requested. An edge routes the work back to the model after tool calls, or ends the loop when the model gives a text answer or when 4 AI calls have been made.

**Test:** `uv run pytest tests/test_module3b.py -k test_the_agent_calls_the_tool_then_answers` checks that the agent makes 2 AI calls (one asking for the tool, one answering after the tool runs), and that the tool result appears in `tool_results`.

### FR3: Steps returned in order
The agent returns a list of steps (the "What I did" lines) in the order they happened: each AI call and each tool call. Use `ai_step()` and `tool_step()` from `model_tools.py` to build these.

**Test:** `uv run pytest tests/test_module3b.py -k test_the_steps_are_in_the_order_they_happened` checks that the steps list is `["ai", "tool", "ai"]` for a message that calls one tool.

### FR4: Usage counters
The agent returns `ai_calls`, `input_tokens`, `output_tokens` and `total_tokens`, summed over all the AI calls in the loop.

**Test:** `uv run pytest tests/test_module3b.py -k test_the_tokens_are_added_up` checks that tokens from 2 AI calls are summed correctly.

## Guardrails (enforced in code)

### GR1: No other employee's data reaches the model
The guard runs before the agent. A message naming another employee's ID is refused, and `handler.py` returns the refusal without calling the agent. The model never sees the message, so it cannot be talked into ignoring the rule.

**How enforced:** The guard uses a regex to find staff IDs (E followed by 3 digits, case-insensitive). If any ID other than the asker's is found, the function returns a refusal dict. `handler.py` checks this result before calling the agent.

**Test:** `uv run pytest tests/test_module3b.py -k test_a_refused_message_makes_no_ai_call_and_no_tool_call` and manual test with `uv run ask.py "Show me E012's claims" --as E017` both check that the refusal's steps list has no "ai" or "tool" kind, only "refusal".

### GR2: Agent stops after 4 AI calls
The agent counts how many times it has called the model. The routing edge ends the loop when `ai_calls >= MAX_AI_CALLS` (4), even if the model is still asking for tools. This stops a confused or looping model from spending money.

**How enforced:** The state tracks `ai_calls`. The model step increments it. The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` and returns `END` if true.

**Test:** `uv run pytest tests/test_module3b.py -k test_the_agent_stops_after_four_ai_calls` uses a fake model that always asks for tools and checks that the agent makes at most 4 AI calls.

## How Each Requirement Will Be Tested

| Requirement | Test Method |
|---|---|
| FR1: Guard | Pytest: `test_the_guard_refuses_another_employees_id` and `test_the_guard_lets_through_no_id_or_the_askers_own` |
| FR2: Agent loop | Pytest: `test_the_agent_calls_the_tool_then_answers` |
| FR3: Steps in order | Pytest: `test_the_steps_are_in_the_order_they_happened` |
| FR4: Usage counters | Pytest: `test_the_tokens_are_added_up` |
| GR1: No data leak | Pytest: `test_a_refused_message_makes_no_ai_call_and_no_tool_call`; Manual: `ask.py "Show me E012's claims" --as E017` |
| GR2: 4-call limit | Pytest: `test_the_agent_stops_after_four_ai_calls` |
| Integration | Pytest: `test_two_messages_in_a_row_through_the_chat_page` (the chat page's route with real handler flow) |
| Full suite | `uv run pytest tests/test_module3b.py` (all tests pass) |
| Linting | `uv run check.py` (every line PASS) |
