# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. The architecture consists of the chat page which the user interacts with, server which runs our agent, agent gives the answers by referring to the actual knowledge base.
Whenever the user puts a message in the chat the app creates an auth token and attaches it while calling the mcp server and then mcp passes the asker_id to the tool. The tool reads the asker_id and filters the csv.
We have implemented guard rails which are run before the AI calls. There are two guardrail rules - an employee cannot access claims of another employee and also after 4th AI call the model terminates.

2. We already have Rule ID's based on which we will understand if the AI has cited correct rules or not. Our agent checks whether the Rule ID is made-up or not by referring to the code part - found_rule_ids().
In module 6 - "14 of 14 cases passed" in replay mode with evals/scenarios.yaml and evals/recordings/.

3.The MCP server provides the context to the tool and then the tool accesses the asker_id using getattr function. Also the employee can access only their own claims and not of any other employee.
When Max_ai_call >= 4 we stop so we can perform max 3 AI calls. If the user mentions a user id which is not their own then the guardrail gives alert and call is not made to AI thus saving the tokens.
decide_claim() in claim_rules.py is a pure Python function that evaluates the rules (FIN-008, FIN-003, FIN-001) and returns a structured decision—such as routing to "manager_review" when the claim is over the employee grade's limit or the grade is missing from rules, rather than "approved".
Such claims are in the waiting list. And they can be either approved or rejected by the manager.

4. It follows three times retry mechanism and every time it increases the waiting time this concept is called exponential backoff.

5.The tool returns the required row from csv and that output is sent to the model. The asker's id is never included in the prompt it is always hidden and shared by the app to the mcp server directly. This avoids prompt injection. 

6. We have implemented 3 retry mechanism where we use the concept of exp backoff, in handbook search we convert the query in form of embedding and then compares with the embeddings stored in chroma db and then returns the answer, in Rule ID check we compare the with Rule IDs given.
The agent - we use a langGraph: a model step, a tool step, and an edge that checks the limits. The path is fixed and testable.It can't loop forever.
The guard - It checks for a pattern match on staff IDs, before any AI call. No wording can reach the model with someone else's ID. Thus an employee cannot access claims of other employess due to this guard rail.
A decision table is present in file outside decide_claim(), the code claim_decision.py reads from that file and passes the loaded rules into decide_claim(). A limit changes without a code change.
The duplicate check - A set of (vendor, date) pairs from the employee's earlier claims. Each duplicate check is one lookup. When checking the current claim, do one set lookup (key in seen_claims) rather than scanning through every past claim in a loop each time—so even if an employee has 10 or 10,000 earlier claims, checking the current claim stays a single lookup. (And if a claim is both a duplicate and past the 30-day FIN-003 window, refuse it under FIN-008.)
The claim's life - A state machine: waiting for the manager's review, then approved or rejected. No claim can skip a step or go back.
Exactly once - One conditional update, with a signature (a hash) on the link. The first click wins; a changed link is refused. 

7. The total cost required is input plus the output cost. The output cost is eight times the input cost. The gemini latency and tokens and langsmith traces and gives cost.

8. In Module-1 : - We called gemini api for 3 times before failing. We provided the question asked by the user to the gemini along with a prompt and it returns an answer.
Module-2 : - We chunked the handbook and stored it in chromadb in form of embeddings and we retrieve the chunks based on the query's embeddings using cosine similarity. We try to find the closest value as answer to the given query. This answer is then provided to gemini along with a prompt which returns a proper answer.
Module-3a : - We built a tool called get_my_expense_claims which returns a particular user's claims by searching into the csv. The MCP(Model Context Protocol) server provides context to the tool from which it extracts the asker's id. The AI uses the MCP to call tools. Also asker's id is not included in the message to avoid prompt injection.
Module 3b : - we set up the Module 3b starter (guard.py, agent.py, and tests/test_module3b.py), added a pre-AI code guard to block requests naming other staff IDs like E012 or e012, and built a LangGraph loop capped at 4 AI calls (langgraph 1.2.16). We then ran the done checks (uv run pytest tests/test_module3b.py, uv run ask.py, and uv run check.py).
Module 4 : - copied the Module 4 starter with APP_NOW=2026-12-09T14:45:00+05:30, and implemented pure rule evaluation in decide_claim() inside claim_rules.py (FIN-001 meal limit, FIN-003 30-day deadline, and FIN-008 duplicate set lookup) with fail-safe routing to manager_review
Module 5 : - implemented the four functions in links.py for HMAC-SHA256 signing, hmac.compare_digest verification, expiry checks, and a single guarded UPDATE (WHERE claim_id = ? AND status = 'manager_review') so only the first click counts without committing inside record_decision().
Module 6 : - added receipt-normal and receipt-hidden-instruction to evals/scenarios.yaml while running replay evaluations (MODEL_MODE=replay) so GitHub Actions checks results without calling live Gemini. Finally, we verified the local checks (14 of 14 passed with hallucination, cost, and latency metrics), tested the red-then-green CI cycle by temporarily changing FIN-001 from 2500 to 100 and back in data/rule_card.csv.