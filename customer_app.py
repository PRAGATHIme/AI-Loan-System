# customer_app.py
# Run with: streamlit run customer_app.py --server.port 8501

import streamlit as st

st.set_page_config(
    page_title="Loan Assistant",
    page_icon="🏦",
    layout="centered"
)

try:
    from ui.customer_chatbot import run_customer_ui
    run_customer_ui()
except Exception as e:
    import traceback
    st.error("⚠️ An error occurred while loading the app.")
    st.code(traceback.format_exc())