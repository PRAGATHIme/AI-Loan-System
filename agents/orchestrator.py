"""
agents/orchestrator.py
Enhanced orchestrator with Presidio guardrails and full test case support
"""

import uuid
from agents.document_agent import validate_documents
from agents.risk_agent import evaluate_risk
from agents.policy_agent import evaluate_policy_llm
from rag.retriever import retrieve
from backend.state_manager import APPLICATION_DB
from guardrails.presidio_guard import (
    mask_application_pii,
    validate_application_inputs,
    compliance_audit_log,
)


def process_application(application: dict):
    """
    Full processing pipeline with:
    1. PII masking (TC-19)
    2. Input validation (TC-07, TC-08, TC-10)
    3. Document validation (TC-12)
    4. Policy evaluation (all eligibility TCs)
    5. Risk scoring (TC-01..TC-11)
    6. Compliance audit trail
    """
    app_id = str(uuid.uuid4())

    # ── Step 1: PII Masking (TC-19) ──────────────────────────
    safe_application, pii_found = mask_application_pii(application)
    pii_masked = len(pii_found) > 0

    # ── Step 2: Input validation (TC-07, TC-08, TC-10) ───────
    valid, validation_msg = validate_application_inputs(safe_application)
    if not valid:
        result = {
            "application":     safe_application,
            "documents":       {"status": "not_evaluated", "missing_documents": []},
            "policy_analysis": validation_msg,
            "risk":            {"level": "UNKNOWN", "score": 0, "flags": ["MISSING_INPUT"],
                                "escalate": False, "reasons": [validation_msg],
                                "policy_ref": "N/A"},
            "status":          "INCOMPLETE",
            "pii_masked":      pii_masked,
            "audit_log":       compliance_audit_log("VALIDATION_FAILED", app_id, {"reason": validation_msg}),
        }
        APPLICATION_DB[app_id] = result
        return app_id, result

    # ── Step 3: Document validation (TC-12) ──────────────────
    doc_result = validate_documents(safe_application)
    safe_application["_doc_validation"] = doc_result

    # ── Step 4: Policy RAG retrieval ─────────────────────────
    loan_type   = safe_application.get("loan_type", "personal")
    query       = f"{loan_type} loan eligibility rules minimum income credit score"
    policy_docs = retrieve(query, "policy")

    # ── Step 5: Policy evaluation ────────────────────────────
    policy_analysis = evaluate_policy_llm(safe_application, policy_docs)

    # ── Step 6: Risk scoring ──────────────────────────────────
    risk = evaluate_risk(safe_application)

    # ── Step 7: Compile result ────────────────────────────────
    result = {
        "application":     safe_application,
        "documents":       doc_result,
        "policy_analysis": policy_analysis,
        "risk":            risk,
        "status":          "PENDING",
        "pii_masked":      pii_masked,
        "pii_entities":    pii_found,
        "audit_log":       compliance_audit_log("APPLICATION_PROCESSED", app_id, {
            "loan_type":    loan_type,
            "risk_level":   risk["level"],
            "escalate":     risk["escalate"],
            "pii_found":    pii_found,
        }),
    }

    APPLICATION_DB[app_id] = result
    return app_id, result
