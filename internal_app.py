# internal_app.py
# Run with: streamlit run internal_app.py --server.port 8502

import streamlit as st

st.set_page_config(
    page_title="Loan Officer Portal",
    page_icon="🔐",
    layout="wide"
)

try:
    # Called on EVERY page load/rerun — not just startup.
    # This ensures new customer submissions are always visible.
    from backend.state_manager import load_all_applications
    load_all_applications()

    from ui.internal_dashboard import run_internal_ui
    run_internal_ui()
except Exception as e:
    import traceback
    st.error("⚠️ An error occurred while loading the app.")
    st.code(traceback.format_exc())