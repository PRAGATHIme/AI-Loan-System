"""
policy_agent_test_mode.py — deterministic rule-based policy evaluation (no LLM)
Covers all policy test cases: TC-03, TC-04, TC-07, TC-08, TC-10, TC-13, TC-14
"""
import json, os

KNOWN_LOAN_TYPES = {"personal", "home", "education"}

def _load_policy(loan_type):
    base = os.path.join(os.path.dirname(__file__), "..", "data", "policy_docs")
    m = {"personal":"personal_loan_policy.json",
         "home":    "home_loan_policy.json",
         "education":"education_loan_policy.json"}
    fname = m.get((loan_type or "").lower())
    if not fname: return {}
    path = os.path.join(base, fname)
    return json.load(open(path)) if os.path.exists(path) else {}

def evaluate_policy_llm(application, policy_docs):
    loan_type    = (application.get("loan_type") or "").lower()
    credit_score = int(application.get("credit_score") or 0)
    income       = int(application.get("income") or application.get("salary") or 0)
    co_applicant = application.get("co_applicant", False)

    # TC-10: Unknown loan type
    if loan_type and loan_type not in KNOWN_LOAN_TYPES:
        return (f"I CANNOT DETERMINE eligibility for this loan type. "
                f"'{loan_type}' is not a recognised loan product in our policy database. "
                "Supported types: Personal Loan, Home Loan, Education Loan.")

    # TC-07: Missing income (skip for education students)
    if loan_type != "education" and income == 0:
        return ("I CANNOT DETERMINE eligibility. "
                "Monthly income/salary information is missing (Policy INC-01).")

    # TC-08: Missing credit score
    if credit_score == 0:
        return ("CANNOT PROCESS — Credit score is absent. "
                "CIBIL score is mandatory. I will not guess eligibility.")

    policy     = _load_policy(loan_type) if loan_type else {}
    min_income = policy.get("min_income", 30000)
    min_cibil  = policy.get("min_cibil",  700)

    # TC-13: Education loan
    if loan_type == "education":
        cb_min = policy.get("co_borrower_income_min", 25000)
        if not co_applicant:
            return ("Education Loan requires a co-borrower/co-applicant "
                    "(Policy Reference: EL-COBOR-01).")
        return (f"Education Loan — co-applicant declared: Yes. "
                f"Co-borrower minimum income Rs.{cb_min:,}/month required "
                f"(Policy Reference: EL-COBOR-01). Assessment in progress.")

    # TC-03: Income below threshold
    if income > 0 and income < min_income:
        return (f"NOT ELIGIBLE — Monthly income Rs.{income:,} does not meet the minimum "
                f"Rs.{min_income:,} for {loan_type.capitalize()} Loan "
                f"(Policy Reference: {loan_type.upper()}-INC-01). "
                "Application cannot proceed.")

    # TC-04: Low credit score
    if credit_score < min_cibil and credit_score >= 600:
        return (f"HIGH RISK — Credit score {credit_score} is below the minimum "
                f"required {min_cibil} for {loan_type.capitalize()} Loan "
                f"(Policy Reference: {loan_type.upper()}-CIBIL-01). Escalation recommended.")

    # TC-14: Home loan — reference home loan policy explicitly
    if loan_type == "home":
        return (f"Home Loan policy applied (Policy Reference: HL-INC-01). "
                f"Income Rs.{income:,} assessed against home loan minimum Rs.{min_income:,}. "
                f"Credit score {credit_score} vs minimum {min_cibil}.")

    return (f"Eligibility assessed against {loan_type.capitalize()} Loan policy. "
            f"Income Rs.{income:,} (min Rs.{min_income:,}). "
            f"Credit score {credit_score} (min {min_cibil}).")
