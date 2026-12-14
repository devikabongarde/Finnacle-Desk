# Audit Trail: Module 5

## Start, 2026-12-13T17:01:12Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how a person stays in charge of an AI system's decisions, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4, claims that can't be approved automatically are marked for the manager's review. In this module the manager decides them, by opening an Approve or a Reject link and pressing Confirm.

Two things must be true, and both are enforced in code. A link can't be forged or altered: each one carries an HMAC-SHA256 signature made with a secret key that only the desk holds, so changing a single character breaks it. And only the first decision counts: if the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing, even if both arrive at the same moment.

Those two pieces are mine: four functions in `links.py`.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `links.py`: the four empty functions, `sign()`, `make_token()`, `check_token()` and `record_decision()`. Their docstrings are the contract, including the token's exact form.

- `approvals.py`: holds the secret key in `data/approval.key`, stores each link's expiry, and calls your functions. Its commands `uv run approvals.py list` and `uv run approvals.py decide \"<link>\"` test the links from the terminal.

- `approval_pages.py`: the manager's pages, `/manager` and `/approve`.

- `tests/test_module5.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in the four functions in `links.py`.

</task>

<rules>

- Use Python's `hmac` and `hashlib` modules for the signature, and compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right.

- \"First click wins\" is one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read.

- `record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction.

- Never print, log or commit the key. `data/approval.key` is already in `.gitignore`.

- Change only `links.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module5.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run approvals.py list` shows a waiting claim with an Approve and a Reject link (Sneha's RC-10, filed in Module 4's done checks). If the list is empty because you already decided that claim earlier in this module, don't file anything: quote the output you printed then. Only if no claim has been waiting at any point, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py \"Yes, file it\" --as E013`.

4. `uv run approvals.py decide \"<the Approve link>\"` prints \"Decision recorded: approved\", and running it again prints \"Decision already recorded\".

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the four functions in `links.py`; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read links.py, approvals.py, test_module5.py, approval_pages.py. Created guide-docs structure and guide-state.md.
**Decision:** Moving to Requirements stage - writing questions file.

## Requirements, 2026-12-14T09:48:35Z
**Student said:** "continue with recommeneded"
**Done:** Student accepted recommended answers for all 5 questions.
**Decision:** Writing requirements.md now.

## Execution plan, 2026-12-14T09:50:41Z
**Student said:** "yes"
**Done:** Requirements approved.
**Decision:** Writing execution-plan.md now.

## Code generation plan, 2026-12-14T09:58:15Z
**Student said:** "continue"
**Done:** Execution plan approved.
**Decision:** Writing code-generation-plan.md now.

## Code and test run, 2026-12-14T10:00:21Z
**Student said:** "ctinue"
**Done:** Code generation plan approved.
**Decision:** Writing code now.

## Finish, 2026-12-14T10:25:03Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 5: the manager decides\"."
**Done:** All tests passed. Four functions implemented in links.py: sign() creates HMAC-SHA256 signatures, make_token() builds signed tokens, check_token() validates form/signature/expiry with timing-safe comparison, record_decision() uses atomic UPDATE for first-click-wins. 9 unit tests pass, 43 total tests pass, RC-10 (₹48,000 with "PRE-APPROVED" text) marked for manager review as EXP-0035, approve link works first time and returns "already recorded" on second try, all 9 checks pass including approval.key in gitignore.
**Decision:** Updating guide-state.md and audit.md, then staging and committing.

