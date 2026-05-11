import json
import streamlit as st
from utils.connection import get_connection, get_session, get_current_user, get_current_role

conn = get_connection()
session = get_session()
user = get_current_user()
role = get_current_role()


@st.dialog("Request access")
def request_dialog(product_id, product_name):
    st.write(f"You are requesting access to **{product_name}**.")
    st.write(f"Your role `{role}` will be granted SELECT on the included schemas.")
    email = st.text_input("Your email (for notifications)", key="request_email_input")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Confirm request", type="primary"):
            session.sql(
                f"INSERT INTO DATA_MARKETPLACE.APP.ACCESS_REQUESTS "
                f"(PRODUCT_ID, REQUESTOR_ROLE, REQUESTOR_USER, REQUESTOR_EMAIL) "
                f"VALUES ({product_id}, '{role}', '{user}', '{email}')"
            ).collect()
            st.success("Request submitted!")
            st.rerun()
    with col2:
        if st.button("Cancel"):
            st.rerun()


st.title(":material/storefront: Data catalog")

product_rows = session.sql(
    "SELECT ID, NAME, DESCRIPTION, SLA, OWNER_NAME, OWNER_EMAIL, SCHEMAS, STATUS "
    "FROM DATA_MARKETPLACE.APP.DATA_PRODUCTS WHERE STATUS = 'ACTIVE' ORDER BY CREATED_AT DESC"
).collect()

if not product_rows:
    st.info("No data products available yet.", icon=":material/info:")
else:
    for product in product_rows:
        with st.container(border=True):
            col1, col2 = st.columns([4, 1])
            with col1:
                st.subheader(product["NAME"])
                st.write(product["DESCRIPTION"])
                schemas = product["SCHEMAS"]
                if schemas:
                    if isinstance(schemas, str):
                        try:
                            schemas = json.loads(schemas)
                        except (json.JSONDecodeError, TypeError):
                            schemas = [schemas]
                    schema_str = ", ".join([f"`{s}`" for s in schemas])
                    st.caption(f":material/database: Schemas: {schema_str}")
                st.caption(f":material/person: Owner: {product['OWNER_NAME']}")
            with col2:
                sla = product["SLA"]
                if sla == "Gold":
                    st.badge("Gold", icon=":material/star:", color="orange")
                elif sla == "Silver":
                    st.badge("Silver", icon=":material/workspace_premium:", color="blue")
                else:
                    st.badge("Bronze", icon=":material/shield:", color="gray")

                if st.button("GET", key=f"get_{product['ID']}", type="primary", icon=":material/add_circle:"):
                    request_dialog(product["ID"], product["NAME"])

st.subheader(":material/history: My requests")

request_rows = session.sql(
    f"SELECT r.ID, p.NAME AS PRODUCT_NAME, r.STATUS, r.REQUESTED_AT, r.REJECTION_REASON "
    f"FROM DATA_MARKETPLACE.APP.ACCESS_REQUESTS r "
    f"JOIN DATA_MARKETPLACE.APP.DATA_PRODUCTS p ON r.PRODUCT_ID = p.ID "
    f"WHERE r.REQUESTOR_USER = '{user}' "
    f"ORDER BY r.REQUESTED_AT DESC"
).collect()

if not request_rows:
    st.caption("You have no access requests yet.")
else:
    for req in request_rows:
        with st.container(border=True):
            col1, col2 = st.columns([4, 1])
            with col1:
                st.write(f"**{req['PRODUCT_NAME']}**")
                st.caption(f"Requested: {req['REQUESTED_AT']}")
                if req["STATUS"] == "REJECTED" and req["REJECTION_REASON"]:
                    st.caption(f"Reason: {req['REJECTION_REASON']}")
            with col2:
                status = req["STATUS"]
                if status == "PENDING":
                    st.badge("Pending", icon=":material/schedule:", color="orange")
                elif status == "APPROVED":
                    st.badge("Approved", icon=":material/check_circle:", color="green")
                else:
                    st.badge("Rejected", icon=":material/cancel:", color="red")
