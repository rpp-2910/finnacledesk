# Module 4: Audit Trail

## Start, 2026-12-06T15:56:58Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>"

**Done:** Read existing code: `claim_rules.py` with empty `decide_claim()`, `claim_decision.py` that calls it and applies AUTO-001 guardrails, the locked test suite, the rule card and finance policy.
**Decision:** Starting Module 4. Moving to Requirements stage to write verification questions.

## Requirements, 2026-12-06T16:09:33Z
**Student said:** "continue"
**Done:** Wrote requirement verification questions with six clarifications about vendor normalization, date comparison, refusal priority, manager review trigger, check structure, and date parsing. Student answered all with option A (the recommendations).
**Decision:** Writing requirements document.

## Requirements approval, 2026-12-06T16:10:09Z
**Student said:** "I have given my choices now continue"
**Done:** Requirements written: five functional requirements (FR1-FR5) covering the three rules, decision logic, and check details; three guardrails (G1-G3) for pure function, fail-safe behavior, and case-insensitive duplicate detection. All mapped to the locked tests.
**Decision:** Checking requirements against the module checklist before stopping for approval.

## Requirements approved, 2026-12-06T16:12:10Z
**Student said:** "approved"
**Done:** Requirements approved. All four checklist items passed.
**Decision:** Moving to Execution plan stage.

## Execution plan, 2026-12-06T16:13:48Z
**Student said:** "approved"
**Done:** Execution plan written: change only claim_rules.py (add helper function and implement decide_claim), run four test suites, do not change any given files or locked tests.
**Decision:** Moving to Code generation plan stage.

## Code generation plan, 2026-12-06T16:15:49Z
**Student said:** "approved"
**Done:** Code generation plan written with 8 steps: vendor normalization helper, parse date and build duplicate set, check each of three rules, decide outcome, return result, verify with tests. All three checklist items passed.
**Decision:** Moving to Code and test run stage. Beginning implementation.

## Code and test run, 2026-12-06T16:18:28Z
**Student said:** (continuing from approved plan)
**Done:** Implemented decide_claim() with _normalize_vendor() helper. All 8 steps completed and ticked. Tests run: 11/11 module tests pass, 43/43 total tests pass, RC-14 approved automatically through chat route, check.py 8/8 passed.
**Decision:** Stopping for student's done checks before moving to Finish.

## Finish, 2026-12-06T16:31:16Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 4: deciding a claim in code"."
**Done:** Module 4 complete. Implemented decide_claim() in claim_rules.py with three rules (FIN-001 meal limit by grade, FIN-003 30-day deadline, FIN-008 duplicate detection using case-insensitive vendor matching). All tests pass, end-to-end flow works, code quality checks pass.
**Decision:** Updating guide-state.md and audit.md, then staging files for commit.
