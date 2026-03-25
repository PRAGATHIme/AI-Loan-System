"""
ui/chatbot.py  –  Dedicated Policy Chatbot & Live Status Tracker
"""

import streamlit as st
from rag.llm import chat_response
from rag.retriever import retrieve
from guardrails.presidio_guard import run_all_guardrails, mask_pii
from backend.state_manager import get_application_status

# ─────────────────────────────────────────────────────────────────
#  CSS INJECTION
# ─────────────────────────────────────────────────────────────────
CHAT_CSS = """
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

.chat-container {
    background: white; border-radius: 12px; padding: 2rem;
    border: 1px solid #e2e8f0; box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    margin-bottom: 1.5rem; min-height: 500px;
}

.chat-user {
    background: #152642; color: white;
    border-radius: 18px 18px 4px 18px; padding: 1rem 1.2rem; margin: 0.8rem 0;
    max-width: 80%; margin-left: auto; font-size: 0.95rem;
    box-shadow: 0 2px 5px rgba(21, 38, 66, 0.15);
}
.chat-bot {
    background: #f1f5f9; color: #1e293b;
    border-radius: 18px 18px 18px 4px; padding: 1rem 1.2rem; margin: 0.8rem 0;
    max-width: 80%; font-size: 0.95rem; border: 1px solid #e2e8f0;
}

.pii-badge {
    background: #eff6ff; border: 1px solid #bfdbfe; border-radius: 8px;
    padding: 0.8rem 1rem; color: #1d4ed8; font-size: 0.85rem;
    margin-bottom: 1rem; font-weight: 500;
}
.guardrail-block {
    background: #fff7ed; border: 1px solid #fed7aa; border-left: 4px solid #f97316;
    border-radius: 10px; padding: 1rem 1.2rem; margin: 0.5rem 0; font-size: 0.9rem;
}

.system-status {
    padding: 1rem 1.5rem; border-radius: 8px; margin-bottom: 1.5rem; font-size: 0.95rem; font-weight: 500;
}
.status-info { background-color: #f1f5f9; border: 1px solid #cbd5e1; color: #334155; }
.status-success { background-color: #f0fdf4; border: 1px solid #bbf7d0; color: #166534; }
.status-rejected { background-color: #fef2f2; border: 1px solid #fecaca; color: #991b1b; }

.stButton > button { border-radius: 8px !important; font-weight: 600 !important; }
</style>
"""

def run_chatbot_ui():
    st.markdown(CHAT_CSS, unsafe_allow_html=True)

    st.markdown("""
    <div class="portal-header">
        <h1>Loan Policy Assistant</h1>
        <p>Ask questions about your application, our policies, or general eligibility. Your queries are PII-protected.</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Verify Global Context & Live Status ──
    app_context = st.session_state.get("application", {})
    doc_status  = st.session_state.get("result", {}).get("documents", {})
    risk_level  = st.session_state.get("result", {}).get("risk", {}).get("level", "N/A") if isinstance(st.session_state.get("result", {}).get("risk"), dict) else "N/A"

    if not app_context:
        st.markdown("""
        <div class="system-status status-info">
            <strong>No active application found.</strong> You can ask general policy questions below, or upload documents to get personalized answers about your specific loan.
        </div>
        """, unsafe_allow_html=True)
        if st.button("Go to Document Upload", key="route_to_upload"):
            st.session_state.page = "Upload Documents"
            st.rerun()
    else:
        app_id = st.session_state.get('app_id', 'Unknown')
        # Fetch LIVE status directly from the backend to ensure officer updates reflect instantly
        live_status_data = get_application_status(app_id)
        current_status = live_status_data.get("status", "PENDING")
        
        status_class = "status-success" if current_status == "APPROVED" else "status-rejected" if current_status == "REJECTED" else "status-info"

        st.markdown(f"""
        <div class="system-status {status_class}">
            <strong>Application Context Loaded:</strong> Tracking ID {app_id} &nbsp;|&nbsp; <strong>Live Officer Decision:</strong> {current_status}
        </div>
        """, unsafe_allow_html=True)

    # ── Chat Interface ──
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = [{"role": "assistant", "content": "Hello. I am your AI Loan Assistant. How can I help you today?"}]

    for msg in st.session_state.chat_history:
        css_class = "chat-user" if msg["role"] == "user" else "chat-bot"
        label = "You" if msg["role"] == "user" else "Assistant"
        st.markdown(f'<div class="{css_class}"><strong>{label}:</strong> {msg["content"]}</div>', unsafe_allow_html=True)

    user_input = st.chat_input("Type your question... (e.g. 'What is the interest rate for a home loan?')")

    if user_input:
        masked_input, pii = mask_pii(user_input)

        if pii:
            st.markdown(f'<div class="pii-badge"><strong>Presidio:</strong> Sensitive data masked in your query: {", ".join(pii)}</div>', unsafe_allow_html=True)

        blocked, guard_msg = run_all_guardrails(masked_input, app_context)

        st.markdown(f'<div class="chat-user"><strong>You:</strong> {masked_input}</div>', unsafe_allow_html=True)
        st.session_state.chat_history.append({"role": "user", "content": masked_input})

        if blocked:
            st.markdown(f'<div class="guardrail-block"><strong>Guardrail Active:</strong> {guard_msg}</div>', unsafe_allow_html=True)
            st.session_state.chat_history.append({"role": "assistant", "content": guard_msg})
        else:
            with st.spinner("Analyzing bank policies..."):
                policy_docs = retrieve(masked_input, "policy")
                policy_text = "\n\n".join(policy_docs) if policy_docs else "No specific policy document found."

                rag_context = f"--- BANK POLICY DOCUMENTS ---\n{policy_text}\n"
                if app_context:
                    rag_context += f"""
                    --- CURRENT USER APPLICATION DATA ---
                    Loan Type     : {app_context.get('loan_type', 'N/A')}
                    Income        : {app_context.get('income', 'Not extracted')}
                    Credit Score  : {app_context.get('credit_score', 'Not extracted')}
                    Document Status: {doc_status.get('status', 'Unknown')}
                    AI Risk Level : {risk_level}
                    """

                bot_reply = chat_response(messages=st.session_state.chat_history, context=rag_context)

            st.markdown(f'<div class="chat-bot"><strong>Assistant:</strong> {bot_reply}</div>', unsafe_allow_html=True)
            st.session_state.chat_history.append({"role": "assistant", "content": bot_reply})

    st.markdown('</div>', unsafe_allow_html=True)