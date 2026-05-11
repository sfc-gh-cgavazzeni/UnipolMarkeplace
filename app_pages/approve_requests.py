import json
import streamlit as st
from utils.connection import get_connection, get_session, get_current_user
from utils.grants import create_user_warehouse, grant_product_access, log_grant
from utils.notifications import send_approval_notification

conn = get_connection()
session = get_session()
user = get_current_user()


@st.dialog("Reject request")
def reject_dialog(request_id, requestor_email, product_name):
    st.write(f"Rejecting access to **{product_name}**")
    reason = st.text_area("Rejection reason", key="rejection_reason_input")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Confirm rejection", type="primary"):
            session.sql(
                f"UPDATE DATA_MARKETPLACE.APP.ACCESS_REQUESTS "
                f"SET STATUS = 'REJECTED', RESOLVED_AT = CURRENT_TIMESTAMP(), "
                f"RESOLVED_BY = '{user}', REJECTION_REASON = '{reason}' "
                f"WHERE ID = {request_id}"
            ).collect()
            if requestor_email:
                send_approval_notification(requestor_email, product_name, "REJECTED", reason)
            st.success("Request rejected.")
            st.rerun()
    with col2:
        if st.button("Cancel"):
            st.rerun()


st.title(":material/approval: Approve requests")

pending_rows = session.sql(
    "SELECT r.ID, r.PRODUCT_ID, r.REQUESTOR_ROLE, r.REQUESTOR_USER, r.REQUESTOR_EMAIL, "
    "r.REQUESTED_AT, p.NAME AS PRODUCT_NAME, p.DESCRIPTION, p.SCHEMAS, p.SLA, p.OWNER_NAME "
    "FROM DATA_MARKETPLACE.APP.ACCESS_REQUESTS r "
    "JOIN DATA_MARKETPLACE.APP.DATA_PRODUCTS p ON r.PRODUCT_ID = p.ID "
    "WHERE r.STATUS = 'PENDING' "
    "ORDER BY r.REQUESTED_AT ASC"
).collect()

if not pending_rows:
    st.info("No pending requests.", icon=":material/check_circle:")
else:
    st.caption(f"{len(pending_rows)} pending request(s)")
    for req in pending_rows:
        with st.container(border=True):
            col1, col2 = st.columns([4, 2])
            with col1:
                st.subheader(req["PRODUCT_NAME"])
                st.write(f"**Requestor:** {req['REQUESTOR_USER']} (role: `{req['REQUESTOR_ROLE']}`)")
                st.caption(f"Requested: {req['REQUESTED_AT']}")
                st.caption(f"SLA: {req['SLA']} | Owner: {req['OWNER_NAME']}")
                schemas = req["SCHEMAS"]
                if schemas:
                    if isinstance(schemas, str):
                        try:
                            schemas = json.loads(schemas)
                        except (json.JSONDecodeError, TypeError):
                            schemas = [schemas]
                    st.caption(f"Schemas: {', '.join([str(s) for s in schemas])}")
            with col2:
                if st.button("Approve", key=f"approve_{req['ID']}", type="primary", icon=":material/check:"):
                    with st.spinner("Provisioning access..."):
                        requestor_user = req["REQUESTOR_USER"]
                        requestor_role = req["REQUESTOR_ROLE"]
                        raw_schemas = req["SCHEMAS"] if req["SCHEMAS"] else []
                        if isinstance(raw_schemas, str):
                            try:
                                raw_schemas = json.loads(raw_schemas)
                            except (json.JSONDecodeError, TypeError):
                                raw_schemas = [raw_schemas]
                        schemas = list(raw_schemas)
                        product_id = req["PRODUCT_ID"]
                        request_id = req["ID"]

                        wh_name = create_user_warehouse(requestor_user)
                        grant_product_access(requestor_role, schemas, wh_name)

                        session.sql(
                            f"UPDATE DATA_MARKETPLACE.APP.ACCESS_REQUESTS "
                            f"SET STATUS = 'APPROVED', RESOLVED_AT = CURRENT_TIMESTAMP(), "
                            f"RESOLVED_BY = '{user}' "
                            f"WHERE ID = {request_id}"
                        ).collect()

                        log_grant(request_id, product_id, requestor_role, schemas, wh_name, user)

                        if req["REQUESTOR_EMAIL"]:
                            send_approval_notification(
                                req["REQUESTOR_EMAIL"], req["PRODUCT_NAME"], "APPROVED"
                            )

                    st.success(f"Access granted to {requestor_user}. Warehouse: {wh_name}")
                    st.rerun()

                if st.button("Reject", key=f"reject_{req['ID']}", icon=":material/close:"):
                    reject_dialog(req["ID"], req["REQUESTOR_EMAIL"], req["PRODUCT_NAME"])

st.subheader(":material/history: Recent decisions")

history_rows = session.sql(
    "SELECT r.ID, p.NAME AS PRODUCT_NAME, r.REQUESTOR_USER, r.STATUS, "
    "r.RESOLVED_AT, r.RESOLVED_BY "
    "FROM DATA_MARKETPLACE.APP.ACCESS_REQUESTS r "
    "JOIN DATA_MARKETPLACE.APP.DATA_PRODUCTS p ON r.PRODUCT_ID = p.ID "
    "WHERE r.STATUS IN ('APPROVED', 'REJECTED') "
    "ORDER BY r.RESOLVED_AT DESC LIMIT 20"
).collect()

if history_rows:
    import pandas as pd
    history_df = pd.DataFrame(history_rows)
    st.dataframe(
        history_df,
        column_config={
            "STATUS": st.column_config.TextColumn("Status"),
            "PRODUCT_NAME": st.column_config.TextColumn("Product"),
            "REQUESTOR_USER": st.column_config.TextColumn("Requestor"),
            "RESOLVED_AT": st.column_config.DatetimeColumn("Resolved at"),
            "RESOLVED_BY": st.column_config.TextColumn("Resolved by"),
        },
        hide_index=True,
        use_container_width=True,
    )
