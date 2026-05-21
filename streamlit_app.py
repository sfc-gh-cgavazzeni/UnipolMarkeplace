import streamlit as st
from utils.connection import get_caller_connection, get_current_user, get_current_role, detect_persona, PERSONA_LABELS

st.set_page_config(
    page_title="Data Marketplace",
    page_icon=":material/storefront:",
    layout="wide",
)

_ = get_caller_connection()

user = get_current_user()
role = get_current_role()
persona = detect_persona(role)

with st.sidebar:
    st.markdown(f"**:material/person: {user}**")
    st.caption(f"Role: `{role}`")
    st.badge(PERSONA_LABELS[persona], icon=":material/badge:", color="blue")

pages = []

if persona == "business_user":
    pages = [
        st.Page("app_pages/browse_catalog.py", title="Browse catalog", icon=":material/search:"),
    ]
elif persona == "data_steward":
    pages = [
        st.Page("app_pages/browse_catalog.py", title="Browse catalog", icon=":material/search:"),
        st.Page("app_pages/manage_products.py", title="Manage products", icon=":material/inventory_2:"),
    ]
elif persona == "authorizer":
    pages = [
        st.Page("app_pages/browse_catalog.py", title="Browse catalog", icon=":material/search:"),
        st.Page("app_pages/approve_requests.py", title="Approve requests", icon=":material/approval:"),
    ]

page = st.navigation(pages)
page.run()
