# Execution Plan: Module 4 - decide_claim()

## What I will build

Fill in the `decide_claim()` function in `claim_rules.py` with the logic to check three financial rules and return an approval, refusal, or manager_review decision.

## Files I will change

1. **claim_rules.py**: Replace `raise NotImplementedError(...)` with the complete implementation of `decide_claim()`.

That's it. Only this one file changes.

## Implementation steps

### Step 1: Parse and normalize inputs
- Parse `claim["expense_date"]` from "YYYY-MM-DD" string to `date` object using `date.fromisoformat()`.
- Normalize the claim's vendor: `" ".join(claim["vendor"].strip().split()).lower()`.
- Extract `rules["meal_limit"]`, `rules["max_age_days"]`, and claim fields.

### Step 2: Build the duplicate detection set
- Loop through `earlier_claims`.
- For each one, parse its `expense_date` to a date and normalize its vendor.
- Add `(normalized_vendor, date)` tuple to a set.
- This gives O(1) lookup for duplicate checking.

### Step 3: Check FIN-008 (duplicate)
- Look up `(normalized_claim_vendor, claim_date)` in the earlier claims set.
- If found: duplicate detected, check fails.
- Record the check with rule_id "FIN-008", name "Duplicate check", what was checked, and passed True/False.

### Step 4: Check FIN-003 (deadline)
- Calculate age: `(today - claim_date).days`.
- Compare against `max_age_days` (30).
- If age > max_age_days: too old, check fails.
- Record the check with rule_id "FIN-003", name "Expense age", what was checked, and passed True/False.

### Step 5: Check FIN-001 (meal limit)
- Look up `rules["meal_limit"].get(claim["grade"])`.
- If no limit found (grade not in dict or empty): check fails.
- If `claim["amount"] > limit`: over limit, check fails.
- If `claim["amount"] <= limit`: check passes.
- Record the check with rule_id "FIN-001", name "Meal limit", what was checked, and passed True/False.

### Step 6: Decide based on check results
- If FIN-008 failed: decision = "refused", decided_by = "FIN-008".
- Else if FIN-003 failed: decision = "refused", decided_by = "FIN-003".
- Else if FIN-001 failed: decision = "manager_review", decided_by = "".
- Else all passed: decision = "approved", decided_by = "AUTO-001".

### Step 7: Return the result
- Return dict with "decision", "decided_by", and "checks" list (3 items in order: FIN-001, FIN-003, FIN-008).

## Tests I will run

1. **Unit tests**: `uv run pytest tests/test_module4.py` - must pass all 11 tests.
2. **Regression tests**: `uv run pytest` - all earlier modules' tests must still pass.
3. **Integration test**: File RC-14.png as E012 and confirm it's approved with AUTO-001.
4. **Linting**: `uv run check.py` - all 8 checks must pass.

## What I will not do

- No changes to `claim_decision.py`, `tests/test_module4.py`, or any other files.
- No AI call, no file I/O, no database query inside `decide_claim()`.
- No extra tests in test_module4.py (it's locked). If I add tests, they go in a new file.
- No optimization beyond the set-based duplicate detection (which is already efficient).

## Total scope

One function in one file. The implementation is about 50-60 lines: parsing, set building, three checks, decision logic, and return dict construction.

