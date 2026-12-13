# Execution plan – Module 3a: `get_my_expense_claims` tool

## Files that change
| File | What changes |
|---|---|
| `finnacle_mcp_server/server.py` | Add `GetMyExpenseClaimsInput` Pydantic model (empty) and `get_my_expense_claims()` tool function — nothing else in the file changes |

## Files that do NOT change
`mcp_runtime.py`, `handler.py`, `main.py`, `ask.py`, `check.py`, `tools_check.py`, `gemini_client.py`, `handbook_search.py`, `tests/test_module3a.py`, `data/expense_claims.csv`, `data/employees.csv`, `pyproject.toml`, and all other files in the MCP server directory.

## Work, in order

**Step 1 — Define the empty input model**
Above the tool function, define a Pydantic model that accepts no fields:
```python
class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims: no fields (the tool takes no input)."""
    pass
```
This enforces that the tool's arguments must be empty — the model has no way to specify an employee.

**Step 2 — Declare the tool function**
Use the `@mcp.tool()` decorator and define `get_my_expense_claims(ctx: Context) -> str`. The function takes only the `Context` parameter (no other arguments), and returns a JSON string.

**Step 3 — Write the tool's docstring**
Write a description for the AI model that states:
- What the tool does (returns the calling employee's own expense claims)
- That it takes no input
- What it returns: JSON list of claims, newest first
- Each claim's fields: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (in rupees), status, decided_by, submitted_on (YYYY-MM-DD)

**Step 4 — Get the asker from meta**
Inside the function, read `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`. If it's `None`, raise `ValueError("No asker_id in request metadata")`.

**Step 5 — Read and filter the CSV**
Open `data/expense_claims.csv` with `csv.DictReader`. Filter rows where `row["employee_id"] == asker_id`. Collect them into a list.

**Step 6 — Sort newest first**
Sort the list by `expense_date` descending (most recent first), with `claim_id` descending as tiebreaker:
```python
claims.sort(key=lambda c: (c["expense_date"], c["claim_id"]), reverse=True)
```

**Step 7 — Return as JSON**
Log the call with `logger.info("get_my_expense_claims called by %s", asker_id)`, then return `json.dumps(claims, ensure_ascii=False)`.

## Tests
- Run `uv run pytest tests/test_module3a.py` — all 7 tests must pass.
- Run `uv run tools_check.py --as E017` — must show EXP-0033 only (1 claim).
- Run `uv run tools_check.py --as E012` — must show EXP-0031 and EXP-0027 (2 claims, newest first).
- Run `uv run check.py` — every line must show PASS.

## What I will not do
- No changes to `mcp_runtime.py`, which already passes `asker_id` in meta.
- No changes to the CSV files or data format.
- No authentication or validation of the asker_id format (the desk controls it, not the user).
- No parsing or transformation of field values (return strings as-is from CSV).
- No web endpoint or direct HTTP access (tool only callable via MCP protocol).
