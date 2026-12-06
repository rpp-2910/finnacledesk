# Requirement Verification Questions: Module 3b

## Question 1: Staff ID pattern matching
When checking for staff IDs in the guard, should I match only the exact format (letter E followed by exactly 3 digits), or should I be more flexible?

A. Match only `E` followed by exactly 3 digits (E012, e012) ✓ **Recommended**  
B. Match any letter followed by 2-4 digits (E12, E012, E0123)  
C. Match only if surrounded by word boundaries (not in words like "PAGE012")  
D. Other (please describe)

**Why:** The task says "E012 or e012" which is the standard format in employees.csv. Option A is simple and matches what the tests show.

[Answer]: A

---

## Question 2: What if a message contains multiple employee IDs?
If a message says "Compare E012's claims with E017's claims", what should the guard do when E017 is asking?

A. Refuse because it names E012 (another employee) ✓ **Recommended**  
B. Allow because it also names the asker's own ID (E017)  
C. Only refuse if ALL IDs are other employees  
D. Other (please describe)

**Why:** The guardrail says "a question about another employee's claims is refused", so naming any other employee should trigger the refusal. Option A is the strictest and safest.

[Answer]: A

---

## Question 3: Refusal message wording
What tone should the refusal use?

A. Professional and brief: "Access restricted to your own data" ✓ **Recommended**  
B. Apologetic: "Sorry, I can't show you another employee's information"  
C. Instructional: "You can only view your own claims. Contact HR for other employees' data."  
D. Other (please describe)

**Why:** This is a security boundary, so a clear, professional message is best. Option A is direct and matches the help desk's style.

[Answer]: A

---

## Question 4: Agent loop termination
When the agent reaches the 4 AI call limit, what should happen?

A. Return whatever text the model provided so far, even if empty ✓ **Recommended**  
B. Return an error message saying the limit was reached  
C. Make one final call asking the model to summarize  
D. Other (please describe)

**Why:** The task says "stops after 4 AI calls", which means no more calls happen. Option A returns what we have. The handler will show FINANCE_TEAM_REPLY if the reply is empty.

[Answer]: A

---

## Question 5: LangGraph state structure
What should the agent's state TypedDict contain?

A. conversation (list of Content), tools (list), asker_id, reply, steps, counters ✓ **Recommended**  
B. Only the minimum: conversation and reply  
C. Everything including raw API responses for debugging  
D. Other (please describe)

**Why:** We need the conversation history for Gemini, the tools list, the asker_id for tool calls, and fields to build the final result (reply, steps, counters). Option A covers all needs.

[Answer]: A

---

## Assumptions

1. **Staff ID format:** Staff IDs in messages are written as E followed by 3 digits (like E012 or e012, case-insensitive).

2. **Refusal precedence:** The guard runs before the agent, so if a message is refused, the agent never runs.

3. **Tool call tracking:** The agent counts AI calls (calls to the model), not tool calls. A model call that asks for 2 tools counts as 1 AI call.

4. **State immutability in edges:** LangGraph edges (the routing function) only decide where to go next. All state updates happen in the nodes (model_step and tool_step).

5. **Empty reply handling:** If the agent stops at the limit without a reply, `handler.py` will substitute FINANCE_TEAM_REPLY ("I couldn't answer that here. Please contact the Finance team.").

6. **MCP session lifecycle:** The session object is passed into `agent.answer()` and stays open for the whole message; we don't open or close it.
