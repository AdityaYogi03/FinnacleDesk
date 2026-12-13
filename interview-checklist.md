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

1. so basically i have completed module 1 which gemini api integration...i implemented retry logic with where with three attempts increase waiting time before showing any errors to the user or crashing for the security the api is stored in .env file and we have specified it in the git ignore so it wont be pushed they are read at runtime and not hardcoded...i followed the guid work flow requirnments , execution ... every response includes real tokens and duration metrix for gemini which are into the lang smit... odule 1 handles failures and tracks accurately.

2. In Module 2, I worked on RAG, which basically means that instead of Gemini answering everything from its own knowledge, it first searches the company handbook and uses that information to give answers. For this, I divided the handbook into 12 passages using `split_into_rules()`. Then `search()` finds the 5 most relevant rules using embeddings and cosine similarity. Now, one important thing is that Gemini can sometimes mention a rule that doesn't actually exist. So I used `found_rule_ids()` to make sure that only the rule IDs returned by the search are shown as citations. For example, if Gemini mentions FIN-099 but it was not found in the handbook search, it won't be shown as a source. I tested this using `test_a_made_up_rule_is_never_shown_as_a_source()`. The citations also show the rule ID, title, actual text and similarity score, so the finance team can check where the answer is coming from instead of blindly trusting Gemini.

3-A. in this i made claim my expense using decorator @mcp...here the zero input patter is how production ai system safely andles private data... the model decies when to call the tool but the system decides whose data to access.. we ave not yet addded agent that decides when to call the tools right now the tools just exist..it returns only the askers claims.

3-B. in module 3b, i worked on making the ai more secure and also allowing it to use tools on its own. basically, i added a guard that checks if someone is trying to access another employee's claims, and if they do, it refuses the request before even calling gemini. i also built an agent using langgraph, where gemini can decide which tool to use, get the result and then give an answer based on it. one important thing i added was a limit of 4 ai calls so it doesnt keep running endlessly and waste money. i also made sure the token usage from all the calls gets added together. i tested everything and all 12 tests passed, including the security checks.

4. in module 4, i worked on the claim decision logic. basically, i implemented three rules using python: checking the meal limit based on the employee's grade, making sure the claim is within 30 days, and detecting duplicate claims. i also made sure that if anything is unclear or exceeds the allowed limit, it goes for manager review instead of getting automatically approved. the main idea was to keep the financial decisions in code and not let gemini decide whether a claim should be approved.

5.
6.
7.
8.
