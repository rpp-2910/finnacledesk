# Code Generation Plan: Module 3a

## Steps

- [x] **Step 1:** Add the empty Pydantic input model `GetMyExpenseClaimsInput` to `finnacle_mcp_server/server.py`
  - Place it after the existing `SearchHandbookInput` model
  - Define it as `class GetMyExpenseClaimsInput(BaseModel): pass` with a docstring explaining it accepts no fields

- [x] **Step 2:** Add the `get_my_expense_claims()` tool function skeleton
  - Decorate it with `@mcp.tool()`
  - Add the `ctx: Context` parameter (FastMCP injects this)
  - Write the docstring for the AI model: what it returns, the eight fields and their formats, that it takes no input

- [x] **Step 3:** Implement asker validation inside the tool
  - Call `asker_id = asker_id_from(ctx)` to read from meta
  - If `asker_id` is None, raise `ValueError("Cannot determine who is asking.")`
  - Log the call with `logger.info("get_my_expense_claims called by %s", asker_id)`

- [x] **Step 4:** Read and filter the CSV data
  - Open `data/expense_claims.csv` with `csv.DictReader` using UTF-8 encoding
  - Filter rows where `row["employee_id"] == asker_id`
  - Collect matching rows into a list

- [x] **Step 5:** Sort the results newest first
  - Sort the list by `row["expense_date"]` in descending order (newest first)
  - Use Python's `sorted()` with `key` and `reverse=True`

- [x] **Step 6:** Convert amounts to numbers and return as JSON
  - For each row, convert `row["amount"]` from string to float or int
  - Use `json.dumps()` with `ensure_ascii=False` to serialize the list
  - Return the JSON string (this is what FastMCP tools return)

- [x] **Step 7:** Run all module tests
  - Run `uv run pytest tests/test_module3a.py` and verify all pass
  - Run `uv run tools_check.py --as E017` and verify only EXP-0033 appears
  - Run `uv run tools_check.py --as E012` and verify only E012's claims appear
  - Run `uv run check.py` and verify all checks pass
