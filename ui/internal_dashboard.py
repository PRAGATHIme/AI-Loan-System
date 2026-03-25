"""
ui/internal_dashboard.py  –  Redesigned Internal Loan Officer Portal
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from backend.auth import login_officer, register_officer
from backend.state_manager import update_status, get_all_applications


# ─────────────────────────────────────────────────────────────────
#  CSS
# ─────────────────────────────────────────────────────────────────
INTERNAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=Source+Sans+3:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Source Sans 3', sans-serif; background-color: #f8fafc !important; }

/* Login card */
.login-card {
    max-width: 440px; margin: 3rem auto;
    background: white; border-radius: 16px;
    padding: 2.5rem; box-shadow: 0 8px 30px rgba(21, 38, 66, 0.15);
    border: 1px solid #e2e8f0;
}
.login-brand {
    text-align: center; margin-bottom: 2rem;
}
.login-brand h1 { font-family: 'Playfair Display', serif; font-size: 1.8rem; color: #152642; margin: 0; }
.login-brand p  { color: #64748b; font-size: 0.95rem; margin: 0.3rem 0 0; }

/* Dashboard header */
.dash-header {
    background: linear-gradient(135deg, #152642 0%, #1e355e 100%);
    color: white; padding: 2rem;
    border-radius: 16px; margin-bottom: 2rem;
    display: flex; justify-content: space-between; align-items: center;
    box-shadow: 0 8px 32px rgba(21, 38, 66, 0.2);
}
.dash-header h2 { font-family: 'Playfair Display', serif; margin: 0; font-size: 1.8rem; font-weight: 700;}
.dash-header p  { margin: 0.3rem 0 0; opacity: 0.85; font-size: 0.9rem; color: #cbd5e1; }

/* Metric cards */
.metric-card {
    background: white; border-radius: 12px;
    padding: 1.5rem;
    border: 1px solid #e2e8f0;
    border-top: 4px solid #152642;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    text-align: center;
}
.metric-label { font-size: 0.75rem; color: #64748b; text-transform: uppercase; letter-spacing: 0.08em; font-weight: 700;}
.metric-value { font-family: 'Playfair Display', serif; font-size: 2.2rem; font-weight: 700; color: #152642; margin: 0.2rem 0; }

/* Application card header */
.app-card-badge {
    display: inline-flex; align-items: center; gap: 0.4rem;
    padding: 0.2rem 0.7rem; border-radius: 12px;
    font-size: 0.75rem; font-weight: 600;
}

/* Risk pill */
.risk-pill {
    display: inline-flex; align-items: center; gap: 0.4rem;
    padding: 0.3rem 0.85rem; border-radius: 20px;
    font-size: 0.8rem; font-weight: 600;
}
.risk-LOW    { background: #d1fae5; color: #065f46; border: 1px solid #10b981; }
.risk-MEDIUM { background: #fef3c7; color: #92400e; border: 1px solid #f59e0b; }
.risk-HIGH   { background: #fee2e2; color: #991b1b; border: 1px solid #ef4444; }
.risk-UNKNOWN { background: #f1f5f9; color: #475569; }

/* Flag chip */
.flag-chip {
    display: inline-block;
    background: #fef2f2; color: #b91c1c;
    border: 1px solid #fecaca;
    border-radius: 6px; padding: 0.2rem 0.6rem;
    font-size: 0.75rem; font-weight: 500; margin: 0.15rem;
}

/* PII shield */
.pii-shield {
    background: #eff6ff; border: 1px solid #bfdbfe;
    border-radius: 8px; padding: 0.8rem 1rem;
    color: #1d4ed8; font-size: 0.85rem;
    display: inline-flex; align-items: center; gap: 0.5rem;
}

/* Section heading */
.section-head {
    font-size: 0.85rem; font-weight: 700;
    color: #152642; text-transform: uppercase;
    letter-spacing: 0.1em; margin: 1.5rem 0 0.8rem;
    border-bottom: 2px solid #152642; padding-bottom: 0.4rem;
}

/* Officer action buttons */
.stButton > button {
    border-radius: 8px !important; font-weight: 700 !important;
    font-family: 'Source Sans 3', sans-serif !important;
    letter-spacing: 0.05em !important;
}
.stButton > button[kind="primary"] {
    background: #152642 !important;
    color: white !important;
    border: none !important;
    transition: all 0.2s ease !important;
}
.stButton > button[kind="primary"]:hover {
    background: #1e355e !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 12px rgba(21, 38, 66, 0.2) !important;
}

/* Fix expander styling to match theme */
div[data-testid="stExpander"] {
    background: white;
    border-radius: 10px;
    border: 1px solid #e2e8f0;
    box-shadow: 0 1px 3px rgba(0,0,0,0.02);
}
</style>
"""


