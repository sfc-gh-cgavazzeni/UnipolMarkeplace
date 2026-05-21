import json
import streamlit as st
import pandas as pd
from utils.connection import get_owner_session, get_current_user

session = get_owner_session()
user = get_current_user()

st.title(":material/inventory_2: Manage data products")

tab_create, tab_manage = st.tabs(["Create new product", "Manage existing"])

with tab_create:
    st.subheader("Create a new data product")

    name = st.text_input("Product name", placeholder="e.g., Customer Analytics")
    description = st.text_area("Description", placeholder="Describe what this data product contains and its purpose")
    sla = st.selectbox("SLA level", ["Gold", "Silver", "Bronze"])
    owner_name = st.text_input("Owner name", value=user)
    owner_email = st.text_input("Owner email", placeholder="owner@company.com")

    st.subheader("Select schemas to include")
    db_rows = session.sql("SHOW DATABASES").collect()
    db_names = [row["name"] for row in db_rows]
    selected_db = st.selectbox("Database", db_names, index=None, placeholder="Select a database")

    selected_schemas = []
    if selected_db:
        schema_rows = session.sql(f"SHOW SCHEMAS IN DATABASE {selected_db}").collect()
        schema_names = [row["name"] for row in schema_rows]
        schema_names = [s for s in schema_names if s not in ("INFORMATION_SCHEMA", "PUBLIC")]
        selected_schemas = st.multiselect(
            "Schemas",
            schema_names,
            help="Select one or more schemas to include in this data product"
        )

    st.subheader("Approval settings")
    dual_approval = st.checkbox(
        "Require dual approval (two authorizers must approve)",
        help="When enabled, access requests for this product require approval from two different authorizers before access is granted."
    )

    if st.button("Create data product", type="primary", icon=":material/add:"):
        if not name:
            st.error("Product name is required.")
        elif not selected_schemas:
            st.error("Select at least one schema.")
        else:
            existing = session.sql(
                f"SELECT COUNT(*) AS CNT FROM DATA_MARKETPLACE.APP.DATA_PRODUCTS "
                f"WHERE NAME = '{name}' AND STATUS = 'ACTIVE'"
            ).collect()
            if existing[0]["CNT"] > 0:
                st.error(f"A data product named '{name}' already exists.")
            else:
                full_schemas = [f"{selected_db}.{s}" for s in selected_schemas]
                schemas_sql = ", ".join([f"'{s}'" for s in full_schemas])
                session.sql(
                    f"INSERT INTO DATA_MARKETPLACE.APP.DATA_PRODUCTS "
                    f"(NAME, DESCRIPTION, SLA, OWNER_NAME, OWNER_EMAIL, SCHEMAS, CREATED_BY, REQUIRES_DUAL_APPROVAL) "
                    f"SELECT '{name}', '{description}', '{sla}', '{owner_name}', "
                    f"'{owner_email}', ARRAY_CONSTRUCT({schemas_sql}), '{user}', {dual_approval}"
                ).collect()
                st.success(f"Data product '{name}' created successfully!")
                st.rerun()

with tab_manage:
    st.subheader("Existing data products")
    product_rows = session.sql(
        "SELECT ID, NAME, DESCRIPTION, SLA, OWNER_NAME, SCHEMAS, STATUS, CREATED_AT "
        "FROM DATA_MARKETPLACE.APP.DATA_PRODUCTS ORDER BY CREATED_AT DESC"
    ).collect()

    if not product_rows:
        st.info("No data products created yet.")
    else:
        for product in product_rows:
            with st.container(border=True):
                col1, col2, col3 = st.columns([4, 1, 1])
                with col1:
                    st.write(f"**{product['NAME']}**")
                    desc = product["DESCRIPTION"]
                    st.caption(desc[:200] if desc else "")
                    schemas = product["SCHEMAS"]
                    if schemas:
                        if isinstance(schemas, str):
                            try:
                                schemas = json.loads(schemas)
                            except (json.JSONDecodeError, TypeError):
                                schemas = [schemas]
                        schema_list = [str(s) for s in schemas]
                        st.caption(f"Schemas: {', '.join(schema_list)}")
                with col2:
                    status = product["STATUS"]
                    if status == "ACTIVE":
                        st.badge("Active", icon=":material/check_circle:", color="green")
                    else:
                        st.badge("Inactive", icon=":material/pause_circle:", color="gray")
                with col3:
                    pid = product["ID"]
                    if product["STATUS"] == "ACTIVE":
                        if st.button("Deactivate", key=f"deactivate_{pid}"):
                            session.sql(
                                f"UPDATE DATA_MARKETPLACE.APP.DATA_PRODUCTS "
                                f"SET STATUS = 'INACTIVE' WHERE ID = {pid}"
                            ).collect()
                            st.rerun()
                    else:
                        if st.button("Activate", key=f"activate_{pid}"):
                            session.sql(
                                f"UPDATE DATA_MARKETPLACE.APP.DATA_PRODUCTS "
                                f"SET STATUS = 'ACTIVE' WHERE ID = {pid}"
                            ).collect()
                            st.rerun()
