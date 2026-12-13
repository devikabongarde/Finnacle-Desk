# Requirements: Module 4 - decide_claim()

## Goal
Build `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review by checking three financial rules in pure Python. No AI, no files, no database—everything the function needs arrives as arguments, making it fast and testable.

## Functional Requirements

### FR-1: Check meal limit (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. Grade 1: ₹1,500; grade 2: ₹2,000; grade 3: ₹2,500. The limit comes from `rules["meal_limit"][grade]`.

**If the grade has no limit** (empty grade string, or grade not in the dict): manager_review, never approval.
**If over the limit by even ₹1**: manager_review, never approval.
**If at or under**: this check passes.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR-2: Check deadline (FIN-003)
The expense date must be at most `rules["max_age_days"]` calendar days before `today` (30 days passes, 31 days fails). Parse `claim["expense_date"]` from "YYYY-MM-DD" string to a date object. Compare using date arithmetic: `(today - expense_date).days <= max_age_days`.

**If too old**: refused with decided_by "FIN-003".
**If within deadline**: this check passes.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR-3: Check for duplicates (FIN-008)
The claim is a duplicate if any claim in `earlier_claims` has the same vendor and expense date. Vendor matching ignores case and extra spaces: "Cafe  Aroma " equals "CAFE AROMA". Normalize vendors with `" ".join(vendor.strip().split()).lower()`.

Build a set of `(normalized_vendor, date)` pairs once from `earlier_claims` for O(1) lookup on each check. Parse each `earlier_claims` expense_date from string to date.

**If duplicate found**: refused with decided_by "FIN-008".
**If no duplicate**: this check passes.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR-4: Decision priority
Check in this order: FIN-008 (duplicate), FIN-003 (deadline), FIN-001 (meal limit). Record all three checks in the result, but the decision follows this logic:

1. **If FIN-008 fails**: refused, decided_by "FIN-008" (even if FIN-003 also fails)
2. **If FIN-008 passes but FIN-003 fails**: refused, decided_by "FIN-003"
3. **If FIN-008 and FIN-003 pass but FIN-001 fails**: manager_review, decided_by ""
4. **If all three pass**: approved, decided_by "AUTO-001"

**Test:** `test_a_duplicate_wins_over_the_deadline`, `test_a_claim_that_passes_all_three_rules_is_approved`

### FR-5: Return format
Return a dict with:
- `"decision"`: "approved", "refused", or "manager_review"
- `"decided_by"`: the rule ID ("AUTO-001", "FIN-003", "FIN-008") or "" for manager_review
- `"checks"`: list of three dicts, one per rule, each with:
  - `"rule_id"`: "FIN-001", "FIN-003", or "FIN-008"
  - `"name"`: human-readable rule name (e.g., "Meal limit")
  - `"checked"`: what was compared (e.g., "₹2,600 against limit ₹2,500 for grade 3")
  - `"passed"`: True or False

**Test:** `test_each_check_says_what_was_compared`

## Guardrails

### G-1: No external dependencies
The function must be pure: no AI call, no file read, no database query, no system clock. Everything needed arrives as arguments. This makes the function deterministic, fast (no I/O), and easy to test with any date, any rules, any earlier claims.

**How enforced:** The function signature takes `today` as a parameter instead of calling `date.today()`. It takes `rules` and `earlier_claims` instead of reading files or databases. No imports beyond `datetime.date`.

**Test:** All tests run without network, filesystem, or env variables.

### G-2: Fail safe, never approve unclear cases
Anything not clearly fine goes to "manager_review", never to "approved". Examples: amount over limit, no limit for the grade, grade is empty, duplicate found, past deadline. Only claims that pass all three rules reach "approved".

**How enforced:** The decision logic explicitly checks for passing conditions. Any case not covered (e.g., unknown grade) defaults to manager_review.

**Test:** `test_no_known_limit_for_the_grade_goes_to_the_manager`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`

### G-3: Efficient duplicate detection
With hundreds of earlier claims, checking each one linearly would be slow. Build a set of (vendor, date) pairs once, then each duplicate check is O(1) lookup.

**How enforced:** Create the set at the start of the function. Use set membership test `(normalized_vendor, date) in earlier_set`.

**Test:** No explicit performance test, but the algorithm is correct and efficient.

## How Each Requirement Will Be Tested

| Requirement | Test method | Expected result |
|---|---|---|
| FR-1: Meal limit | pytest: amounts at, under, over limit; different grades; no grade | At limit passes. Over by ₹1 goes to manager. No grade goes to manager. |
| FR-2: Deadline | pytest: 30 days old, 31 days old | 30 passes. 31 refused with FIN-003. |
| FR-3: Duplicates | pytest: same vendor+date, same vendor different date, case/space differences | Duplicate refused with FIN-008. Different date passes. Case-insensitive match works. |
| FR-4: Priority | pytest: duplicate + old claim | Decided_by is FIN-008, not FIN-003. |
| FR-5: Return format | pytest: check structure and "checked" field | All checks present with passed bool and checked description. |
| G-1: Pure function | pytest: runs without I/O | All tests pass without network or files. |
| G-2: Fail safe | pytest: edge cases | Unknown grade, over limit → manager_review. |
| G-3: Set for duplicates | Code review | Set built once from earlier_claims. |
| Integration | uv run ask.py with RC-14.png | Claim approved automatically with AUTO-001. |
| All modules | uv run pytest | All 11+12+7+7+11 tests pass (modules 1,2,3a,3b,4). |
| Linting | uv run check.py | All 8 checks pass. |

