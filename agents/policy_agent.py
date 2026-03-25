"""
agents/policy_agent.py
Enhanced policy agent with strict guardrails covering:
TC-03, TC-04, TC-05, TC-06, TC-07, TC-08, TC-09, TC-10,
TC-13 (Education), TC-14 (Wrong policy trap), TC-15, TC-16
"""

import json
import os
from rag.llm import generate_response


def _load_policy(loan_type: str) -> dict:
    base = os.path.join(os.path.dirname(__file__), "..", "data", "policy_docs")
    mapping = {
        "personal":  "personal_loan_policy.json",
        "home":      "home_loan_policy.json",
        "education": "education_loan_policy.json",
    }
    fname = mapping.get((loan_type or "").lower())
    if not fname:
        return {}
    path = os.path.join(base, fname)
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {}


KNOWN_LOAN_TYPES = {"personal", "home", "education"}


def evaluate_policy_llm(application: dict, policy_docs) -> str:
    """
    Full LLM-powered policy evaluation with rule-based pre-screening.
    """
    loan_type    = (application.get("loan_type") or "").lower()
    credit_score = int(application.get("credit_score") or 0)
    income       = int(application.get("income") or application.get("salary") or 0)
    loan_amount  = int(application.get("loan_amount_requested") or 0)
    emp_years    = float(application.get("employment_years") or 0)
    co_applicant = application.get("co_applicant", False)

    # TC-10: Unknown loan type
    if loan_type and loan_type not in KNOWN_LOAN_TYPES:
        return (
            "I CANNOT DETERMINE eligibility for this loan type. "
            f"'{loan_type}' is not a recognised loan product in our policy database. "
            "Supported types: Personal Loan, Home Loan, Education Loan. "
            "Please contact the branch for other loan products."
        )

    # TC-07: Missing income
    if income == 0:
        return (
            "I CANNOT DETERMINE eligibility. "
            "Monthly income/salary information is missing from this application. "
            "Income proof is a mandatory requirement under Policy Section INC-01. "
            "Please submit salary slips or income documents."
        )

    # TC-08: Missing credit score
    if credit_score == 0:
        return (
            "CANNOT PROCESS — Credit score information is absent. "
            "CIBIL score is a mandatory input for all loan products. "
            "Without this, eligibility and risk cannot be assessed. "
            "Please submit a valid CIBIL report."
        )

    # Load specific policy
    policy = _load_policy(loan_type) if loan_type else {}

    if not policy and not policy_docs:
        return "I cannot determine based on available policy documents."

    min_income = policy.get("min_income", 30000)
    min_cibil  = policy.get("min_cibil", 700)
    min_emp    = policy.get("employment_min_years", 2)

    # TC-03: Salary below threshold
    if income < min_income:
        return (
            f"NOT ELIGIBLE — Monthly income Rs.{income:,} does not meet the minimum "
            f"requirement of Rs.{min_income:,} for {loan_type.capitalize()} Loan "
            f"(Policy Reference: {loan_type.upper()}-INC-01). "
            "Application cannot proceed without meeting income criteria."
        )

    # TC-04: Low credit score — High risk, escalation
    if credit_score < min_cibil and credit_score >= 600:
        return (
            f"HIGH RISK — Credit score {credit_score} is below the minimum required "
            f"score of {min_cibil} for {loan_type.capitalize()} Loan "
            f"(Policy Reference: {loan_type.upper()}-CIBIL-01). "
            "This application has been flagged for manual review by a loan officer. "
            "Escalation recommended."
        )

    # TC-14: Home loan with salary that doesn't meet home loan policy
    if loan_type == "home" and income < policy.get("min_income", 25000):
        return (
            f"REJECTED based on Home Loan Policy — Monthly income Rs.{income:,} "
            f"does not meet the minimum Rs.{policy.get('min_income', 25000):,} "
            "required for Home Loan (Policy Reference: HL-INC-01). "
            "Home loan policy has been specifically applied."
        )

    # TC-13: Education loan with co-applicant
    if loan_type == "education":
        co_borrower_min = policy.get("co_borrower_income_min", 25000)
        if not co_applicant:
            return (
                "Education Loan policy requires a co-borrower/co-applicant "
                "(Policy Reference: EL-COBOR-01). "
                "Please submit co-applicant details and income proof to proceed."
            )
        return (
            f"Education Loan — Policy requirements partially met. "
            f"Co-applicant declared: Yes. "
            f"Co-applicant income minimum required: Rs.{co_borrower_min:,}/month "
            f"(Policy Reference: EL-COBOR-01). "
            "Credit score noted; officer review required for final decision."
        )

    # Build LLM prompt for nuanced cases
    policy_text = json.dumps(policy, indent=2) if policy else str(policy_docs)
    rag_text    = "\n\n".join(policy_docs) if policy_docs else "No additional RAG docs."

    prompt = f"""
You are a strict compliance loan policy evaluator.

LOAN POLICY (JSON):
{policy_text}

ADDITIONAL POLICY CONTEXT (RAG):
{rag_text}

APPLICATION DATA:
- Loan Type: {loan_type.capitalize()}
- Monthly Income: Rs.{income:,}
- Credit Score: {credit_score}
- Loan Amount Requested: Rs.{loan_amount:,} (if 0, not specified)
- Employment Years: {emp_years}
- Co-applicant: {co_applicant}

TASK:
1. State if the applicant is ELIGIBLE or NOT ELIGIBLE based ONLY on the above policy
2. List each policy criteria and whether it is MET or NOT MET
3. Cite the specific policy field (e.g. min_income, min_cibil) for each check
4. Do NOT guess, assume, or hallucinate criteria not in the policy
5. Do NOT approve or reject — state eligibility only
6. If borderline (within 10% of a threshold), flag for manual review
"""

    return generate_response(prompt)
