"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1: Parse claim's expense date
    claim_date = date.fromisoformat(claim["expense_date"])
    
    # Step 2: Normalize claim's vendor
    def normalize_vendor(vendor: str) -> str:
        return " ".join(vendor.strip().split()).lower()
    
    claim_vendor_normalized = normalize_vendor(claim["vendor"])
    
    # Step 3: Build duplicate detection set from earlier claims
    earlier_set = set()
    for earlier in earlier_claims:
        earlier_date = date.fromisoformat(earlier["expense_date"])
        earlier_vendor_normalized = normalize_vendor(earlier["vendor"])
        earlier_set.add((earlier_vendor_normalized, earlier_date))
    
    # Step 4: Check FIN-008 (duplicate)
    is_duplicate = (claim_vendor_normalized, claim_date) in earlier_set
    duplicate_check = {
        "rule_id": "FIN-008",
        "name": "Duplicate check",
        "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']} against {len(earlier_claims)} earlier claim(s)",
        "passed": not is_duplicate
    }
    
    # Step 5: Check FIN-003 (deadline)
    age_days = (today - claim_date).days
    max_age_days = rules["max_age_days"]
    within_deadline = age_days <= max_age_days
    deadline_check = {
        "rule_id": "FIN-003",
        "name": "Expense age",
        "checked": f"{age_days} days old (expense on {claim['expense_date']}, today {today}), limit {max_age_days} days",
        "passed": within_deadline
    }
    
    # Step 6: Check FIN-001 (meal limit)
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    limit = meal_limits.get(grade)
    amount = claim["amount"]
    
    if limit is None:
        # No limit known for this grade
        within_limit = False
        checked_msg = f"grade '{grade}' has no limit in the rule card"
    else:
        within_limit = amount <= limit
        checked_msg = f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
    
    meal_limit_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit",
        "checked": checked_msg,
        "passed": within_limit
    }
    
    # Step 7: Determine decision and decided_by
    if not duplicate_check["passed"]:
        decision = "refused"
        decided_by = "FIN-008"
    elif not deadline_check["passed"]:
        decision = "refused"
        decided_by = "FIN-003"
    elif not meal_limit_check["passed"]:
        decision = "manager_review"
        decided_by = ""
    else:
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 8 & 9: Build and return result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": [meal_limit_check, deadline_check, duplicate_check]
    }
