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

1. Module 1: The ui sends the msgs to the main.py which passes them to the handler which calls the gemini _client.py to get  response and then sends it back. the gemini client was built by me . Keeping things seperate makes the code easier to manage, test and modify    Module 3a: the architecture has three layers: main.py handles http requests, handler.py runs the guard and agent, and agent.py decides which mcp tools to call using mcp_runtime.py. the mcp server runs separately because each message needs a fresh async mcp session. i kept these files separate to make testing easier instead of mixing http, mcp and ai logic in one file. Module 3b : the guard runs first and blocks unauthorized requests before any ai call. the agent uses langgraph to loop between the model and tools. i kept the guard separate because code-based security checks are more reliable than prompts. the 4-call limit is handled in route_after_model() because routing edges decide the next step based on the current state. 
2. Module 2: gemini sometimes mentions rule ids it made up that were never in the search results. found_rule_ids() takes whatever ids gemini wrote in its reply and filters them against the ids the search actually returned. if it wasnt in the search, it doesnt show as a source.
3. Module 3a: built get_my_expense_claims tool in the mcp server. it has zero inputs so the ai model cant ask for someone elses data. who is asking comes from ctx.request_context.meta which only the desk controls, never from what the model writes. tested with tools_check.py and e017 only saw their one claim exp-0033. Module 3b:  added guard.refusal_for() which checks the message for other employee ids like e012 before any ai call happens. if it finds one, refuses immediately with no ai call or tool call. tested "show me e012s claims" as e017 and got access denied with just a refusal step. also built the agent loop in agent.py using langgraph - it stops after 4 ai calls max so a confused model cant loop forever and burn money.
4. Module 1: I added retries using tenacity. it tries 3 times, waiting 1 second and then 2 seconds between attempts. if all fail, it returns a friendly error message instead of crashing. i tested this by turning off wi-fi.
5. Module 1: only the employee's question and system instruction go to gemini. no personal details, employee id or api keys are sent. the employee id comes from the server session, and api keys are stored in .env.
6. Module 2: the handbook search converts questions into vectors and finds the 5 closest rules by cosine similarity, so it matches by meaning not exact words. for checking if a rule id is valid, i used a set which makes the lookup instant regardless of how many rules there are. built split_into_rules() in build_index.py and search() plus found_rule_ids() in handbook_search.py. Module 3a: no special data structure, just reads csv and filters by employee_id. sorts by date descending so newest claims come first. Module 3b: the agent is a langgraph stategraph - model node calls gemini, tool node calls mcp tools, routing edge decides if we continue or stop. its a graph not a while loop so the path is predictable and testable. the guard uses regex pattern \b[Ee]\d{3}\b to find staff ids in any case then checks them against a set.
7. Module 1: one test call used 82 tokens (44 input and 38 output) and took 0.74 seconds. the langsmith tracks token usage and cost for each call. the token counts come directly from gemini's usage metadata. Module 2: on top of the gemini call, each question also gets converted into a vector first and then chromadb is queried for the top 5 closest rules. so theres extra latency from the embedding step before gemini even sees the question. Module 3b: the meal limit question took 2 ai calls (first to decide which tool, second to answer after getting the handbook results). total was 1896 tokens and 5.07 seconds. the claims question also took 2 calls, 1180 tokens and 4.43 seconds. each tool call adds its own latency on top of the ai calls
8. Module 1: i built call_gemini() in gemini_client.py, including the api call, retry logic and token tracking. the rest was provided. i used kiro to help generate the code, reviewed it against the checklist and verified that all 7 checks and 6 pytest tests passed before committing. Module 2: in module 2 i built 3 functions. split_into_rules() in build_index.py which breaks the hr handbook into 12 individual rules. search() which does the vector search and returns top 5 results. and found_rule_ids() which filters out any rule ids gemini hallucinated. the whole vector index sits locally in a chromadb folder. Module 3a: built get_my_expense_claims tool in finnacle_mcp_server/server.py. reads asker from meta, filters expense_claims.csv, returns json. all 7 pytest tests passed. committed as "module 3a: the claims tool". Module 3b: built refusal_for() in guard.py and answer() in agent.py. the guard uses regex to block questions about other employees before any ai happens. the agent is a langgraph loop that lets the model pick tools and stops after 4 calls. 12 pytest tests passed. committed as "module 3b: the guard and the agent".
