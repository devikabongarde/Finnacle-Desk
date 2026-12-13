# Audit trail – FinnacleDesk Module 3a

## Start, 2026-12-13T05:05:53Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read steering, checklist, all given files. Created guide-docs structure for Module 3a.
**Decision:** Proceeding to Requirements stage; questions written to requirement-verification-questions.md.

## Requirements (questions), 2026-12-13T05:11:28Z
**Student said:** "your recommendations are okay, continue"
**Done:** Student approved all A answers — return [] for no claims; "No asker_id in request metadata" error; no asker_id validation; all 9 CSV fields returned.
**Decision:** Proceeding to write requirements.md.

## Requirements (approval), 2026-12-13T05:16:40Z
**Student said:** "sure go on"
**Done:** Requirements approved.
**Decision:** Proceeding to write execution plan.

## Execution plan (approval), 2026-12-13T05:24:16Z
**Student said:** "explain me this module 3a in one small para simple what we are doing , very simple" then "okay continue with the execution plan"
**Done:** Execution plan approved.
**Decision:** Proceeding to write code generation plan.

## Code generation plan (approval), 2026-12-13T05:36:52Z
**Student said:** "sure  continue"
**Done:** Code generation plan approved.
**Decision:** Proceeding to write the code.

## Code and test run, 2026-12-13T05:42:30Z
**Student said:** (code written, all tests passed)
**Done:** Wrote `get_my_expense_claims` tool in `finnacle_mcp_server/server.py`. All module 3a tests passed.
**Decision:** Awaiting student's done checks before Finish.

## Finish, 2026-12-13T05:48:12Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 3a: the claims tool"."
**Done:** Updated guide-state.md and audit.md. Ready to stage and commit.
**Decision:** Staging files and running key check before commit.
