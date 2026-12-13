# Requirements – Module 3a: `get_my_expense_claims` tool

## Goal
Add a secure MCP tool that returns an employee's own expense claims and only their own — never another employee's data, however the question is worded. This is the desk's first tool for private financial data.

---

## Functional requirements

**FR-1 — Return only the claims of the employee who is asking**
The tool reads the calling employee's ID from `ctx.request_context.meta.asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`. It filters `data/expense_claims.csv` to return only rows where `employee_id` matches that ID, sorted by `expense_date` descending (newest first), with `claim_id` descending as a tiebreaker. Returns empty list `[]` if the employee has no claims. Returns the claims as a JSON-serialized list of dicts, each with all 9 CSV fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on (all as strings in their CSV format, dates as YYYY-MM-DD, amounts in rupees).
_Tests: `test_an_employee_sees_only_their_own_claims`, `test_claims_come_newest_first`, `test_each_claim_has_the_described_fields`, `test_an_unknown_employee_gets_no_claims` verify filtering, ordering, and field presence._

**FR-2 — The tool takes no inputs at all**
The tool is declared with a Pydantic input model that has no fields (empty class), so the AI model has no way to name an employee in the tool's arguments. Who is asking comes only from the request's `_meta`, which the desk sets and the model never sees.
_Test: `test_the_tool_takes_no_inputs` checks that the tool's inputSchema has no properties._

**FR-3 — A call with no asker is refused**
If `asker_id` is `None` (not present in `_meta`), the tool raises an error with a message containing the word "asker", such as `"No asker_id in request metadata"`.
_Test: `test_a_call_with_no_asker_is_refused` verifies the error flag and message._

---

## Guardrails (what must never happen)

| Rule | How the code enforces it |
|---|---|
| An employee must never see another employee's claims | The tool filters by `asker_id` from `_meta` only; it has zero inputs, so the model cannot specify an employee_id |
| The model must have no way to name an employee | A Pydantic model with no fields validates the (empty) input |
| The desk must not break if the tool prints to stdout | All logging uses `logger.info()` / `logger.error()` which go to stderr; no `print()` calls |
| Who is asking must come from the system, never the model | The tool reads `ctx.request_context.meta.asker_id`, which `mcp_runtime.py` sets from the desk's context, not from the model's output |

---

## Scope
Only `finnacle_mcp_server/server.py` changes: one new tool function `get_my_expense_claims` and its input model are added after the `search_handbook` tool. No other files are modified.
