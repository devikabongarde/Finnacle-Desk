# Requirement verification questions – Module 3a

These questions clarify small details before I write the tool.
Answer by filling in the `[Answer]:` line under each question.

---

**Q1 — What should the tool return when the employee has no claims in the CSV?**

Employee E015 (Ishaan Malhotra) exists in employees.csv but has no entries in expense_claims.csv.

- A. Return an empty list `[]`. *(my recommendation — the locked test `test_an_unknown_employee_gets_no_claims` expects `[]` for E999, so this pattern makes sense for existing employees with no claims too)*
- B. Raise an error saying "No claims found".
- C. Return `null` or `None`.
- D. Other (please describe).

[Answer]:

---

**Q2 — What error message should appear when there's no asker in _meta?**

The rules say "raise an error that says so", and the test checks that `"asker"` appears in the error message.

- A. `"No asker_id in request metadata"` or similar clear technical message. *(my recommendation — it's precise and helps debug if the desk forgets to set _meta)*
- B. `"Authentication required"` (more user-friendly but less specific).
- C. Just raise a generic exception with no custom message.
- D. Other (please describe).

[Answer]:

---

**Q3 — Should the tool validate that the asker_id looks like an employee ID (e.g., starts with "E")?**

- A. No validation — just filter claims by whatever string is in asker_id. *(my recommendation — the desk controls asker_id, not the user, so if it's wrong that's a desk bug. The test passes E999 and expects `[]`, which works without validation)*
- B. Validate the format (starts with "E", then digits) and raise an error if invalid.
- C. Validate by checking if the employee exists in employees.csv first.
- D. Other (please describe).

[Answer]:

---

**Q4 — What fields should each claim include in the returned JSON?**

Looking at expense_claims.csv, there are 9 fields per claim. Should the tool return:

- A. All 9 fields exactly as in the CSV: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. *(my recommendation — the test `test_each_claim_has_the_described_fields` checks for 8 specific fields including these, and the description should document all of them)*
- B. Only a subset (e.g., drop decided_by or submitted_on).
- C. Transform some fields (e.g., parse amounts as numbers instead of strings).
- D. Other (please describe).

[Answer]:

---

## My assumptions (things that don't need an answer, but you should know)

1. **Sort order**: "newest first" means sorted by `expense_date` descending (most recent date first). If two claims have the same date, I'll use `claim_id` descending as a tiebreaker (higher claim numbers first).

2. **Empty input model**: I'll define a Pydantic model with no fields (just `class GetMyExpenseClaimsInput(BaseModel): pass`) to enforce that the tool takes no arguments. FastMCP will use this to validate the input.

3. **CSV reading**: I'll use Python's `csv.DictReader` to read expense_claims.csv, same pattern likely used elsewhere in the project. The file path will be relative to the project folder.

4. **Error handling**: If the CSV file doesn't exist or can't be read, I'll let the exception propagate rather than catching it — this is a development setup issue, not a user error.

5. **Date format**: Dates in the CSV are already YYYY-MM-DD format, so I'll return them as-is (strings). The tool description will state this format.

6. **Amount format**: The test checks `claim["expense_date"]` as a string, so I'll return all fields as strings exactly as they appear in the CSV, not parsed as numbers or dates.

7. **Logging**: I'll use `logger.info()` with the same pattern as `search_handbook`, which goes to stderr by default.