# ─────────────────────────────────────────────────────────────────
#  AUTH
# ─────────────────────────────────────────────────────────────────
def show_login():
    st.markdown(INTERNAL_CSS, unsafe_allow_html=True)

    st.markdown("""
    <div style="background:linear-gradient(135deg,#152642,#1e355e);
                padding:4rem 1rem 3rem;text-align:center;margin-bottom:0;border-radius:16px;box-shadow:0 8px 32px rgba(21,38,66,0.2);">
        <h1 style="color:white;font-size:2.5rem;margin:0;font-family:'Playfair Display',serif;">Loan Officer Portal</h1>
        <p style="color:rgba(255,255,255,0.7);margin:.5rem 0 0;font-size:1.1rem;">
            Authorised personnel only &middot; Internal Banking System
        </p>
    </div>
    <br>
    """, unsafe_allow_html=True)

    col = st.columns([1, 2, 1])[1]
    with col:
        tab_login, tab_register = st.tabs(["Sign In", "Register"])

        with tab_login:
            st.text_input("Username", key="login_user", placeholder="your.username")
            st.text_input("Password", type="password", key="login_pass", placeholder="••••••••")

            if st.button("Sign In", type="primary", key="btn_login", use_container_width=True):
                u = st.session_state.login_user
                p = st.session_state.login_pass
                if not u or not p:
                    st.error("Please enter username and password.")
                else:
                    result = login_officer(u, p)
                    if result["success"]:
                        st.session_state.authenticated = True
                        st.session_state.officer       = result["officer"]
                        st.rerun()
                    else:
                        st.error(f"❌ {result['error']}")

        with tab_register:
            st.caption("For authorised bank officers only.")
            st.text_input("Full Name",        key="reg_name",    placeholder="Priya Sharma")
            st.text_input("Email",            key="reg_email",   placeholder="officer@bank.com")
            st.text_input("Username",         key="reg_user",    placeholder="priya.sharma")
            st.text_input("Password",         type="password",   key="reg_pass",    placeholder="Min 6 characters")
            st.text_input("Confirm Password", type="password",   key="reg_confirm", placeholder="Repeat password")

            if st.button("Create Account", type="primary", key="btn_register", use_container_width=True):
                fields = [st.session_state.reg_name, st.session_state.reg_email,
                          st.session_state.reg_user, st.session_state.reg_pass,
                          st.session_state.reg_confirm]
                if not all(fields):
                    st.error("All fields required.")
                elif st.session_state.reg_pass != st.session_state.reg_confirm:
                    st.error("Passwords do not match.")
                elif len(st.session_state.reg_pass) < 6:
                    st.error("Password must be ≥ 6 characters.")
                else:
                    r = register_officer(st.session_state.reg_user, st.session_state.reg_email,
                                         st.session_state.reg_pass, st.session_state.reg_name)
                    if r["success"]:
                        st.success("✅ Account created! You can now sign in.")
                    else:
                        st.error(f"❌ {r['error']}")


