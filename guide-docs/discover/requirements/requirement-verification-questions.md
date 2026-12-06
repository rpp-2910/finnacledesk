# Requirements Verification Questions: Module 3a

## Question 1: Empty result for employees with no claims
When an employee like E999 (doesn't exist) or an employee with no claims calls `get_my_expense_claims`, what should the tool return?

**Options:**
- A. An empty JSON array `[]`
- B. An error message saying "No claims found"
- C. A JSON object with a message field: `{"message": "No claims found"}`
- D. Other (please describe)

**Recommended:** A
**Why:** An empty list is the standard way to say "no results" in a list-returning tool. The model can handle it naturally, and it matches how search tools work.

[Answer]: A

---

## Question 2: Error format when asker_id is missing
When the tool is called without an asker_id in the request meta, how should the error be raised?

**Options:**
- A. Raise a standard Python `ValueError` with a clear message
- B. Raise a `RuntimeError` with a clear message
- C. Return a JSON error object instead of raising
- D. Other (please describe)

**Recommended:** A
**Why:** ValueError is the Python convention for "wrong input". The test checks that result.isError is true and that "asker" appears in the message, which FastMCP will handle when any exception is raised.

[Answer]: Cannot determine who is asking.

---

## Question 3: Date and amount formatting
The CSV has dates as YYYY-MM-DD and amounts as plain numbers. Should the tool transform these?

**Options:**
- A. Keep them as-is from the CSV (dates as strings YYYY-MM-DD, amounts as numbers)
- B. Parse dates into ISO format with time (YYYY-MM-DDTHH:MM:SSZ)
- C. Format amounts with currency symbols (₹4,200)
- D. Other (please describe)

**Recommended:** A
**Why:** The success criteria say "dates as YYYY-MM-DD, amounts in rupees", which means keep the CSV format. The model understands plain numbers as rupees from the description.

[Answer]: A

---

## Question 4: Handling CSV read errors
If the expense_claims.csv file is missing or corrupted, what should happen?

**Options:**
- A. Raise an error that the tool will pass back to the caller
- B. Log the error and return an empty list
- C. Let Python's file handling raise the natural exception
- D. Other (please describe)

**Recommended:** A
**Why:** A missing data file is a system problem, not a "no results" case. The error should bubble up so the desk (or test) knows something is wrong with the setup.

[Answer]: A

---

## Question 5: CSV structure assumptions
The CSV has these columns: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Should we validate this structure?

**Options:**
- A. Assume the CSV structure is correct (the data is given and stable)
- B. Validate column names and raise an error if they don't match
- C. Use a CSV DictReader and handle missing fields gracefully
- D. Other (please describe)

**Recommended:** C
**Why:** Python's csv.DictReader is the standard way to read CSV with headers. It handles the structure naturally, and if a field is missing the code will fail clearly at the point of access.

[Answer]: C

---

## Assumptions

1. **CSV encoding:** The CSV files are UTF-8 encoded (standard for modern data files).

2. **Sorting:** "Newest first" means sort by `submitted_on` date descending, since that's when the claim entered the system.

3. **All fields included:** Every field from the CSV row goes into the JSON result, exactly as the test expects.

4. **CSV location:** The CSV is at `data/expense_claims.csv`, relative to the project root where the MCP server runs (confirmed by `mcp_runtime.py` setting `cwd=PROJECT_FOLDER`).

5. **FastMCP behavior:** When a tool function raises an exception, FastMCP converts it to a tool result with `isError=True` and the exception message in the content.
