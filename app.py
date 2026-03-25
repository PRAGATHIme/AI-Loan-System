"""
app.py  –  Main Entry Point and Router for the Loan AI System
"""

import streamlit as st

st.set_page_config(
    page_title="Loan Intelligence Platform",
    page_icon="🏦",
    layout="wide"
)

# Shared global CSS — enforces #152642 navy theme and removes sidebars
GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Source+Sans+3:wght@300;400;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Source Sans 3', sans-serif !important;
}

/* Hide sidebar universally for a clean web-app UI */
section[data-testid="stSidebar"] { display: none !important; }
[data-testid="collapsedControl"]  { display: none !important; }

/* Global Navy Button Styling for 'Back' buttons and generics */
div[data-testid="stButton"] > button {
    background-color: #152642 !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.05em !important;
    padding: 0.5rem 1.2rem !important;
    transition: all 0.2s ease !important;
}

div[data-testid="stButton"] > button:hover {
    background-color: #1e355e !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 12px rgba(21, 38, 66, 0.2) !important;
}
</style>
"""
st.markdown(GLOBAL_CSS, unsafe_allow_html=True)

# ── Initialise page state ─────────────────────────────────────────
if "page" not in st.session_state:
    st.session_state.page = "Home"

# ── Router ────────────────────────────────────────────────────────
if st.session_state.page == "Home":
    from ui.home_page import run_home_ui
    run_home_ui()

elif st.session_state.page == "Upload Documents":
    # Back button to return to the main dashboard
    if st.button("← Back to Home", key="back_from_upload"):
        st.session_state.page = "Home"
        st.rerun()
        
    # Import inside the route to prevent circular dependencies/slow loading
    from ui.upload_documents import run_upload_ui
    run_upload_ui()

elif st.session_state.page == "Chatbot":
    if st.button("← Back to Home", key="back_from_chatbot"):
        st.session_state.page = "Home"
        st.rerun()
        
    from ui.chatbot import run_chatbot_ui
    run_chatbot_ui()

elif st.session_state.page == "Application Forms":
    if st.button("← Back to Home", key="back_from_forms"):
        st.session_state.page = "Home"
        st.rerun()
        
    from ui.application_forms import run_forms_ui
    run_forms_ui()

elif st.session_state.page == "Internal Dashboard":
    if st.button("← Back to Home", key="back_from_internal"):
        st.session_state.page = "Home"
        st.rerun()
        
    from ui.internal_dashboard import run_internal_ui
    run_internal_ui()