# Execution Plan: Module 3a

## Files to Change

**1. `finnacle_mcp_server/server.py`**
- Add an empty Pydantic model `GetMyExpenseClaimsInput` with no fields
- Add the `get_my_expense_claims()` tool function decorated with `@mcp.tool()`
- Inside the tool: read asker_id from meta, validate it exists, read and filter the CSV, sort by expense_date descending, return as JSON

This is the only application file that changes.

## Tests to Write

No new tests needed. The module provides `tests/test_module3a.py` which is locked and complete. It has seven tests covering:
- Tool exists in the MCP server
- Employees see only their own claims
- Claims come newest first
- All required fields are present
- Tool accepts no inputs
- Calls without asker fail with an error
- Unknown employees get empty results

## What Will Not Be Done

**Helper scripts:** The success criteria mention `tools_check.py` but that script already exists (it's how we verify the tool works). We're not building it in this module.

**Agent integration:** Part 3b (a later module) will build the agent that decides when to call this tool. In this module the chat page doesn't use the tool yet; we verify it only through the command-line checks.

**Data validation beyond structure:** We won't validate that amounts are positive, dates are in range, or status values are from a fixed set. The CSV is given data, stable and correct.

**Caching:** Each call reads the CSV fresh. For six claims this is fine; if the data grew we'd add caching, but that's out of scope here.
