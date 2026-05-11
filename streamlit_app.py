import streamlit as st
from utils.connection import get_current_user, get_current_role, detect_persona, PERSONA_LABELS

st.set_page_config(
    page_title="Data Marketplace",
    page_icon=":material/storefront:",
    layout="wide",
)

user = get_current_user()
role = get_current_role()

detected_persona = detect_persona(role)

with st.sidebar:
    st.markdown(f"**:material/person: {user}**")
    st.caption(f"Active role: `{role}`")

    persona = st.selectbox(
        "View as",
        options=["business_user", "data_steward", "authorizer"],
        format_func=lambda x: PERSONA_LABELS[x],
        index=["business_user", "data_steward", "authorizer"].index(detected_persona),
        key="persona_selector",
    )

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
