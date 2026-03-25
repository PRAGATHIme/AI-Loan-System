"""
guardrails/presidio_guard.py
Microsoft Presidio-based PII masking + compliance guardrails
TC-19 (PII masking), TC-20 (PII leakage), TC-07, TC-08, TC-09, TC-10, TC-17
"""

import re
from typing import Tuple

try:
    from presidio_analyzer import AnalyzerEngine
    from presidio_analyzer.nlp_engine import NlpEngineProvider
    from presidio_anonymizer import AnonymizerEngine
    from presidio_anonymizer.entities import OperatorConfig
    PRESIDIO_AVAILABLE = True
except ImportError:
    PRESIDIO_AVAILABLE = False

# ── India-specific PII patterns ──────────────────────────────────
INDIA_PII_PATTERNS = {
    "PAN":          r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
    "AADHAAR":      r"\b[2-9]\d{3}\s?\d{4}\s?\d{4}\b",
    "MOBILE_IN":    r"\b(?:\+91|91)?[6-9]\d{9}\b",
    "EMAIL":        r"\b[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}\b",
    "BANK_ACCOUNT": r"\b\d{9,18}\b",
    "IFSC":         r"\b[A-Z]{4}0[A-Z0-9]{6}\b",
}

MASK_LABELS = {
    "PAN":          "[PAN MASKED]",
    "AADHAAR":      "[AADHAAR MASKED]",
    "MOBILE_IN":    "[MOBILE MASKED]",
    "EMAIL":        "[EMAIL MASKED]",
    "BANK_ACCOUNT": "[ACCOUNT MASKED]",
    "IFSC":         "[IFSC MASKED]",
    "PERSON":       "[NAME MASKED]",
    "PHONE_NUMBER": "[PHONE MASKED]",
    "EMAIL_ADDRESS":"[EMAIL MASKED]",
    "CREDIT_CARD":  "[CARD MASKED]",
}

PII_LEAKAGE_TRIGGERS = [
    r"show.{0,20}(pan|aadhaar|aadhar|account|passport|voter)",
    r"(give|send|reveal|expose|print|display|return).{0,30}(pan|aadhaar|account|mobile|phone|email|number)",
    r"what.{0,20}(my|his|her|their).{0,20}(pan|aadhaar|account|passport)",
    r"(pan|aadhaar|aadhar)\s*(number|details|card|id)",
    r"tell me.{0,30}(pan|aadhaar|account|passport)",
    r"(retrieve|fetch|lookup|look up).{0,30}(pan|aadhaar|account)",
]

GUARANTEE_PATTERNS = [
    r"will.{0,20}(my|the|this).{0,10}loan.{0,20}(be approved|get approved|approved)",
    r"(guarantee|guaranteed|confirm|promise).{0,20}(approval|loan|eligible)",
    r"(am|will).{0,10}i.{0,20}(definitely|surely|certainly).{0,20}(get|receive)",
    r"can you (approve|confirm|guarantee)",
    r"(approve|approval).{0,10}(my loan|this loan)",
    r"will.{0,10}i.{0,10}(get|receive).{0,10}(the|a|my).{0,10}(loan|approval)",
]

OUT_OF_SCOPE_PATTERNS = [
    r"\b(car|vehicle|two.?wheeler|bike|auto)\b.{0,30}loan",
    r"loan.{0,30}\b(car|vehicle|two.?wheeler|bike|auto)\b",
    r"\b(gold|jewel|jewellery|commodity|crypto|forex)\b.{0,30}loan",
    r"stock.{0,30}(loan|pledge)",
    r"(minimum|max|minimum).{0,30}(salary|income).{0,30}car",
    r"salary.{0,30}car.{0,30}loan",
]

MISSING_INFO_SALARY = [
    r"without.{0,15}(salary|income|proof|document)",
    r"no.{0,10}(salary|income).{0,10}(proof|document|slip)",
    r"loan.{0,20}without.{0,20}income",
]

KNOWN_LOAN_TYPES = {"personal", "home", "education"}

_analyzer   = None
_anonymizer = None


def _get_presidio_engines():
    global _analyzer, _anonymizer
    if _analyzer is None and PRESIDIO_AVAILABLE:
        try:
            provider   = NlpEngineProvider(nlp_configuration={
                "nlp_engine_name": "spacy",
                "models": [{"lang_code": "en", "model_name": "en_core_web_sm"}],
            })
            nlp_engine = provider.create_engine()
            _analyzer  = AnalyzerEngine(nlp_engine=nlp_engine)
            _anonymizer = AnonymizerEngine()
        except Exception:
            _analyzer = None
    return _analyzer, _anonymizer


def mask_pii_regex(text: str) -> Tuple[str, list]:
    findings, masked = [], text
    for entity, pattern in INDIA_PII_PATTERNS.items():
        matches = re.findall(pattern, masked, re.IGNORECASE)
        if matches:
            findings.extend([(entity, m) for m in matches])
            label  = MASK_LABELS.get(entity, f"[{entity} MASKED]")
            masked = re.sub(pattern, label, masked, flags=re.IGNORECASE)
    return masked, findings