# ─────────────────────────────────────────────────────────────────
#  CHARTS
# ─────────────────────────────────────────────────────────────────
def render_risk_gauge(risk_level: str, app_id: str = ""):
    risk_map  = {"LOW": 15, "MEDIUM": 50, "HIGH": 85, "UNKNOWN": 50}
    color_map = {"LOW": "#10b981", "MEDIUM": "#f59e0b", "HIGH": "#ef4444", "UNKNOWN": "#94a3b8"}
    value     = risk_map.get(risk_level, 50)
    color     = color_map.get(risk_level, "#94a3b8")

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={"text": f"<b>Risk</b><br>{risk_level}", "font": {"size": 13, "color": "#152642"}},
        number={"suffix": "/100", "font": {"size": 18, "color": color}},
        gauge={
            "axis": {"range": [0, 100], "showticklabels": False, "ticks": ""},
            "bar":  {"color": color, "thickness": 0.3},
            "bgcolor": "white",
            "borderwidth": 0,
            "steps": [
                {"range": [0,   33], "color": "#d1fae5"},
                {"range": [33,  66], "color": "#fef3c7"},
                {"range": [66, 100], "color": "#fee2e2"},
            ],
            "threshold": {"line": {"color": color, "width": 3}, "thickness": 0.75, "value": value},
        }
    ))
    fig.update_layout(height=200, margin=dict(t=50, b=10, l=10, r=10),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True, key=f"risk_gauge_{app_id}_{risk_level}")


def render_credit_gauge(score: int, app_id: str = ""):
    if score >= 750:
        color, label = "#10b981", "Excellent"
    elif score >= 700:
        color, label = "#3b82f6", "Good"
    elif score >= 650:
        color, label = "#f59e0b", "Fair"
    else:
        color, label = "#ef4444", "Poor"

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        title={"text": f"<b>CIBIL Score</b><br>{label}", "font": {"size": 13, "color": "#152642"}},
        number={"font": {"size": 20, "color": color}},
        gauge={
            "axis": {"range": [300, 900], "tickfont": {"size": 9}},
            "bar":  {"color": color, "thickness": 0.3},
            "bgcolor": "white",
            "borderwidth": 0,
            "steps": [
                {"range": [300, 580], "color": "#fee2e2"},
                {"range": [580, 650], "color": "#fef3c7"},
                {"range": [650, 700], "color": "#fef9c3"},
                {"range": [700, 750], "color": "#d1fae5"},
                {"range": [750, 900], "color": "#a7f3d0"},
            ],
        }
    ))
    fig.update_layout(height=200, margin=dict(t=50, b=10, l=10, r=10),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True, key=f"credit_gauge_{app_id}_{score}")


