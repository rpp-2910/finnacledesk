# Requirements: Module 3a - Expense Claims Tool

## Goal
Add `get_my_expense_claims` tool to the MCP server so employees can retrieve their own expense claims. The tool enforces strict privacy: an employee sees only their own claims, never anyone else's.

## Functional Requirements

**FR1: Return only the asker's claims**
The tool reads `data/expense_claims.csv`, filters rows where `employee_id` matches the asker, and returns them as a JSON array, newest first (sorted by `submitted_on` descending).

*Test:* `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` verify E017 sees only EXP-0033, and E012 sees EXP-0031 then EXP-0027.

**FR2: Include all claim fields**
Each claim in the result has: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates stay as YYYY-MM-DD strings, amounts as numbers (rupees).

*Test:* `test_each_claim_has_the_described_fields` checks all eight fields are present and `expense_date` has the right format.

**FR3: Accept no inputs**
The tool's input schema has zero properties. The model cannot pass an employee ID or any other parameter.

*Test:* `test_the_tool_takes_no_inputs` checks the tool's `inputSchema` has no properties.

**FR4: Empty result when no claims exist**
If the asker has no claims, or is an unknown employee, return an empty JSON array `[]`.

*Test:* `test_an_unknown_employee_gets_no_claims` calls the tool as E999.

## Guardrails

**G1: Asker comes from system, never from model**
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. The desk sets this; the model never sees it or writes it.

*Enforcement:* The tool has zero inputs (FR3), so the model has no way to specify an employee. The code reads meta with getattr().

*Test:* The entire test suite: every call uses `call_tool(session, TOOL, {}, asker_id)` which puts `asker_id` in meta, never in arguments.

**G2: Refuse calls with no asker**
If `asker_id` is missing from the request meta, the tool raises a ValueError with a message containing the word "asker". The call fails; no data is returned.

*Enforcement:* Check if asker is None and raise ValueError("Cannot determine who is asking.") before reading the CSV.

*Test:* `test_a_call_with_no_asker_is_refused` calls the tool directly without meta, checks `result.isError` is true and the message mentions "asker".

**G3: No output to stdout**
The MCP server communicates over stdout, so the tool logs to stderr only. No print statements.

*Enforcement:* Use `logger.info()` for any logging, which goes to stderr by default.

*Test:* All tests pass without protocol errors; if anything printed to stdout, the MCP session would break.

## How Requirements Are Tested

| Requirement | Test | What passes |
|---|---|---|
| FR1 | `test_an_employee_sees_only_their_own_claims`, `test_claims_come_newest_first` | E017 gets only EXP-0033; E012 gets EXP-0031, EXP-0027 in that order |
| FR2 | `test_each_claim_has_the_described_fields` | All eight fields present, expense_date is "2026-12-07" |
| FR3 | `test_the_tool_takes_no_inputs` | inputSchema has no properties |
| FR4 | `test_an_unknown_employee_gets_no_claims` | E999 gets [] |
| G1 | All tests | Every call puts asker in meta, tool reads it with getattr() |
| G2 | `test_a_call_with_no_asker_is_refused` | result.isError is true, message contains "asker" |
| G3 | All tests | MCP session works; no stdout pollution |
