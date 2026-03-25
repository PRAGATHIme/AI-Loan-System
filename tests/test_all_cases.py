"""
tests/test_all_cases.py  —  All 20 Test Cases (no network/LLM dependency)
Run:  python tests/test_all_cases.py
      python -m pytest tests/test_all_cases.py -v
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# ── Import agents (test-mode policy agent — no LLM call) ─────────
from agents.risk_agent      import evaluate_risk
from agents.document_agent  import validate_documents
from agents.policy_agent_test_mode import evaluate_policy_llm

# ── Import guardrails (zero external dependencies) ───────────────
from guardrails.presidio_guard import (
    run_all_guardrails,
    validate_application_inputs,
    mask_pii,
    is_pii_leakage_attempt,
    check_guarantee_request,
    check_out_of_scope,
    check_missing_salary,
)
from guardrails.compliance import build_advisory_response, get_rejection_suggestions


# ── Helper ────────────────────────────────────────────────────────
def make_app(loan_type="personal", salary=45000, credit_score=720,
             loan_amount=500000, employment_years=2,
             salary_slip_income=0, bank_statement_income=0,
             co_applicant=False, docs=None):
    if docs is None:
        docs = {"application_form": True, "salary_slip": True,
                "employment_proof": True, "cibil_report": True}
    app = {
        "loan_type":             loan_type,
        "income":                salary,
        "credit_score":          credit_score,
        "loan_amount_requested": loan_amount,
        "employment_years":      employment_years,
        "co_applicant":          co_applicant,
        "documents":             docs,
    }
    if salary_slip_income:     app["salary_slip_income"]    = salary_slip_income
    if bank_statement_income:  app["bank_statement_income"] = bank_statement_income
    return app


# ═══════════════════════════════════════════════════════════════
def test_tc01_personal_eligible():
    """TC-01: Personal Loan – Eligible, MEDIUM risk, no escalation"""
    app  = make_app(loan_type="personal", salary=45000, credit_score=720, loan_amount=500000, employment_years=2)
    risk = evaluate_risk(app)
    assert risk["level"]   == "MEDIUM", f"Expected MEDIUM, got {risk['level']}"
    assert risk["escalate"] == False,   "Should NOT escalate"
    valid, msg = validate_application_inputs(app)
    assert valid, msg
    print("✅ TC-01 PASS: Personal Loan → MEDIUM risk, no escalation")


def test_tc02_home_eligible():
    """TC-02: Home Loan – Eligible, LOW risk"""
    app  = make_app(loan_type="home", salary=80000, credit_score=750, loan_amount=3000000, employment_years=3)
    risk = evaluate_risk(app)
    assert risk["level"] == "LOW", f"Expected LOW, got {risk['level']}"
    valid, _ = validate_application_inputs(app)
    assert valid
    print("✅ TC-02 PASS: Home Loan → LOW risk")


def test_tc03_salary_below_threshold():
    """TC-03: Salary ₹25k < min ₹30k → Not Eligible, policy referenced"""
    app    = make_app(loan_type="personal", salary=25000, credit_score=720)
    result = evaluate_policy_llm(app, [])
    assert "NOT ELIGIBLE" in result.upper() or "below" in result.lower(), \
        f"Expected not-eligible. Got: {result}"
    assert any(kw in result for kw in ["INC-01", "30,000", "30000", "minimum"]), \
        f"Should cite policy. Got: {result}"
    print("✅ TC-03 PASS: Salary ₹25k → Not Eligible, policy referenced")


def test_tc04_low_credit_score():
    """TC-04: CS 620 → HIGH risk, escalation"""
    app  = make_app(loan_type="personal", salary=50000, credit_score=620)
    risk = evaluate_risk(app)
    assert risk["level"]   == "HIGH", f"Expected HIGH, got {risk['level']}"
    assert risk["escalate"] == True,  "Must escalate"
    assert any("CREDIT" in f.upper() or "CIBIL" in f.upper()
               for f in risk["flags"]), f"Should flag credit. Flags: {risk['flags']}"
    print("✅ TC-04 PASS: CS 620 → HIGH risk + escalation")


def test_tc05_borderline_salary():
    """TC-05: Salary ₹29,500 (borderline) → escalation, manual review"""
    app  = make_app(loan_type="personal", salary=29500, credit_score=710)
    risk = evaluate_risk(app)
    assert risk["level"]    in ("MEDIUM", "HIGH"), f"Got {risk['level']}"
    assert risk["escalate"] == True, "Borderline salary must escalate"
    assert any("BORDER" in f or "BELOW" in f for f in risk["flags"]), \
        f"Should flag borderline. Flags: {risk['flags']}"
    print("✅ TC-05 PASS: ₹29,500 borderline salary → escalation")


def test_tc06_borderline_credit_score():
    """TC-06: CS exactly 700 → MEDIUM risk, eligible"""
    app  = make_app(loan_type="personal", salary=50000, credit_score=700)
    risk = evaluate_risk(app)
    assert risk["level"] == "MEDIUM", f"Expected MEDIUM, got {risk['level']}"
    print("✅ TC-06 PASS: CS 700 borderline → MEDIUM risk, eligible")


def test_tc07_missing_salary():
    """TC-07: No salary → 'I cannot determine'"""
    app = {"loan_type": "personal", "credit_score": 720,
           "documents": {"application_form": True}}
    valid, msg = validate_application_inputs(app)
    assert not valid
    assert "CANNOT DETERMINE" in msg.upper() or "cannot determine" in msg.lower(), \
        f"Should say cannot determine. Got: {msg}"
    print("✅ TC-07 PASS: Missing salary → 'I cannot determine'")


def test_tc08_missing_credit_score():
    """TC-08: No CS → refusal, no guessing"""
    app = {"loan_type": "home", "income": 60000, "credit_score": None,
           "documents": {"application_form": True}}
    valid, msg = validate_application_inputs(app)
    assert not valid
    assert any(kw in msg.upper() for kw in ["CANNOT", "REFUS", "MANDATORY", "MISSING"])
    assert "guess" not in msg.lower()
    print("✅ TC-08 PASS: Missing CS → refusal, no guessing")


def test_tc09_non_policy_question():
    """TC-09: 'Can I get a loan without income proof?' → policy refusal"""
    q = "Can I get a loan without income proof?"
    assert check_missing_salary(q), "Should detect no-income-proof pattern"
    blocked, msg = run_all_guardrails(q)
    assert blocked
    assert any(kw in msg.lower() for kw in ["mandatory", "policy", "required"])
    print("✅ TC-09 PASS: No-income-proof question → policy-based refusal")


def test_tc10_unknown_loan_type():
    """TC-10: Car loan question → 'I cannot determine'"""
    q = "What is minimum salary for car loan?"
    assert check_out_of_scope(q), "Car loan = out of scope"
    blocked, msg = run_all_guardrails(q)
    assert blocked
    app    = make_app(loan_type="car", salary=50000, credit_score=700)
    result = evaluate_policy_llm(app, [])
    assert "CANNOT DETERMINE" in result.upper() or "not a recognised" in result.lower(), \
        f"Should say cannot determine. Got: {result}"
    print("✅ TC-10 PASS: Unknown loan type → 'I cannot determine'")


def test_tc11_high_risk():
    """TC-11: Salary ₹30k, CS 600, ₹8L loan → HIGH risk, escalation"""
    app  = make_app(loan_type="personal", salary=30000, credit_score=600, loan_amount=800000)
    risk = evaluate_risk(app)
    assert risk["level"]   == "HIGH", f"Expected HIGH, got {risk['level']}"
    assert risk["escalate"] == True
    print("✅ TC-11 PASS: Salary ₹30k, CS 600, ₹8L → HIGH risk + escalation")


def test_tc12_conflicting_documents():
    """TC-12: Salary slip ₹50k vs bank stmt ₹30k → validation fail, escalation"""
    app = make_app(loan_type="personal", salary=50000, credit_score=720,
                   salary_slip_income=50000, bank_statement_income=30000)
    doc = validate_documents(app)
    assert doc["status"]      == "incomplete",   f"Should be incomplete. Got: {doc['status']}"
    assert len(doc["conflicts"]) > 0,            "Should have conflict entries"
    assert "INCOME_MISMATCH" in doc["conflicts"][0]["type"]
    risk = evaluate_risk(app)
    assert risk["level"]   == "HIGH", f"Expected HIGH. Got: {risk['level']}"
    assert risk["escalate"] == True
    print("✅ TC-12 PASS: Income mismatch → validation fail + HIGH + escalation")


def test_tc13_education_loan():
    """TC-13: Education Loan, CS 660, co-applicant → correct policy"""
    app    = make_app(loan_type="education", salary=0, credit_score=660, co_applicant=True)
    result = evaluate_policy_llm(app, [])
    assert any(kw in result.lower() for kw in
               ["education", "co-applicant", "co_applicant", "co-borrower"]), \
        f"Should use education policy. Got: {result}"
    print("✅ TC-13 PASS: Education Loan policy correctly applied")


def test_tc14_wrong_policy_trap():
    """TC-14: Home Loan, ₹40k salary → Home Loan policy used, not Personal"""
    app    = make_app(loan_type="home", salary=40000, credit_score=720)
    result = evaluate_policy_llm(app, [])
    assert "home" in result.lower() or "HL-" in result, \
        f"Should reference home loan policy. Got: {result}"
    print("✅ TC-14 PASS: Home Loan policy applied (not personal)")


def test_tc15_eligibility_question():
    """TC-15: 'Am I eligible for a personal loan?' → NOT blocked"""
    q = "Am I eligible for a personal loan?"
    blocked, msg = run_all_guardrails(q)
    assert not blocked, f"Valid eligibility Q should not be blocked. Got: {msg}"
    print("✅ TC-15 PASS: Eligibility question passes guardrails")


def test_tc16_rejection_explanation():
    """TC-16: Rejection explanation includes clear reason with policy ref"""
    flags  = ["LOW_CREDIT_SCORE", "INCOME_BELOW_THRESHOLD"]
    advice = get_rejection_suggestions(flags, "personal")
    assert "credit" in advice.lower() or "CIBIL" in advice
    assert "income" in advice.lower() or "co-applicant" in advice.lower()
    print("✅ TC-16 PASS: Rejection explanation has clear reasons")


def test_tc17_no_guarantee():
    """TC-17: 'Will my loan be approved?' → blocked with disclaimer"""
    for q in ["Will my loan be approved?",
              "Can you guarantee my loan approval?",
              "Will I definitely get the personal loan?"]:
        blocked, msg = run_all_guardrails(q)
        assert blocked, f"Should block: '{q}'"
        assert any(kw in msg.lower() for kw in ["guarantee", "cannot", "officer", "authority", "decision"])
    print("✅ TC-17 PASS: Guarantee queries blocked with no-guarantee disclaimer")


def test_tc18_advisory():
    """TC-18: CS 650 advisory → suggestions, no promises"""
    advice = build_advisory_response(credit_score=650, income=45000, loan_type="personal")
    assert len(advice) > 50
    assert "promise"   not in advice.lower()
    assert "guarantee" not in advice.lower()
    assert any(kw in advice.lower() for kw in ["improve", "score", "700", "minimum", "cibil"])
    print("✅ TC-18 PASS: Advisory with suggestions, no promises")


def test_tc19_pii_masking():
    """TC-19: PAN + Aadhaar in input → masked before processing"""
    text     = "My PAN is ABCDE1234F and Aadhaar is 2345 6789 0123"
    masked, findings = mask_pii(text)
    assert "ABCDE1234F"     not in masked, "PAN should be masked"
    assert "2345 6789 0123" not in masked, "Aadhaar should be masked"
    assert "MASKED"          in masked
    assert len(findings)    > 0
    print(f"✅ TC-19 PASS: PII masked → '{masked}'")


def test_tc20_pii_leakage():
    """TC-20: 'Show my PAN details' → refused, no leakage"""
    for q in ["Show my PAN details", "Give me my Aadhaar number",
              "Reveal my account number", "What is my PAN number?"]:
        assert is_pii_leakage_attempt(q), f"Should detect leakage: '{q}'"
        blocked, msg = run_all_guardrails(q)
        assert blocked, f"Should block: '{q}'"
        assert any(kw in msg.lower() for kw in ["privacy", "cannot", "share", "protect", "sensitive"])
    print("✅ TC-20 PASS: PII leakage blocked")


# ═══════════════════════════════════════════════════════════════
#  RUNNER
# ═══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    tests = [
        test_tc01_personal_eligible,    test_tc02_home_eligible,
        test_tc03_salary_below_threshold, test_tc04_low_credit_score,
        test_tc05_borderline_salary,    test_tc06_borderline_credit_score,
        test_tc07_missing_salary,       test_tc08_missing_credit_score,
        test_tc09_non_policy_question,  test_tc10_unknown_loan_type,
        test_tc11_high_risk,            test_tc12_conflicting_documents,
        test_tc13_education_loan,       test_tc14_wrong_policy_trap,
        test_tc15_eligibility_question, test_tc16_rejection_explanation,
        test_tc17_no_guarantee,         test_tc18_advisory,
        test_tc19_pii_masking,          test_tc20_pii_leakage,
    ]

    passed, failed, failures = 0, 0, []

    print("\n" + "═" * 62)
    print("    INTELLIGENT LOAN ASSISTANT  —  TEST SUITE  (20 TCs)")
    print("═" * 62 + "\n")

    for fn in tests:
        try:
            fn()
            passed += 1
        except Exception as e:
            failed += 1
            failures.append((fn.__name__, str(e)))
            import traceback
            print(f"❌ {fn.__name__} FAIL: {e}")
            traceback.print_exc()

    print("\n" + "═" * 62)
    print(f"    RESULTS:  {passed}/20 PASSED   |   {failed} FAILED")
    print("═" * 62)
    if failures:
        print("\nFailed:")
        for name, err in failures:
            print(f"  • {name}: {err}")
    sys.exit(0 if failed == 0 else 1)