# ─────────────────────────────────────────────────────────────────
#  APPLICATION REPORT
# ─────────────────────────────────────────────────────────────────
def render_application_report(app_id: str, data: dict):
    application  = data.get("application", {})
    doc_status   = data.get("documents",   {})
    risk_raw     = data.get("risk",        {})
    policy       = data.get("policy_analysis", "N/A")
    status       = data.get("status",      "PENDING")
    officer_sess = st.session_state.officer

    # Normalise risk (old code returned string, new returns dict)
    if isinstance(risk_raw, dict):
        risk_level = risk_raw.get("level", "N/A")
        risk_flags = risk_raw.get("flags", [])
        risk_rsns  = risk_raw.get("reasons", [])
        escalate   = risk_raw.get("escalate", False)
        policy_ref = risk_raw.get("policy_ref", "N/A")
    else:
        risk_level = str(risk_raw)
        risk_flags = []
        risk_rsns  = []
        escalate   = False
        policy_ref = "N/A"

    income       = application.get("income",                0) or 0
    credit_score = application.get("credit_score",          0) or 0
    age          = application.get("age",                   0) or 0
    loan_type    = (application.get("loan_type") or "N/A").capitalize()
    employer     = application.get("employer",              "N/A")
    loan_amt     = application.get("loan_amount_requested", 0) or 0
    name         = application.get("applicant_name",        "N/A")

    # PII mask notice
    if data.get("pii_masked"):
        st.markdown(f'<div class="pii-shield">🔒 Presidio PII masking applied before processing</div>',
                    unsafe_allow_html=True)
        st.write("")

    # Escalation banner
    if escalate:
        st.error("🚨 **ESCALATION REQUIRED** — Manual officer review is mandatory for this application.")

    # Conflict banner
    conflicts = doc_status.get("conflicts", [])
    if conflicts:
        for c in conflicts:
            st.error(f"⚠️ **Document Conflict:** {c['message']}")

    # Top row: details + gauges
    col1, col2, col3 = st.columns([1.5, 1, 1])

    with col1:
        st.markdown('<div class="section-head">👤 Applicant Details</div>', unsafe_allow_html=True)
        rows = {
            "Name":           name,
            "Loan Type":      loan_type,
            "Income":         f"₹{income:,}"    if income       else "⚠️ Not extracted",
            "Credit Score":   credit_score       if credit_score else "⚠️ Not extracted",
            "Age":            f"{age} yrs"       if age          else "N/A",
            "Employer":       employer,
            "Loan Requested": f"₹{loan_amt:,}"  if loan_amt     else "Not specified",
            "Submitted":      data.get("submitted_at", "N/A"),
            "Policy Ref":     policy_ref,
        }
        for label, val in rows.items():
            st.markdown(f"**{label}:** {val}")

        # Risk badge
        icons = {"LOW": "🟢", "MEDIUM": "🟡", "HIGH": "🔴", "UNKNOWN": "⚪"}
        st.markdown(
            f'<span class="risk-pill risk-{risk_level}">'
            f'{icons.get(risk_level,"⚪")} {risk_level} RISK'
            f'</span>',
            unsafe_allow_html=True
        )

    with col2:
        render_risk_gauge(risk_level, app_id)

    with col3:
        if isinstance(credit_score, (int, float)) and credit_score > 0:
            render_credit_gauge(credit_score, app_id)
        else:
            st.info("No CIBIL score extracted")

    # Risk flags
    if risk_flags:
        st.markdown('<div class="section-head">🚩 Risk Flags</div>', unsafe_allow_html=True)
        flag_html = " ".join(f'<span class="flag-chip">{f}</span>' for f in risk_flags)
        st.markdown(flag_html, unsafe_allow_html=True)
        for r in risk_rsns:
            st.markdown(f"<small>→ {r}</small>", unsafe_allow_html=True)

    st.divider()

    # Documents
    st.markdown('<div class="section-head">📎 Documents</div>', unsafe_allow_html=True)
    doc_map = {
        "application_form": "Application Form",
        "salary_slip":      "Salary Slip",
        "employment_proof": "Employment Proof",
        "cibil_report":     "CIBIL Report",
    }
    dcols = st.columns(4)
    for col, (key, label) in zip(dcols, doc_map.items()):
        submitted = application.get("documents", {}).get(key, False)
        with col:
            if submitted:
                st.success(f"✅ {label}")
            else:
                st.error(f"❌ {label}")

    missing = doc_status.get("missing_documents", [])
    if missing:
        st.warning(f"⚠️ Missing: {', '.join(missing)}")

    st.divider()

    # Policy analysis
    st.markdown('<div class="section-head">🤖 AI Policy Analysis</div>', unsafe_allow_html=True)
    st.info(policy)

    st.divider()

    # Officer decision
    st.markdown('<div class="section-head">🏦 Officer Decision</div>', unsafe_allow_html=True)

    if status == "PENDING":
        reason = st.text_area(
            "Rejection reason *(required only if rejecting)*",
            key=f"reason_{app_id}",
            placeholder="State clear reason referencing policy...",
            height=80,
        )
        b1, b2, _ = st.columns([1, 1, 5])
        with b1:
            if st.button("APPROVE", key=f"approve_{app_id}", type="primary"):
                update_status(app_id, "APPROVED", decided_by=officer_sess["username"])
                st.success("✅ Approved. Customer portal updated.")
                st.rerun()
        with b2:
            if st.button("REJECT", key=f"reject_{app_id}"):
                if not (reason or "").strip():
                    st.error("Please provide a rejection reason.")
                else:
                    update_status(app_id, "REJECTED", reason.strip(), decided_by=officer_sess["username"])
                    st.error("❌ Rejected. Customer portal updated.")
                    st.rerun()

    elif status == "APPROVED":
        st.success(f"✅ APPROVED by **{data.get('decided_by','officer')}** on {data.get('decided_at','')}")
        if st.button("Undo Decision", key=f"undo_{app_id}"):
            update_status(app_id, "PENDING", decided_by=officer_sess["username"])
            st.rerun()

    elif status == "REJECTED":
        st.error(f"❌ REJECTED by **{data.get('decided_by','officer')}**")
        if data.get("rejection_reason"):
            st.warning(f"**Reason:** {data['rejection_reason']}")
        if st.button("Undo Decision", key=f"undo_{app_id}"):
            update_status(app_id, "PENDING", decided_by=officer_sess["username"])
            st.rerun()


