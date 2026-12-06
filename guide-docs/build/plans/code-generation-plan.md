# Code Generation Plan: Module 3b

## Step 1: Implement the guard in `guard.py`
- [x] Import `re` for regex pattern matching
- [x] Define the regex pattern to find staff IDs: `E\d{3}` (case-insensitive)
- [x] In `refusal_for(text, asker_id)`:
  - Find all staff IDs in the text using `re.findall()` with `re.IGNORECASE`
  - Convert asker_id to uppercase for comparison
  - Check if any found ID (uppercased) differs from the asker's ID
  - If yes, return `{"title": "Access restricted", "reason": "You can only view your own expense claims and data."}`
  - Otherwise return `None`

## Step 2: Define the State TypedDict in `agent.py`
- [x] Import `TypedDict` from `typing`
- [x] Import `ClientSession` from `mcp`
- [x] Import `types` from `google.genai`
- [x] Import `StateGraph, START, END` from `langgraph.graph`
- [x] Import the helpers from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Define `State` as a `TypedDict` with fields:
  - `conversation`: list of `types.Content`
  - `tools`: list of dict
  - `asker_id`: str
  - `session`: `ClientSession`
  - `reply`: str
  - `steps`: list of dict
  - `ai_calls`: int
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `tool_results`: list of dict

## Step 3: Implement the model step
- [x] Define `async def model_step(state: State) -> State:`
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add the model's usage metadata to the token counters
- [x] Append the model's Content to the conversation
- [x] Append `ai_step(state["ai_calls"], result)` to the steps list
- [x] If the model returned text (not just tool calls), save it as `state["reply"]`
- [x] Return the updated state

## Step 4: Implement the tool step
- [x] Define `async def tool_step(state: State) -> State:`
- [x] Get the tool calls from the last message in the conversation (the model's reply)
- [x] For each tool call:
  - Record the start time
  - Call `await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`
  - Catch exceptions and store them as the result
  - Calculate the elapsed time
  - Append `tool_step(call.name, result, seconds)` to the steps list
  - Append `{"name": call.name, "data": result}` to `tool_results` (skip if exception)
  - Collect `(call, result_or_error)` tuples for the tool reply
- [x] Append `tool_reply(calls_and_results)` to the conversation
- [x] Return the updated state

## Step 5: Implement the routing edge
- [x] Define `def route_after_model(state: State) -> str:`
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS`: if yes, return `END`
- [x] Get the last message in the conversation (the model's reply)
- [x] Check if it has any tool calls: if yes, return `"tools"`
- [x] Otherwise return `END`

## Step 6: Build and run the graph
- [x] In `answer(session, text, asker_id)`:
  - Call `await list_tools(session)` to get the MCP server's tools
  - Create the initial conversation: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - Create the initial state dict with all fields initialized
  - Create a `StateGraph(State)`
  - Add node "model" with `model_step`
  - Add node "tools" with `tool_step`
  - Add edge from `START` to "model"
  - Add conditional edge from "model" with `route_after_model` mapping to `{"tools": "tools", END: END}`
  - Add edge from "tools" to "model"
  - Compile the graph: `graph.compile()`
  - Invoke: `result = await app.ainvoke(initial_state)`
  - Return a dict with `reply`, `steps`, `ai_calls`, token counts, and `tool_results` from the final state

## Step 7: Verify the implementation
- [x] Run `uv run pytest tests/test_module3b.py` and confirm all tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with no AI or tool calls
- [x] Run `uv run check.py` and confirm all checks pass
