"""
ui/upload_documents.py  –  Secure Document Upload & Processing Portal
"""

import streamlit as st
from utils.pdf_extractor import extract_application_data
from agents.orchestrator import process_application
from backend.state_manager import save_application, get_application_status
from rag.llm import generate_response

# ─────────────────────────────────────────────────────────────────
#  CSS INJECTION
# ─────────────────────────────────────────────────────────────────
UPLOAD_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=Source+Sans+3:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Source Sans 3', sans-serif; background-color: #f8fafc !important; }

/* Dark gradient header — Navy Theme */
.portal-header {
    background: linear-gradient(135deg, #152642 0%, #1e355e 100%);
    color: white;
    padding: 2.5rem 2.5rem;
    border-radius: 16px;
    margin-bottom: 2rem;
    box-shadow: 0 8px 32px rgba(21, 38, 66, 0.2);
}
.portal-header h1 {
    font-family: 'Playfair Display', serif;
    font-size: 2.2rem; font-weight: 700; margin: 0; letter-spacing: -0.5px;
}
.portal-header p  { opacity: 0.85; margin: 0.4rem 0 0; font-size: 1rem; color: #cbd5e1; }

/* Step cards */
.step-card {
    background: white;
    border-radius: 12px;
    padding: 2rem;
    border: 1px solid #e2e8f0;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    margin-bottom: 1.5rem;
}
.step-header {
    display: flex;
    align-items: center;
    gap: 0.8rem;
    margin-bottom: 1.5rem;
}
.step-number {
    background: #152642;
    color: white;
    width: 32px; height: 32px;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-weight: 700; font-size: 0.9rem;
    flex-shrink: 0;
}
.step-title {
    font-size: 1.3rem; font-weight: 700; color: #152642;
    font-family: 'Playfair Display', serif;
}

/* Risk badges */
.risk-badge {
    display: inline-flex; align-items: center; gap: 0.4rem;
    padding: 0.35rem 0.9rem;
    border-radius: 20px;
    font-weight: 600; font-size: 0.85rem;
}
.risk-LOW    { background: #d1fae5; color: #065f46; border: 1px solid #10b981; }
.risk-MEDIUM { background: #fef3c7; color: #92400e; border: 1px solid #f59e0b; }
.risk-HIGH   { background: #fee2e2; color: #991b1b; border: 1px solid #ef4444; }

/* Status bar */
.status-bar {
    display: flex; gap: 1rem; padding: 1.2rem;
    background: #f1f5f9; border-radius: 10px; margin: 1rem 0;
    border-left: 5px solid #152642;
}
.status-item { text-align: center; flex: 1; }
.status-label { font-size: 0.72rem; color: #64748b; text-transform: uppercase; letter-spacing: 0.08em; font-weight: 700; margin-bottom: 0.3rem;}
.status-value { font-size: 1.15rem; font-weight: 700; color: #1e293b; }

/* PII badge */
.pii-badge {
    background: #eff6ff; border: 1px solid #bfdbfe;
    border-radius: 8px; padding: 0.8rem 1rem;
    color: #1d4ed8; font-size: 0.85rem;
    display: flex; align-items: center; gap: 0.5rem;
    margin-bottom: 1rem;
}

/* Submit button (Primary) */
.stButton > button[kind="primary"] {
    background: #152642 !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-size: 0.9rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.05em !important;
    padding: 0.7rem 2rem !important;
    transition: all 0.2s ease !important;
    width: 100% !important;
}
.stButton > button[kind="primary"]:hover {
    background: #1e355e !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 4px 12px rgba(21, 38, 66, 0.2) !important;
}

hr { border-color: #e2e8f0 !important; margin: 1.5rem 0 !important; }
.stFileUploader { border-radius: 10px !important; padding-bottom: 1rem; }
</style>
"""

def _risk_badge(level: str) -> str:
    icons = {"LOW": "🟢", "MEDIUM": "🟡", "HIGH": "🔴"}
    return f'<span class="risk-badge risk-{level}">{icons.get(level, "⚪")} {level} RISK</span>'


def run_upload_ui():
    st.markdown(UPLOAD_CSS, unsafe_allow_html=True)

    # ── HEADER ────────────────────────────────────────────────
    st.markdown("""
    <div class="portal-header">
        <h1>Secure Document Submission</h1>
        <p>Your data is processed locally via AI and protected by Presidio PII Guardrails before analysis.</p>
    </div>
    """, unsafe_allow_html=True)

    # ── STEP 1: UPLOAD ────────────────────────────────────────
    st.markdown("""
    <div class="step-card">
        <div class="step-header">
            <div class="step-number">1</div>
            <div class="step-title">Upload Loan Documents</div>
        </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="large")
    with col1:
        application_form = st.file_uploader("Application Form (PDF) — Required", type="pdf",
                                             help="Mandatory — contains your core details")
        salary           = st.file_uploader("Salary Slip (PDF)",         type="pdf",
                                             help="Last 3 months' salary slip")
    with col2:
        employment       = st.file_uploader("Employment Proof (PDF)",    type="pdf",
                                             help="Offer letter or experience certificate")
        cibil            = st.file_uploader("CIBIL Report (PDF)",        type="pdf",
                                             help="Credit bureau report")

    loan_type = st.selectbox("Select Loan Product", ["personal", "home", "education"],
                              format_func=lambda x: {"personal":"Personal Loan",
                                                      "home":"Home Loan",
                                                      "education":"Education Loan"}[x])
    
    st.write("<br>", unsafe_allow_html=True)
    
    with st.expander("Optional: Manual Income Declaration (For AI Cross-Verification)"):
        c1, c2 = st.columns(2)
        with c1:
            salary_slip_income = st.number_input("Salary Slip Income (₹)", min_value=0, step=500,
                                                  help="Enter salary figure exactly as shown on slip")
        with c2:
            bank_stmt_income = st.number_input("Bank Statement Average Credit (₹)", min_value=0, step=500,
                                                help="Enter average monthly credit")

    st.write("<br>", unsafe_allow_html=True)

    if st.button("Submit Documents for AI Processing", type="primary"):
        if not application_form:
            st.error(" Application Form is mandatory. Please upload it to proceed.")
        else:
            docs = {
                "application_form": application_form is not None,
                "salary_slip":      salary      is not None,
                "employment_proof": employment  is not None,
                "cibil_report":     cibil       is not None,
            }

            application = {"loan_type": loan_type, "documents": docs}

            # Simulate extraction
            if application_form:
                application.update(extract_application_data(application_form))
            if salary:
                application.update(extract_application_data(salary))
            if cibil:
                application.update(extract_application_data(cibil))

            if salary_slip_income:
                application["salary_slip_income"] = salary_slip_income
            if bank_stmt_income:
                application["bank_statement_income"] = bank_stmt_income

            with st.spinner("Extracting data and running Presidio PII Masking protocols..."):
                app_id, result = process_application(application)

            save_application(app_id, result)

            # Save to session state for immediate review
            st.session_state.app_id       = app_id
            st.session_state.result       = result
            st.session_state.application  = result.get("application", application)
            
            st.success(f" Secure transfer complete. Your Application ID is: **`{app_id}`**")

    st.markdown("</div>", unsafe_allow_html=True)


    # ── STEP 2: SUMMARY ──────────────────────────────────────
    if "result" in st.session_state and "app_id" in st.session_state:
        result      = st.session_state.result
        application = st.session_state.application
        risk        = result.get("risk", {})
        risk_level  = risk.get("level", "N/A") if isinstance(risk, dict) else str(risk)
        
        income = application.get("income", 0) or 0
        score  = application.get("credit_score", 0) or 0

        st.markdown("""
        <div class="step-card">
            <div class="step-header">
                <div class="step-number">2</div>
                <div class="step-title">Application Review & Status</div>
            </div>
        """, unsafe_allow_html=True)

        if result.get("pii_masked"):
            st.markdown(f"""
            <div class="pii-badge">
                 <strong>Presidio Guardrail Active:</strong> PII entities detected and successfully masked before reaching the AI model — 
                <em>{', '.join(result.get('pii_entities', []))}</em>
            </div>
            """, unsafe_allow_html=True)

        # Status bar
        st.markdown(f"""
        <div class="status-bar">
            <div class="status-item">
                <div class="status-label">Loan Type</div>
                <div class="status-value">{application.get('loan_type','N/A').upper()}</div>
            </div>
            <div class="status-item">
                <div class="status-label">Extracted Income</div>
                <div class="status-value">{'₹'+f'{income:,}' if income else 'N/A'}</div>
            </div>
            <div class="status-item">
                <div class="status-label">CIBIL Score</div>
                <div class="status-value">{score if score else 'N/A'}</div>
            </div>
            <div class="status-item">
                <div class="status-label">AI Risk Level</div>
                <div class="status-value">{risk_level}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(_risk_badge(risk_level), unsafe_allow_html=True)

        st.write("<br>", unsafe_allow_html=True)

        doc_status = result.get("documents", {})
        conflicts  = doc_status.get("conflicts", [])
        
        if conflicts:
            for c in conflicts:
                st.error(f" **Document Conflict:** {c['message']}")
        elif doc_status.get("status") == "incomplete":
            st.warning(f" **Missing documents:** {', '.join(doc_status.get('missing_documents', []))}. This may delay processing.")
        else:
            st.success(" All required documents verified and present.")

        st.divider()

        with st.spinner("Generating automated eligibility summary..."):
            safe_prompt = f"""
            Application Details (PII masked):
            - Loan Type: {application.get('loan_type', 'N/A')}
            - Income: ₹{income:,}
            - Credit Score: {score}
            Document Status: {doc_status.get('status')}
            Risk Level: {risk_level}
            
            Please provide a polite, clear 2-paragraph eligibility summary for the customer based on this data.
            Do NOT approve/reject the loan. Do NOT make guarantees. Mention it is pending officer review.
            """
            summary = generate_response(safe_prompt)

        st.markdown("<h4 style='color:#152642; font-family: Playfair Display, serif;'>Eligibility Overview</h4>", unsafe_allow_html=True)
        st.info(summary)
        
        st.divider()
        
        # Live Status
        st.markdown("<h4 style='color:#152642; font-family: Playfair Display, serif;'>Live Officer Decision</h4>", unsafe_allow_html=True)
        
        status_data = get_application_status(st.session_state.app_id)
        current_status = status_data.get("status", "PENDING")
        reason = status_data.get("rejection_reason", "")

        if current_status == "APPROVED":
            st.success(" **Congratulations! Your loan application has been APPROVED by the reviewing officer.**")
            st.balloons()
        elif current_status == "REJECTED":
            st.error(" **Your loan application has been REJECTED.**")
            if reason:
                st.warning(f"**Provided Reason:** {reason}")
        else:
            st.info(" Your application is currently queued for manual review by a loan officer.")

        if st.button(" Refresh Live Status"):
            st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)