# ─────────────────────────────────────────────────────────────────
#  ANALYTICS TAB
# ─────────────────────────────────────────────────────────────────
def render_analytics(applications: dict):
    st.markdown('<div class="section-head">Portfolio Analytics</div>', unsafe_allow_html=True)

    if not applications:
        st.info("No data to visualise yet.")
        return

    statuses = [d.get("status","PENDING") for d in applications.values()]
    risks    = []
    for d in applications.values():
        r = d.get("risk", {})
        risks.append(r.get("level","MEDIUM") if isinstance(r, dict) else str(r))

    c1, c2 = st.columns(2)

    with c1:
        counts = {"PENDING": statuses.count("PENDING"),
                  "APPROVED": statuses.count("APPROVED"),
                  "REJECTED": statuses.count("REJECTED")}
        fig = go.Figure(go.Pie(
            labels=list(counts.keys()),
            values=list(counts.values()),
            marker_colors=["#f59e0b", "#10b981", "#ef4444"],
            hole=0.55,
            textfont_size=12,
        ))
        fig.update_layout(title="Application Status Distribution",
                          height=280, margin=dict(t=40,b=0,l=0,r=0),
                          paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True, key="analytics_status_pie")

    with c2:
        rcounts = {"LOW": risks.count("LOW"), "MEDIUM": risks.count("MEDIUM"), "HIGH": risks.count("HIGH")}
        fig2 = go.Figure(go.Bar(
            x=list(rcounts.keys()),
            y=list(rcounts.values()),
            marker_color=["#10b981", "#f59e0b", "#ef4444"],
            text=list(rcounts.values()),
            textposition="outside",
        ))
        fig2.update_layout(title="Risk Level Distribution",
                           height=280, margin=dict(t=40,b=0,l=0,r=0),
                           paper_bgcolor="rgba(0,0,0,0)",
                           yaxis_showgrid=False, xaxis_showgrid=False)
        st.plotly_chart(fig2, use_container_width=True, key="analytics_risk_bar")


