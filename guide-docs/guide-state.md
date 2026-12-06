# G.U.I.D.E. State: Module 3a

## Current stage
Finish (Deploy)

## Stages completed
- Start
- Requirements
- Execution Plan
- Code Generation Plan
- Code and Test Run

## Notes
Module 3a adds the `get_my_expense_claims` tool to the MCP server. The tool returns an employee's own expense claims, enforcing strict privacy: the asker_id comes from request meta, the tool has zero inputs, so the model cannot name any employee. Sort by expense_date, not submitted_on. All tests pass.
