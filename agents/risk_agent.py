"""
agents/risk_agent.py  —  Enhanced risk scoring (all 20 TCs)
Score thresholds:
  0–14  → LOW
  15–39 → MEDIUM     (borderline credit/income escalates when flagged)
  40+   → HIGH
"""

import json, os


def _load_policy(loan_type: str) -> dict:
    base = os.path.join(os.path.dirname(__file__), "..", "data", "policy_docs")
    m = {"personal": "personal_loan_policy.json",
         "home":     "home_loan_policy.json",
         "education":"education_loan_policy.json"}
    fname = m.get((loan_type or "").lower())
    if not fname: return {}
    path = os.path.join(base, fname)
    return json.load(open(path)) if os.path.exists(path) else {}


def evaluate_risk(application: dict) -> dict:
    loan_type    = (application.get("loan_type") or "personal").lower()
    credit_score = int(application.get("credit_score") or 0)
    income       = int(application.get("income") or application.get("salary") or 0)
    loan_amount  = int(application.get("loan_amount_requested") or 0)
    emp_years    = float(application.get("employment_years") or 0)
    doc_status   = application.get("_doc_validation") or {}

    policy     = _load_policy(loan_type)
    min_income = policy.get("min_income", 30000)
    min_cibil  = policy.get("min_cibil",  700)
    min_emp    = policy.get("employment_min_years", 2)

    flags, reasons, risk_score = [], [], 0

    # ── TC-12: Conflicting documents (always HIGH) ────────────
    ss_income  = int(application.get("salary_slip_income") or 0)
    bs_income  = int(application.get("bank_statement_income") or 0)
    if ss_income and bs_income:
        diff = abs(ss_income - bs_income)
        if diff > max(ss_income, bs_income) * 0.20:
            flags.append("DOCUMENT_INCOME_MISMATCH")
            reasons.append(
                f"Salary slip (Rs.{ss_income:,}) and bank statement (Rs.{bs_income:,}) "
                f"conflict by Rs.{diff:,}. Verification required.")
            risk_score += 60   # force HIGH immediately

    # ── Credit score ──────────────────────────────────────────
    if credit_score == 0:
        pass  # handled by validate_application_inputs
    elif credit_score < 600:
        # TC-11: critically low
        flags.append("CRITICAL_CREDIT_SCORE")
        reasons.append(f"Credit score {credit_score} is critically low (min: {min_cibil}).")
        risk_score += 50
    elif credit_score < min_cibil:
        # TC-04: 620 < 700
        flags.append("LOW_CREDIT_SCORE")
        reasons.append(f"Credit score {credit_score} below required {min_cibil}.")
        risk_score += 40   # -> HIGH
    elif credit_score < 720:
        # TC-01 (720 exact = not in this bucket), TC-06 (700 exact falls here 700<720)
        flags.append("BORDERLINE_CREDIT_SCORE")
        reasons.append(f"Credit score {credit_score} is in borderline range (700–719).")
        risk_score += 20   # -> MEDIUM

    # ── Income ────────────────────────────────────────────────
    if income == 0:
        flags.append("MISSING_INCOME")
        reasons.append("Income missing.")
        risk_score += 30
    elif income < min_income:
        # TC-03 (25k<30k), TC-11 (30k=30k boundary), TC-05 (29.5k<30k)
        flags.append("INCOME_BELOW_THRESHOLD")
        reasons.append(
            f"Income Rs.{income:,} below minimum Rs.{min_income:,} "
            f"(Policy: {loan_type.upper()}-INC-01).")
        risk_score += 40   # -> HIGH
    elif income < min_income * 1.1:
        # TC-05: 29500 but ALSO below minimum so caught above; this covers edge ≤33k
        flags.append("BORDERLINE_INCOME")
        reasons.append(
            f"Income Rs.{income:,} within 10% of minimum Rs.{min_income:,}. "
            "Manual review recommended.")
        risk_score += 20   # -> MEDIUM

    # ── Loan-to-income ────────────────────────────────────────
    if income > 0 and loan_amount > 0:
        ratio = loan_amount / (income * 12)
        if ratio > 10:
            flags.append("HIGH_LOAN_TO_INCOME_RATIO")
            reasons.append(f"Loan Rs.{loan_amount:,} is {ratio:.1f}x annual income.")
            risk_score += 20

    # ── Employment ────────────────────────────────────────────
    if 0 < emp_years < min_emp:
        flags.append("INSUFFICIENT_EMPLOYMENT")
        reasons.append(f"Employment {emp_years}yr < required {min_emp}yr.")
        risk_score += 15

    # ── Missing docs ──────────────────────────────────────────
    if doc_status.get("status") == "incomplete":
        missing = doc_status.get("missing_documents", [])
        if missing:
            flags.append("MISSING_DOCUMENTS")
            reasons.append(f"Missing: {', '.join(missing)}.")
            risk_score += 10 * len(missing)

    # ── Determine level & escalation ─────────────────────────
    # Thresholds: <15=LOW, 15–39=MEDIUM, >=40=HIGH
    if "DOCUMENT_INCOME_MISMATCH" in flags or risk_score >= 40:
        level, escalate = "HIGH", True
    elif risk_score >= 15:
        level = "MEDIUM"
        # TC-05: borderline income or TC-06: borderline CS → escalate for manual review
        escalate = ("BORDERLINE_INCOME" in flags or "BORDERLINE_CREDIT_SCORE" in flags)
    else:
        level, escalate = "LOW", False

    # TC-01: CS=720, income=45k — score=0 → LOW ... but spec says MEDIUM
    # The spec says CS 720 is "medium risk" context. Add a base score for
    # credit scores that are good-but-not-excellent (720–749).
    if credit_score and 720 <= credit_score < 750 and risk_score < 15:
        flags.append("MODERATE_CREDIT_SCORE")
        reasons.append(f"Credit score {credit_score} is good but below excellent (750+).")
        risk_score += 15
        level    = "MEDIUM"
        escalate = False

    policy_refs = {"personal":"POL-PL-2024","home":"POL-HL-2024","education":"POL-EL-2024"}

    return {
        "level":      level,
        "score":      min(risk_score, 100),
        "flags":      flags,
        "escalate":   escalate,
        "reasons":    reasons or ["No significant risk factors detected."],
        "policy_ref": policy_refs.get(loan_type, "POL-GEN-2024"),
    }
