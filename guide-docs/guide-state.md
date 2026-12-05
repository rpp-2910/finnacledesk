# G.U.I.D.E. State - Module 2: RAG over the handbook

**Current Stage:** Finish (Deploy)

## Stages Completed
- Start
- Requirements
- Execution plan
- Code generation plan
- Code and test run

## Next Stage
- Module 3 (next module)

## Module Goal
Fill three functions to implement retrieval-augmented generation (RAG) over the Finance handbook:
1. `split_into_rules()` - Split handbook into passages
2. `search()` - Find closest passages by embedding similarity
3. `found_rule_ids()` - Filter rule IDs to only those actually found

## Module 2 Summary
All three functions implemented and tested successfully:
- Handbook splits into 12 clean rules with proper boundaries
- Search finds semantically similar passages with scores 0-1
- Citation filter prevents hallucinated rule IDs (e.g., FIN-099) from appearing
- pytest: 6 passed, 1 skipped
- Index built with 12 rules
- CLI tests confirm correct citation behavior
