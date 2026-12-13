# Code generation plan – Module 3a: `get_my_expense_claims` tool

One file changes: `finnacle_mcp_server/server.py`. Add one Pydantic model and one tool function after the existing `search_handbook` tool; every other line in the file stays as given.

---

## Steps

- [x] **Step 1 – Import csv module at the top**
  Add `import csv` to the imports section at the top of server.py (after the existing imports).

- [x] **Step 2 – Define the empty input model**
  After the `SearchHandbookInput` class, add:
  ```python
  class GetMyExpenseClaimsInput(BaseModel):
      """The checked input of get_my_expense_claims: no fields (the tool takes no input)."""
      pass
  ```
  This Pydantic model has no fields, so FastMCP will reject any attempt to pass arguments.

- [x] **Step 3 – Declare the tool function**
  After the `search_handbook` function (where the comment says "Module 3a: add the get_my_expense_claims tool below this line"), add:
  ```python
  @mcp.tool()
  def get_my_expense_claims(ctx: Context) -> str:
  ```
  The function takes only `Context`, no other parameters.

- [x] **Step 4 – Write the tool's docstring**
  ```python
  """Get the calling employee's own expense claims.
  
  Takes no input. Returns a JSON list of the employee's claims, newest first.
  Each claim has: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, 
  category, amount (rupees), status, decided_by, submitted_on (YYYY-MM-DD).
  """
  ```
  This tells the AI model what the tool does and what format it returns.

- [x] **Step 5 – Get asker_id from meta and validate**
  ```python
  asker_id = getattr(ctx.request_context.meta, "asker_id", None)
  if asker_id is None:
      raise ValueError("No asker_id in request metadata")
  ```
  Read from the meta object (not a dict, so use `getattr`). Raise an error if missing.

- [x] **Step 6 – Read and filter the CSV**
  ```python
  claims = []
  csv_path = "data/expense_claims.csv"
  with open(csv_path, "r", encoding="utf-8") as f:
      reader = csv.DictReader(f)
      for row in reader:
          if row["employee_id"] == asker_id:
              claims.append(row)
  ```
  Open the CSV file, read each row as a dict, filter by matching `employee_id`.

- [x] **Step 7 – Sort newest first**
  ```python
  claims.sort(key=lambda c: (c["expense_date"], c["claim_id"]), reverse=True)
  ```
  Sort by `expense_date` descending (most recent first), with `claim_id` descending as tiebreaker.

- [x] **Step 8 – Log and return JSON**
  ```python
  logger.info("get_my_expense_claims called by %s", asker_id)
  return json.dumps(claims, ensure_ascii=False)
  ```
  Log to stderr (same pattern as `search_handbook`), then return the claims as a JSON string.

---

## Why this structure (plain explanation)

### Empty input model
Pydantic models define what arguments a tool accepts. An empty model (just `pass` with no fields) means the tool accepts no arguments at all. FastMCP uses this to validate that the AI model sends `{}` (empty dict) as the tool's arguments. If the model tries to pass any argument, FastMCP rejects it before the tool function even runs.

### Reading from meta, not arguments
The AI model writes the tool's arguments based on what it thinks will help answer the question. If we gave the tool an `employee_id` parameter, the model might write `{"employee_id": "E017"}` to try to look up someone else's data. By reading the asker from `ctx.request_context.meta` instead — a system field the desk sets and the model never sees — we ensure the model has no way to ask for another employee's claims.

### Sorting with tuples
Python's `sort()` with a tuple key `(date, id)` sorts by date first, then by id as a tiebreaker when dates match. `reverse=True` makes both descending. Dates like "2026-12-07" sort correctly as strings because they're in YYYY-MM-DD format (lexicographic order matches chronological order). Claim IDs like "EXP-0031" also sort correctly as strings.

### Returning JSON string, not Python list
MCP tools return strings. We use `json.dumps()` to serialize the Python list into a JSON string. The caller (mcp_runtime.py's `call_tool()`) uses `json.loads()` to parse it back into Python data. `ensure_ascii=False` keeps Unicode characters (like ₹) readable instead of escaping them.

### Why logger.info, not print
The MCP server communicates over stdio (standard input/output). It sends JSON-RPC messages on stdout and reads them from stdin. A single `print()` would inject random text into the JSON stream and break the protocol. `logger` writes to stderr by default, which is safe.
