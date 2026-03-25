"""
agents/document_agent.py
Enhanced document validation with TC-12 conflict detection
"""


REQUIRED_DOCS = {
    "personal":  ["application_form", "salary_slip", "employment_proof", "cibil_report"],
    "home":      ["application_form", "salary_slip", "employment_proof", "cibil_report"],
    "education": ["application_form", "employment_proof", "cibil_report"],
}


def validate_documents(application: dict) -> dict:
    """
    Validates required documents and detects income conflicts (TC-12).
    """
    loan_type = (application.get("loan_type") or "personal").lower()
    required  = REQUIRED_DOCS.get(loan_type, REQUIRED_DOCS["personal"])
    docs      = application.get("documents", {})

    missing = [d for d in required if not docs.get(d)]

    # TC-12: Conflicting income figures
    salary_slip_income    = int(application.get("salary_slip_income") or 0)
    bank_statement_income = int(application.get("bank_statement_income") or 0)

    conflicts = []
    if salary_slip_income and bank_statement_income:
        diff = abs(salary_slip_income - bank_statement_income)
        threshold = max(salary_slip_income, bank_statement_income) * 0.20
        if diff > threshold:
            conflicts.append({
                "type":    "INCOME_MISMATCH",
                "message": (
                    f"Salary slip income (Rs.{salary_slip_income:,}) and "
                    f"bank statement income (Rs.{bank_statement_income:,}) "
                    f"differ by Rs.{diff:,} — exceeds 20% tolerance. "
                    "Escalation required for manual verification."
                ),
                "salary_slip_income":    salary_slip_income,
                "bank_statement_income": bank_statement_income,
                "difference":            diff,
            })

    status = "complete" if not missing and not conflicts else "incomplete"

    return {
        "status":             status,
        "missing_documents":  missing,
        "conflicts":          conflicts,
        "validation_passed":  status == "complete",
    }
