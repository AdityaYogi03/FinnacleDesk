**Your interview checklist**

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some come from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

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

**## The data structures and algorithms in your build (question 6)**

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

**## Your notes**

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. **Module 1:** so basically, `main.py` serves the chat ui and `handler.py` handles the requests and errors. `gemini_client.py` keeps the gemini call separate and also handles LangSmith tracing. i implemented `call_gemini()` and verified it with all 6 unit tests in `test_module1.py`.  
   **Module 3b:** i also built a langgraph agent with a model step and a tool step. it can use mcp tools to answer handbook and claims questions, and it stops after 4 ai calls so it doesn't keep looping.

2. **Module 2:** i split the handbook into 12 rules and search for the top 5 matching rules before gemini answers. then `found_rule_ids()` checks that only rule ids returned by the search are used as citations, so a made-up rule like FIN-099 is never shown. in my meal limit test, it cited FIN-001 with a score of 0.71.  
   **Module 6:** the eval suite runs 14 cases in replay mode, and all 14 passed. there were 0 hallucinations in the 5 answer-check cases, including the normal receipt approved by AUTO-001 and the hidden-instruction receipt sent for manager review.

3. **Module 3a:** the system only returns the authenticated employee's own claims. the employee id comes from system metadata, not the user's message, so the model can't choose whose data to access.  
   **Module 3b:** before any ai call, a guard checks if the message contains another employee's id, like E012, and refuses it. the agent also has a 4-call limit so it can't run endlessly.  
   **Module 4:** i implemented `decide_claim()` in `claim_rules.py` using plain python. gemini doesn't decide whether a claim is approved. it checks the meal limit, 30-day deadline and duplicates, and anything unclear goes to manager review instead of automatic approval.  
   **Module 5:** the agent can't approve claims that need human review. a manager has to approve or reject them using a signed link, which helps prevent anyone from faking or changing the link.

4. **Module 1:** in `gemini_client.py`, `call_gemini()` retries up to 3 times using exponential backoff, with waits of 1 second and then 2 seconds. if all attempts fail, it raises a `GeminiAPIError`, and `handler.py` shows a friendly apology instead of crashing.

5. **Module 1:** only the user's `message_text` and `system_instruction` are sent to gemini. the api key stays in the `.env` file and is never pushed to github. the employee id is also taken from system metadata, not from the user's message.

6. **Module 2:** i used embeddings and cosine similarity in chromadb to find the top 5 closest handbook rules by meaning. i also used a python set to check whether the rule ids mentioned in the answer actually came from the search results.  
   **Module 4:** in `claim_rules.py`, i used a set of `(vendor, date)` pairs from earlier claims, so duplicate detection is just one lookup. i also used a rule-card dictionary for the grade-based meal limits of 1500, 2000 and 2500, along with the 30-day deadline. this was verified by all 11 tests in `test_module4.py`.  
   **Module 5:** i used an hmac-sha256 signature with constant-time comparison to detect tampered links. there's also one guarded database update that checks whether the claim is still waiting, so only the first click wins.

7. **Module 1:** `call_gemini()` tracks the time taken for the full call and reads the actual token counts from the response for LangSmith.  
   **Module 2:** one meal limit question used around 800 total tokens and took 3.95 seconds.  
   **Module 6:** the 14 evaluation cases used 16 ai calls, around 16k input tokens and 1.5k output tokens. the cost was about $0.009 per run, with a median latency of 3.73 seconds per case.

8. **Module 1:** the ui, server, `handler.py` and `test_module1.py` were given. i implemented `call_gemini()` in `gemini_client.py` using the G.U.I.D.E. workflow, and all 6 unit tests passed.  
   **Module 2:** `build_index.py`, `handbook_search.py` and the tests were given with three empty functions. i implemented `split_into_rules()`, `search()` and `found_rule_ids()` using the G.U.I.D.E. workflow. all 6 unit tests and all 8 checks in `check.py` passed.