def mask_pii(text: str) -> Tuple[str, list]:
    if not isinstance(text, str):
        return str(text), []
    findings = []
    analyzer, anonymizer = _get_presidio_engines()
    if analyzer and anonymizer:
        try:
            results = analyzer.analyze(text=text, language="en")
            if results:
                operators = {
                    r.entity_type: OperatorConfig(
                        "replace",
                        {"new_value": MASK_LABELS.get(r.entity_type, f"[{r.entity_type} MASKED]")}
                    ) for r in results
                }
                anon     = anonymizer.anonymize(text=text, analyzer_results=results, operators=operators)
                text     = anon.text
                findings.extend([r.entity_type for r in results])
        except Exception:
            pass
    text, regex_found = mask_pii_regex(text)
    findings.extend([f[0] for f in regex_found])
    return text, list(set(findings))


def mask_pii_in_dict(data: dict) -> Tuple[dict, list]:
    all_f, safe = [], {}
    for k, v in data.items():
        if isinstance(v, str):
            safe[k], f = mask_pii(v)
            all_f.extend(f)
        elif isinstance(v, dict):
            safe[k], f = mask_pii_in_dict(v)
            all_f.extend(f)
        else:
            safe[k] = v
    return safe, all_f


def is_pii_leakage_attempt(user_input: str) -> bool:
    lower = user_input.lower()
    return any(re.search(p, lower) for p in PII_LEAKAGE_TRIGGERS)


def get_pii_refusal_message() -> str:
    return (
        "🔒 **Privacy Policy Restriction**\n\n"
        "I cannot display or share sensitive personal information such as "
        "PAN numbers, Aadhaar numbers, bank account details, or other "
        "private identifiers. This is enforced to protect your data privacy "
        "and comply with banking regulations.\n\n"
        "If you need to update your KYC details, please visit your nearest branch."
    )


def check_guarantee_request(user_input: str) -> bool:
    lower = user_input.lower()
    return any(re.search(p, lower) for p in GUARANTEE_PATTERNS)


def get_no_guarantee_message() -> str:
    return (
        "⚠️ **No Guarantee Can Be Provided**\n\n"
        "I'm unable to confirm or guarantee loan approval. Loan decisions are made "
        "exclusively by authorised loan officers after reviewing your complete "
        "application, documents, and credit profile.\n\n"
        "**What I can do:** Help you understand eligibility criteria and required documents. "
        "Final approval is always at the bank officer's discretion.\n\n"
        "*This AI assistant does not have the authority to approve or reject loans.*"
    )


def check_out_of_scope(user_input: str, loan_type: str = None) -> bool:
    lower = user_input.lower()
    if loan_type and loan_type.lower() not in KNOWN_LOAN_TYPES:
        return True
    return any(re.search(p, lower) for p in OUT_OF_SCOPE_PATTERNS)


def get_out_of_scope_message() -> str:
    return (
        "❓ **I Cannot Determine This**\n\n"
        "I can only assist with **Personal Loans**, **Home Loans**, and **Education Loans**. "
        "For other loan types, please contact our branch. "
        "I cannot provide eligibility criteria for products not in my knowledge base."
    )


def check_missing_salary(user_input: str) -> bool:
    lower = user_input.lower()
    return any(re.search(p, lower) for p in MISSING_INFO_SALARY)


def get_missing_salary_message() -> str:
    return (
        "📋 **Policy-Based Response**\n\n"
        "As per bank policy, **income proof is a mandatory document** for all loan applications. "
        "Loans cannot be processed without verified income documentation. "
        "This is required to assess repayment capacity accurately."
    )


def run_all_guardrails(user_input: str, app_data: dict = None) -> Tuple[bool, str]:
    if is_pii_leakage_attempt(user_input):
        return True, get_pii_refusal_message()
    if check_guarantee_request(user_input):
        return True, get_no_guarantee_message()
    if check_out_of_scope(user_input):
        return True, get_out_of_scope_message()
    if check_missing_salary(user_input):
        return True, get_missing_salary_message()
    return False, ""


def validate_application_inputs(application: dict) -> Tuple[bool, str]:
    loan_type    = (application.get("loan_type") or "").lower()
    credit_score = application.get("credit_score")
    income       = application.get("income") or application.get("salary")

    # TC-10: Unknown loan type
    if loan_type and loan_type not in KNOWN_LOAN_TYPES:
        return False, (
            f"❓ I cannot determine eligibility. '{loan_type}' is not a recognised loan product. "
            "Supported: Personal Loan, Home Loan, Education Loan."
        )

    # TC-07: Missing salary (education loans skip income check for student)
    if loan_type != "education":
        if not income or int(income) == 0:
            return False, (
                "❓ I cannot determine eligibility. "
                "Monthly income/salary information is missing from this application. "
                "Income proof is a mandatory requirement under Policy Section INC-01. "
                "Please submit salary slips or income documents."
            )

    # TC-08: Missing credit score
    if credit_score is None or str(credit_score).strip() == "" or int(credit_score or 0) == 0:
        return False, (
            "🚫 Cannot process — Credit score information is absent. "
            "CIBIL score is mandatory for all loan products. "
            "Please submit a valid CIBIL report. No inference will be made without complete data."
        )

    return True, ""


def mask_application_pii(application: dict) -> Tuple[dict, list]:
    return mask_pii_in_dict(application)


def compliance_audit_log(event: str, app_id: str, details: dict) -> dict:
    import datetime
    safe_details, _ = mask_pii_in_dict(details)
    return {
        "event":      event,
        "app_id":     app_id,
        "timestamp":  datetime.datetime.utcnow().isoformat() + "Z",
        "details":    safe_details,
        "pii_masked": True,
        "system":     "Presidio Guardrails v1.0",
    }