# ─────────────────────────────────────────────────────────────────
#  MAIN DASHBOARD
# ─────────────────────────────────────────────────────────────────
def show_dashboard():
    st.markdown(INTERNAL_CSS, unsafe_allow_html=True)

    officer = st.session_state.officer
    name    = officer.get("full_name") or officer.get("username")

    # Header
    col_h, col_out = st.columns([5, 1])
    with col_h:
        st.markdown(f"""
        <div class="dash-header">
            <div>
                <h2>Loan Officer Dashboard</h2>
                <p>Logged in as <strong>{name}</strong> &middot; {officer.get('email','')}</p>
            </div>
            <div style="text-align:right;">
                <div style="font-size:0.8rem;opacity:0.8;font-weight:600;">AI-Assisted &middot; Compliance Mode</div>
                <div style="font-size:0.75rem;opacity:0.7;">Presidio Guardrails Active 🔒</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    with col_out:
        st.write("")
        st.write("")
        if st.button("Logout", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.officer       = None
            st.rerun()

    applications = get_all_applications()

    # Metrics
    total     = len(applications)
    pending   = sum(1 for d in applications.values() if d.get("status") == "PENDING")
    approved  = sum(1 for d in applications.values() if d.get("status") == "APPROVED")
    rejected  = sum(1 for d in applications.values() if d.get("status") == "REJECTED")
    high_risk = sum(1 for d in applications.values()
                    if (d.get("risk",{}).get("level") if isinstance(d.get("risk"),dict) else d.get("risk")) == "HIGH")

    m1, m2, m3, m4, m5, m6 = st.columns(6)
    m1.markdown(f'<div class="metric-card"><div class="metric-label">Total</div><div class="metric-value">{total}</div></div>', unsafe_allow_html=True)
    m2.markdown(f'<div class="metric-card"><div class="metric-label">Pending</div><div class="metric-value">{pending}</div></div>', unsafe_allow_html=True)
    m3.markdown(f'<div class="metric-card"><div class="metric-label">Approved</div><div class="metric-value">{approved}</div></div>', unsafe_allow_html=True)
    m4.markdown(f'<div class="metric-card"><div class="metric-label">Rejected</div><div class="metric-value">{rejected}</div></div>', unsafe_allow_html=True)
    m5.markdown(f'<div class="metric-card"><div class="metric-label">High Risk</div><div class="metric-value">{high_risk}</div></div>', unsafe_allow_html=True)
    with m6:
        st.write("")
        st.write("")
        if st.button("Refresh Data", use_container_width=True):
            st.rerun()

    st.write("<br>", unsafe_allow_html=True)

    # Tabs
    tab_apps, tab_analytics = st.tabs(["📋 Applications List", "📊 Portfolio Analytics"])

    with tab_analytics:
        render_analytics(applications)

    with tab_apps:
        if not applications:
            st.info("📭 No applications yet.")
            return

        # Inline Filters (Ensures it works even when Sidebar is hidden by global CSS)
        st.markdown('<div class="section-head">Filter Applications</div>', unsafe_allow_html=True)
        fc1, fc2, fc3, fc4 = st.columns(4)
        with fc1:
            filter_status   = st.selectbox("Status",     ["All", "PENDING", "APPROVED", "REJECTED"])
        with fc2:
            filter_loan     = st.selectbox("Loan Type",  ["All", "personal", "home", "education"])
        with fc3:
            filter_risk     = st.selectbox("Risk Level", ["All", "LOW", "MEDIUM", "HIGH"])
        with fc4:
            st.write("")
            st.write("")
            filter_escalate = st.checkbox("🚨 Escalation Only")

        st.divider()

        filtered = {}
        for app_id, data in applications.items():
            app    = data.get("application", {})
            risk_r = data.get("risk", {})
            rl     = risk_r.get("level","") if isinstance(risk_r,dict) else str(risk_r)
            esc    = risk_r.get("escalate",False) if isinstance(risk_r,dict) else False

            if filter_status   != "All" and data.get("status") != filter_status:   continue
            if filter_loan     != "All" and app.get("loan_type") != filter_loan:   continue
            if filter_risk     != "All" and rl != filter_risk:                     continue
            if filter_escalate and not esc:                                        continue
            filtered[app_id] = data

        if not filtered:
            st.warning("No applications match the current filters.")
            return

        st.caption(f"Showing **{len(filtered)}** of {total} applications")

        for app_id, data in filtered.items():
            app   = data.get("application", {})
            s     = data.get("status", "PENDING")
            risk_r = data.get("risk", {})
            rl    = risk_r.get("level","") if isinstance(risk_r,dict) else str(risk_r)
            esc   = risk_r.get("escalate",False) if isinstance(risk_r,dict) else False
            income = app.get("income", 0) or 0
            score  = app.get("credit_score", 0) or 0

            badge_icon = {"APPROVED":"✅","REJECTED":"❌","PENDING":"⏳"}.get(s,"")
            risk_icon  = {"LOW":"🟢","MEDIUM":"🟡","HIGH":"🔴"}.get(rl,"⚪")
            esc_tag    = " 🚨 ESCALATE" if esc else ""

            # Dynamic Expander Header
            header_str = (f"{badge_icon} **{app_id[:10]}...** |  "
                          f"{app.get('loan_type','').upper()}  |  "
                          f"₹{income:,}  |  "
                          f"Score: {score or 'N/A'}  |  "
                          f"{risk_icon} {rl}{esc_tag}  |  {s}")

            with st.expander(header_str, expanded=(s == "PENDING" and esc)):
                render_application_report(app_id, data)


# ─────────────────────────────────────────────────────────────────
#  ENTRY
# ─────────────────────────────────────────────────────────────────
def run_internal_ui():
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False
        st.session_state.officer       = None

    if st.session_state.authenticated:
        show_dashboard()
    else:
        show_login()