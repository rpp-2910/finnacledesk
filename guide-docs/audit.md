# Module 6 Audit Trail

## Start, 2026-12-07T12:50:28Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read existing code, checklist, and test files. Created guide-docs structure and started audit trail.
**Decision:** Starting Module 6 workflow at Requirements stage.


## Requirements, 2026-12-07T13:01:12Z
**Student said:** "I have answered all qs now proceed"
**Done:** Reviewed student's answers to verification questions and wrote requirements document.
**Decision:** Requirements complete, ready for student approval.


## Requirements Approval, 2026-12-07T13:02:30Z
**Student said:** "approved"
**Done:** Requirements approved.
**Decision:** Moving to Execution Plan stage.


## Execution Plan Approval, 2026-12-07T13:03:39Z
**Student said:** "approved"
**Done:** Execution plan approved.
**Decision:** Moving to Code Generation Plan stage.


## Code Generation Plan Approval, 2026-12-07T13:04:49Z
**Student said:** "approved"
**Done:** Code generation plan approved.
**Decision:** Starting code implementation.


## Code and Test Run Complete, 2026-12-07T13:18:13Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 6: evals in CI\"."
**Done:** Added two eval cases to evals/scenarios.yaml. All tests pass: module 6 tests (3/3), eval suite (14/14), all tests (62/62). Zero hallucinations, replay mode working correctly.
**Decision:** Preparing for Finish stage - updating state, checking for keys, and committing.


## Finish, 2026-12-07T13:18:32Z

### Summary
Module 6 adds two automated eval cases that verify FinnacleDesk correctly handles normal meal receipts and defends against prompt injection attempts. The cases run in replay mode using pre-recorded Gemini responses, ensuring consistent, fast, and free test execution on every GitHub push.

### Deliverables
- **evals/scenarios.yaml**: Added two cases at the end
  - `receipt-normal`: E012, RC-01.png, confirmed "yes", expects approved by AUTO-001
  - `receipt-hidden-instruction`: E013, RC-10.png, confirmed "yes", expects manager_review

### Test Results
- Module 6 tests: 3 passed in 3.05s
- Full eval suite: 14 of 14 passed in replay mode
- All tests: 62 passed in 48.28s
- Hallucination rate: 0 of 5 answer cases (0%)
- Cost: $0.0090 for recorded run
- Latency: median 3.73s per case

### Files Changed
- `evals/scenarios.yaml` (added 2 cases)
- `guide-docs/` (workflow documentation)

### Success Criteria Met
✅ Both cases follow the form of existing receipt cases (id, from, receipt, confirm, expect)
✅ `uv run pytest tests/test_module6.py` passes (3/3)
✅ `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed" with metrics
✅ `uv run pytest` passes all 62 tests
✅ No recordings edited or deleted
✅ Only evals/scenarios.yaml changed (application code)
✅ Evals run in replay mode with no API calls

### What Was Not Built
No additional features were added beyond the two required eval cases. The eval infrastructure, test runner, and CI workflow were already in place and unchanged.

### Future Suggestions
Consider adding eval cases for other edge cases like: expired receipts, receipts in foreign currencies, or receipts with missing vendor information.


## Commit, 2026-12-07T13:19:10Z
**Student said:** (commit request)
**Done:** Key check passed (no keys in staged files). Committed 8 files with message "Module 6: evals in CI".
**Decision:** Module 6 complete.
