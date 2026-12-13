# Requirement Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
When the guard checks for staff IDs in a message, should it:
- **A. Match only exact patterns like "E012" or "e012" with exactly one letter followed by 3 digits** ✓ Recommended
- B. Match any pattern with E followed by any number of digits (E1, E0012, etc.)
- C. Match multiple letter prefixes (E012, EMP012, etc.)
- D. Other (please describe)

**Reason:** The tests show examples like "E012" and "e012", suggesting a simple pattern. Option A is precise and matches the test cases.

[A]:

---

## Question 2: Guard refusal message tone
When refusing a request about another employee's data, the message should be:
- **A. Brief and professional: "You can only view your own expense claims."** ✓ Recommended
- B. Detailed with security explanation: "For privacy reasons, you cannot access other employees' data."
- C. Very brief: "Access denied."
- D. Other (please describe)

**Reason:** The tests check that there's a title and reason. Option A is clear and respectful without being overly technical.

[A]:

---

## Question 3: Agent loop termination
When the agent reaches 4 AI calls, it should:
- **A. Stop immediately and return whatever reply exists (possibly empty if no final answer yet)** ✓ Recommended
- B. Always make one final AI call to get a proper answer (5 calls total)
- C. Return an error message explaining the limit was reached
- D. Other (please describe)

**Reason:** The module says "stops after 4 AI calls", which means exactly 4, not "up to 5". The test checks `model.calls <= 4` and `result["ai_calls"] <= 4`.

[A]:

---

## Question 4: LangGraph state structure
The state dict that flows through the graph should contain:
- **A. All needed fields: conversation (list of Contents), reply (str), steps (list), counters (ai_calls, tokens), tool_results (list)** ✓ Recommended
- B. Minimal state with just conversation and reply, calculating everything else at the end
- C. Separate state classes for model step and tool step
- D. Other (please describe)

**Reason:** The return value needs reply, steps (in order), token counts, ai_calls count, and tool_results. Keeping these in state makes it easy to build them up as the agent runs.

[A]:

---

## Question 5: Tool call error handling
If a tool call fails (raises an exception), the agent should:
- **A. Catch the error, give it back to the model as a tool failure, and let the model decide what to do** ✓ Recommended
- B. Stop immediately and return an error to the user
- C. Retry the tool call once before giving up
- D. Other (please describe)

**Reason:** The model_tools.tool_step() already handles errors by showing them in the step. The tests show tool results being passed back, and tool_reply() supports errors.

[A]:

---

## Assumptions

1. **Case-insensitive matching**: Staff IDs like "E012" and "e012" should both be detected, as shown in the test cases.

2. **Same ID is allowed**: If the message contains the asker's own staff ID (e.g., E017 asking "Show me E017's claims"), that should NOT be refused.

3. **Tool calls use existing helpers**: We'll use `call_tool()` from model_tools.py exactly as provided, with the session and asker_id.

4. **State changes in nodes only**: LangGraph's routing edges will only return the next node name, never modify state (as per the rules).

5. **Steps in order**: The steps list will be built up during execution so they naturally appear in the order things happened: AI call, tool calls, AI call, etc.

6. **Gemini's Content objects are opaque**: We'll append them to the conversation list without modifying them, as model_tools.py returns them.
