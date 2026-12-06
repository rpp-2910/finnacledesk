"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize a vendor name: uppercase, collapse spaces, trim.
    
    "Cafe  Aroma " becomes "CAFE AROMA".
    """
    return " ".join(vendor.upper().split())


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
    # Step 2: Parse the expense date and build the duplicate set
    expense_date = date.fromisoformat(claim["expense_date"])
    
    duplicate_set = {
        (_normalize_vendor(item["vendor"]), item["expense_date"])
        for item in earlier_claims
    }
    
    # Step 3: Check FIN-001 meal limit
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    limit = meal_limits.get(grade) if grade else None
    
    if limit is not None:
        meal_ok = claim["amount"] <= limit
        checked_meal = f"Grade {grade}: ₹{claim['amount']} against limit ₹{limit}"
    else:
        meal_ok = False
        checked_meal = f"Grade {grade if grade else 'unknown'}: no limit found"
    
    check_fin001 = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_meal,
        "passed": meal_ok
    }
    
    # Step 4: Check FIN-003 submission deadline
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    deadline_ok = age_days <= max_age
    
    check_fin003 = {
        "rule_id": "FIN-003",
        "name": "Submitted within deadline",
        "checked": f"Expense date {claim['expense_date']}, {age_days} days old (limit: {max_age} days)",
        "passed": deadline_ok
    }
    
    # Step 5: Check FIN-008 duplicate detection
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in duplicate_set
    duplicate_ok = not is_duplicate
    
    check_fin008 = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": f"Vendor '{claim['vendor']}' on {claim['expense_date']}" + (" (found in earlier claims)" if is_duplicate else " (not found in earlier claims)"),
        "passed": duplicate_ok
    }
    
    # Step 6: Decide the outcome
    if not duplicate_ok:
        decision = "refused"
        decided_by = "FIN-008"
    elif not deadline_ok:
        decision = "refused"
        decided_by = "FIN-003"
    elif not meal_ok:
        decision = "manager_review"
        decided_by = ""
    else:
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 7: Return the result dict
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": [check_fin001, check_fin003, check_fin008]
    }
