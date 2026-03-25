"""
ui/home_page.py  –  Home Landing Page for Loan AI System
"""

import streamlit as st

HOME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=Source+Sans+3:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Source Sans 3', sans-serif;
    background-color: #f8fafc !important;
}

/* Hide sidebar entirely on home page */
section[data-testid="stSidebar"] { display: none !important; }
[data-testid="collapsedControl"]  { display: none !important; }

/* ── Hero ── */
.home-hero {
    background: linear-gradient(135deg, #152642 0%, #1e355e 100%);
    border-radius: 20px;
    padding: 4.5rem 4rem 4rem;
    margin-bottom: 2.5rem;
    position: relative;
    overflow: hidden;
    box-shadow: 0 12px 40px rgba(21, 38, 66, 0.3);
}
.home-hero::before {
    content: '';
    position: absolute;
    top: -100px; right: -80px;
    width: 380px; height: 380px;
    background: radial-gradient(circle, rgba(255,255,255,0.05) 0%, transparent 65%);
    border-radius: 50%;
}
.hero-tag {
    display: inline-block;
    background: rgba(255,255,255,0.1);
    border: 1px solid rgba(255,255,255,0.2);
    border-radius: 4px;
    padding: 0.3rem 0.85rem;
    font-size: 0.72rem;
    font-weight: 700;
    color: rgba(255,255,255,0.9);
    letter-spacing: 0.14em;
    text-transform: uppercase;
    margin-bottom: 1.4rem;
}
.hero-heading {
    font-family: 'Playfair Display', serif;
    font-size: 3.2rem;
    font-weight: 700;
    color: #ffffff;
    line-height: 1.15;
    margin: 0 0 1rem;
    letter-spacing: -0.5px;
}
.hero-heading span { color: #93c5fd; }
.hero-sub {
    font-size: 1.05rem;
    color: rgba(255,255,255,0.75);
    line-height: 1.75;
    max-width: 550px;
    margin: 0 0 2.2rem;
    font-weight: 400;
}
.hero-chips { display: flex; flex-wrap: wrap; gap: 0.6rem; }
.hero-chip {
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.15);
    border-radius: 4px;
    padding: 0.3rem 0.8rem;
    font-size: 0.75rem;
    font-weight: 600;
    color: rgba(255,255,255,0.8);
    letter-spacing: 0.05em;
    text-transform: uppercase;
}

/* ── Stats row ── */
.stats-row {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1.5rem;
    margin-bottom: 2.5rem;
}
.stat-card {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 1.5rem;
    box-shadow: 0 2px 10px rgba(0,0,0,0.04);
    border-top: 4px solid #152642;
    text-align: center;
}
.stat-card-num {
    font-family: 'Playfair Display', serif;
    font-size: 2.2rem;
    font-weight: 700;
    color: #152642;
    line-height: 1;
    margin-bottom: 0.4rem;
}
.stat-card-label {
    font-size: 0.75rem;
    font-weight: 700;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 0.1em;
}

/* ── Portal cards ── */
.portal-card {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 16px;
    padding: 2.5rem 2rem;
    box-shadow: 0 4px 16px rgba(0,0,0,0.05);
    position: relative;
    overflow: hidden;
    height: 340px; 
    display: flex;
    flex-direction: column;
    margin-bottom: 1rem;
}
.portal-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 5px;
    background: #152642;
}
.portal-tag {
    display: inline-block;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    padding: 0.3rem 0.8rem;
    border-radius: 4px;
    margin-bottom: 1.2rem;
    background: #f1f5f9;
    color: #152642;
}
.portal-title {
    font-family: 'Playfair Display', serif;
    font-size: 1.6rem;
    font-weight: 700;
    color: #152642;
    margin: 0 0 0.8rem;
}
.portal-desc {
    font-size: 0.9rem;
    color: #475569;
    line-height: 1.6;
    margin: 0 0 1.5rem;
}
.portal-features {
    list-style: none;
    padding: 0; margin: 0;
    display: flex; flex-direction: column; gap: 0.6rem;
    flex-grow: 1;
}
.portal-features li {
    font-size: 0.85rem;
    color: #334155;
    font-weight: 500;
    display: flex;
    align-items: center;
    gap: 0.6rem;
}
.feat-rule {
    display: inline-block;
    width: 16px; height: 2px;
    flex-shrink: 0;
    background: #3b82f6;
}

/* ── Buttons ── */
div[data-testid="stButton"] > button {
    font-family: 'Source Sans 3', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.85rem !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
    border-radius: 8px !important;
    padding: 0.8rem 1.5rem !important;
    border: none !important;
    background-color: #152642 !important;
    color: white !important;
    transition: all 0.2s ease !important;
    width: 100% !important;
    box-shadow: 0 4px 12px rgba(21,38,66,0.15) !important;
}
div[data-testid="stButton"] > button:hover {
    background-color: #1e355e !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 16px rgba(21,38,66,0.25) !important;
}

