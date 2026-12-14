# Code Generation Plan: Module 4 - decide_claim()

## File: claim_rules.py

- [x] **Step 1**: Parse claim's expense_date from string to date object using `date.fromisoformat(claim["expense_date"])`.

- [x] **Step 2**: Normalize claim's vendor using `" ".join(claim["vendor"].strip().split()).lower()`.

- [x] **Step 3**: Build the duplicate detection set by looping through `earlier_claims`, parsing each expense_date, normalizing each vendor, and adding `(normalized_vendor, date)` tuples to a set.

- [x] **Step 4**: Check FIN-008 (duplicate) by testing if `(normalized_claim_vendor, claim_date)` is in the set. Store result with rule_id "FIN-008", name "Duplicate check", checked description, and passed bool.

- [x] **Step 5**: Check FIN-003 (deadline) by calculating `(today - claim_date).days` and comparing against `rules["max_age_days"]`. Store result with rule_id "FIN-003", name "Expense age", checked description, and passed bool.

- [x] **Step 6**: Check FIN-001 (meal limit) by looking up `rules["meal_limit"].get(claim["grade"])` and comparing `claim["amount"]` against it. If no limit found or amount over limit, check fails. Store result with rule_id "FIN-001", name "Meal limit", checked description, and passed bool.

- [x] **Step 7**: Determine decision and decided_by based on which checks failed: FIN-008 failed → refused/FIN-008; FIN-003 failed → refused/FIN-003; FIN-001 failed → manager_review/""; all passed → approved/AUTO-001.

- [x] **Step 8**: Build checks list in order [FIN-001, FIN-003, FIN-008] with each check dict containing rule_id, name, checked, and passed.

- [x] **Step 9**: Return dict with keys "decision", "decided_by", and "checks".

- [x] **Step 10**: Run `uv run pytest tests/test_module4.py` to verify all 11 tests pass.

- [x] **Step 11**: Run `uv run pytest` to verify all earlier modules' tests still pass.

- [x] **Step 12**: Run `uv run check.py` to verify linting passes.

