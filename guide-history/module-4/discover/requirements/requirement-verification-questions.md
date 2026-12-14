# Requirement Verification Questions: Module 4

## Question 1: Parsing expense_date
The claim dict has `expense_date` as a string in "YYYY-MM-DD" format. Should I parse it to a date object inside decide_claim() for comparison?

**Options:**
- A. Yes, parse it with `date.fromisoformat(claim["expense_date"])` ✓ recommended
- B. Assume it arrives already parsed as a date object
- C. Compare as strings (violates the "dates as dates" rule)
- D. Other (please describe)

**Reason:** The docstring says "expense_date (YYYY-MM-DD)" which suggests a string, and the rule says "compare dates as dates", so parsing is needed.

[Answer]:

---

## Question 2: Vendor normalization
For duplicate detection, vendors match "ignoring capitals and extra spaces". Should I normalize by converting to lowercase and collapsing multiple spaces to one?

**Options:**
- A. Yes, use `" ".join(vendor.strip().split()).lower()` ✓ recommended
- B. Only strip leading/trailing spaces, keep case
- C. Only lowercase, don't touch spaces
- D. Other (please describe)

**Reason:** The test shows "Cafe  Aroma " (trailing space, double space) matching "CAFE AROMA", so both case and space normalization are needed.

[Answer]:

---

## Question 3: Order of refusals
The docstring says duplicate (FIN-008) wins over deadline (FIN-003). Should all three checks still run and be recorded in the checks list, even if an earlier one already failed?

**Options:**
- A. Yes, run all three checks and record all results ✓ recommended
- B. Stop at the first failure
- C. Other (please describe)

**Reason:** The test `test_each_check_says_what_was_compared` expects all checks to be present. Running all checks gives the employee and manager full visibility into what passed and what didn't.

[Answer]:

---

## Question 4: The "checked" field format
Each check needs a "checked" field that describes what was compared. Should this be a human-readable sentence?

**Options:**
- A. Yes, a short sentence like "₹2,600 against limit ₹2,500 for grade 3" ✓ recommended
- B. Just the values like "2600 vs 2500"
- C. A technical description
- D. Other (please describe)

**Reason:** The claim_decision.py examples show readable sentences like "category read from the receipt: meal". This helps the employee and manager understand the decision.

[Answer]:

---

## Assumptions

1. **Empty grade**: If grade is "" (empty string), there's no limit in the rules dict, so the claim goes to manager_review.

2. **Earlier claims format**: Each dict in earlier_claims has at least "vendor" and "expense_date" keys, with expense_date as a string.

3. **Amount is always a number**: The claim["amount"] is already a float or int, no parsing needed.

4. **Date parsing never fails**: The expense_date strings and earlier_claims dates are always valid ISO format.

5. **Decision priority**: 
   - FIN-008 (duplicate) is checked first and wins if it fails
   - FIN-003 (deadline) is checked second and wins if FIN-008 passed but FIN-003 failed
   - FIN-001 (meal limit) failing means manager_review, not refusal
   - All three passing means approved