/* ── Footer ── */
.home-footer {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 1.2rem 2rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 1.5rem;
}
.footer-left  { font-size: 0.82rem; color: #475569; font-weight: 500; }
.footer-right { font-size: 0.75rem; color: #94a3b8; font-weight: 600; }
</style>
"""

def run_home_ui():
    st.markdown(HOME_CSS, unsafe_allow_html=True)

    # ── Hero ──────────────────────────────────────────────────────
    st.markdown("""
    <div class="home-hero">
        <div class="hero-tag">Loan Intelligence Platform</div>
        <div class="hero-heading">
            Intelligent Lending.<br>
            <span>Decisioned with Precision.</span>
        </div>
        <p class="hero-sub">
            A unified AI-powered platform for loan processing, risk assessment,
            and policy compliance — built for customers and bank officers alike.
        </p>
        <div class="hero-chips">
            <span class="hero-chip">Presidio PII Guardrails</span>
            <span class="hero-chip">Groq &middot; LLaMA 3.3</span>
            <span class="hero-chip">RAG &middot; ChromaDB</span>
            <span class="hero-chip">AI Risk Scoring</span>
            <span class="hero-chip">Policy Compliance</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Stats ─────────────────────────────────────────────────────
    st.markdown("""
    <div class="stats-row">
        <div class="stat-card">
            <div class="stat-card-num">3s</div>
            <div class="stat-card-label">Avg. AI Decision</div>
        </div>
        <div class="stat-card">
            <div class="stat-card-num">99%</div>
            <div class="stat-card-label">PII Compliance</div>
        </div>
        <div class="stat-card">
            <div class="stat-card-num">3</div>
            <div class="stat-card-label">Loan Types</div>
        </div>
        <div class="stat-card">
            <div class="stat-card-num">Live</div>
            <div class="stat-card-label">Status Updates</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Row 1: Document Upload & Policy Chatbot ───────────────────
    r1c1, r1c2 = st.columns(2, gap="large")
    
    with r1c1:
        st.markdown("""
        <div class="portal-card">
            <span class="portal-tag">Customer Access</span>
            <div class="portal-title">Submit Application</div>
            <p class="portal-desc">
                Securely upload your loan documents. Our system extracts data automatically while Presidio masks sensitive PII.
            </p>
            <ul class="portal-features">
                <li><span class="feat-rule"></span>AI document extraction & validation</li>
                <li><span class="feat-rule"></span>Presidio PII shielding</li>
                <li><span class="feat-rule"></span>Automated risk & eligibility check</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Go to Document Upload", key="nav_upload"):
            st.session_state.page = "Upload Documents"
            st.rerun()

    with r1c2:
        st.markdown("""
        <div class="portal-card">
            <span class="portal-tag">Customer Access</span>
            <div class="portal-title">Policy Chatbot</div>
            <p class="portal-desc">
                Have questions about your loan? Chat with our RAG-powered AI assistant for instant, policy-grounded answers.
            </p>
            <ul class="portal-features">
                <li><span class="feat-rule"></span>Conversational AI assistance</li>
                <li><span class="feat-rule"></span>Answers grounded in banking policy</li>
                <li><span class="feat-rule"></span>Live application status updates</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Go to Policy Chatbot", key="nav_chatbot"):
            st.session_state.page = "Chatbot"
            st.rerun()

    st.write("<br>", unsafe_allow_html=True)

    # ── Row 2: Application Forms & Officer Dashboard ──────────────
    r2c1, r2c2 = st.columns(2, gap="large")

    with r2c1:
        st.markdown("""
        <div class="portal-card">
            <span class="portal-tag">Resources</span>
            <div class="portal-title">Application Forms</div>
            <p class="portal-desc">
                Need to apply manually? Download standardized, blank PDF application forms for all our supported loan products.
            </p>
            <ul class="portal-features">
                <li><span class="feat-rule"></span>Personal Loan Form</li>
                <li><span class="feat-rule"></span>Home Loan Form</li>
                <li><span class="feat-rule"></span>Education Loan Form</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Get Application Forms", key="nav_forms"):
            st.session_state.page = "Application Forms"
            st.rerun()

    with r2c2:
        st.markdown("""
        <div class="portal-card">
            <span class="portal-tag">Internal System</span>
            <div class="portal-title">Officer Dashboard</div>
            <p class="portal-desc">
                Secure portal for loan officers to review AI-generated risk reports, escalate issues, and finalize decisions.
            </p>
            <ul class="portal-features">
                <li><span class="feat-rule"></span>AI risk scoring & escalation flags</li>
                <li><span class="feat-rule"></span>CIBIL & income gauge visualisations</li>
                <li><span class="feat-rule"></span>Role-based officer authentication</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Go to Officer Dashboard", key="nav_internal"):
            st.session_state.page = "Internal Dashboard"
            st.rerun()

    # ── Footer ────────────────────────────────────────────────────
    st.markdown("""
    <div class="home-footer">
        <div class="footer-left">
            All data is PII-masked and processed under banking compliance standards.
            &nbsp;&nbsp;&middot;&nbsp;&nbsp; Presidio Guardrails Active
        </div>
        <div class="footer-right">Powered by Groq &middot; LLaMA 3.3 &middot; ChromaDB</div>
    </div>
    """, unsafe_allow_html=True)