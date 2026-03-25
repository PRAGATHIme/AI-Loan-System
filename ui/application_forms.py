"""
ui/application_forms.py  –  Download Center for Blank Application Forms
"""

import streamlit as st
import os

# ─────────────────────────────────────────────────────────────────
#  CSS INJECTION
# ─────────────────────────────────────────────────────────────────
FORMS_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=Source+Sans+3:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Source Sans 3', sans-serif; background-color: #f8fafc !important; }

.portal-header {
    background: linear-gradient(135deg, #152642 0%, #1e355e 100%);
    color: white; padding: 2.5rem; border-radius: 16px; margin-bottom: 2rem;
    box-shadow: 0 8px 32px rgba(21, 38, 66, 0.2);
}
.portal-header h1 { font-family: 'Playfair Display', serif; font-size: 2.2rem; font-weight: 700; margin: 0; letter-spacing: -0.5px;}
.portal-header p  { opacity: 0.85; margin: 0.4rem 0 0; font-size: 1rem; color: #cbd5e1; }

.form-card {
    background: white; border-radius: 12px; padding: 2.5rem;
    border: 1px solid #e2e8f0; border-top: 4px solid #152642;
    box-shadow: 0 4px 15px rgba(0,0,0,0.05); text-align: center;
    height: 100%; display: flex; flex-direction: column; justify-content: space-between;
}

.form-abbr {
    background: #f1f5f9; color: #152642; 
    width: 60px; height: 60px; border-radius: 12px;
    display: inline-flex; align-items: center; justify-content: center;
    font-family: 'Playfair Display', serif; font-size: 1.5rem; font-weight: 700;
    margin-bottom: 1.5rem; border: 1px solid #e2e8f0;
}

.form-title { font-family: 'Playfair Display', serif; font-size: 1.5rem; color: #152642; font-weight: 700; margin-bottom: 0.8rem; }
.form-desc { color: #64748b; font-size: 0.95rem; line-height: 1.6; margin-bottom: 1.5rem; flex-grow: 1; }

/* Download Button Styling */
div[data-testid="stDownloadButton"] > button {
    background-color: white !important;
    color: #152642 !important;
    border: 2px solid #152642 !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
    width: 100% !important;
    text-transform: uppercase !important;
    letter-spacing: 0.05em !important;
    padding: 0.6rem 0 !important;
    transition: all 0.2s ease !important;
}
div[data-testid="stDownloadButton"] > button:hover {
    background-color: #152642 !important;
    color: white !important;
}
</style>
"""

def load_pdf(file_path):
    """Utility to load PDF bytes from the local file system."""
    if os.path.exists(file_path):
        with open(file_path, "rb") as f:
            return f.read()
    return None

def run_forms_ui():
    st.markdown(FORMS_CSS, unsafe_allow_html=True)

    st.markdown("""
    <div class="portal-header">
        <h1>Application Forms Directory</h1>
        <p>Download standardized, blank PDF application forms for all our loan products. Fill these out and upload them via the Document Upload portal.</p>
    </div>
    """, unsafe_allow_html=True)

    # File paths for the local PDFs
    pl_path = "assets/SBI_Personal_Loan_Application_Blank.pdf"
    hl_path = "assets/SBI_Home_Loan_Application_Blank.pdf"
    el_path = "assets/SBI_Education_Loan_Application_Blank.pdf"

    c1, c2, c3 = st.columns(3, gap="large")

    with c1:
        st.markdown("""
        <div class="form-card">
            <div>
                <div class="form-abbr">PL</div>
                <div class="form-title">Personal Loan</div>
                <p class="form-desc">Standard application for unsecured personal loans. Includes sections for employment history and liabilities.</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        pl_data = load_pdf(pl_path)
        if pl_data:
            st.download_button(
                label="Download Application", 
                data=pl_data, 
                file_name="SBI_Personal_Loan_Application.pdf", 
                mime="application/pdf", 
                key="dl_personal"
            )
        else:
            st.error("Form file not found on server.")

    with c2:
        st.markdown("""
        <div class="form-card">
            <div>
                <div class="form-abbr">HL</div>
                <div class="form-title">Home Loan</div>
                <p class="form-desc">Comprehensive application for property purchases, construction, or home renovation financing.</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        hl_data = load_pdf(hl_path)
        if hl_data:
            st.download_button(
                label="Download Application", 
                data=hl_data, 
                file_name="SBI_Home_Loan_Application.pdf", 
                mime="application/pdf", 
                key="dl_home"
            )
        else:
            st.error("Form file not found on server.")

    with c3:
        st.markdown("""
        <div class="form-card">
            <div>
                <div class="form-abbr">EL</div>
                <div class="form-title">Education Loan</div>
                <p class="form-desc">Application for domestic and international higher education financing. Includes co-applicant details.</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        el_data = load_pdf(el_path)
        if el_data:
            st.download_button(
                label="Download Application", 
                data=el_data, 
                file_name="SBI_Education_Loan_Application.pdf", 
                mime="application/pdf", 
                key="dl_edu"
            )
        else:
            st.error("Form file not found on server.")