import streamlit as st
from utils.connection import get_owner_session


def create_user_warehouse(username: str) -> str:
    session = get_owner_session()
    wh_name = f"WH_{username.upper()}_XS"
    session.sql(
        f"CREATE WAREHOUSE IF NOT EXISTS {wh_name} "
        f"WAREHOUSE_SIZE = 'XSMALL' AUTO_SUSPEND = 60 AUTO_RESUME = TRUE "
        f"INITIALLY_SUSPENDED = TRUE"
    ).collect()
    return wh_name


def grant_product_access(requestor_role: str, schemas: list, warehouse_name: str):
    session = get_owner_session()
    session.sql(f"GRANT USAGE ON WAREHOUSE {warehouse_name} TO ROLE {requestor_role}").collect()
    for schema_path in schemas:
        parts = schema_path.split(".")
        if len(parts) == 2:
            db_name, schema_name = parts
        else:
            continue
        session.sql(f"GRANT USAGE ON DATABASE {db_name} TO ROLE {requestor_role}").collect()
        session.sql(f"GRANT USAGE ON SCHEMA {db_name}.{schema_name} TO ROLE {requestor_role}").collect()
        session.sql(f"GRANT SELECT ON ALL TABLES IN SCHEMA {db_name}.{schema_name} TO ROLE {requestor_role}").collect()
        session.sql(f"GRANT SELECT ON FUTURE TABLES IN SCHEMA {db_name}.{schema_name} TO ROLE {requestor_role}").collect()
        session.sql(f"GRANT SELECT ON ALL VIEWS IN SCHEMA {db_name}.{schema_name} TO ROLE {requestor_role}").collect()
        session.sql(f"GRANT SELECT ON FUTURE VIEWS IN SCHEMA {db_name}.{schema_name} TO ROLE {requestor_role}").collect()


def log_grant(request_id: int, product_id: int, granted_role: str, schemas: list, warehouse_name: str, granted_by: str):
    session = get_owner_session()
    schemas_str = ", ".join([f"'{s}'" for s in schemas])
    session.sql(
        f"INSERT INTO DATA_MARKETPLACE.APP.GRANTS_LOG "
        f"(REQUEST_ID, PRODUCT_ID, GRANTED_ROLE, GRANTED_SCHEMAS, WAREHOUSE_NAME, GRANTED_BY) "
        f"SELECT {request_id}, {product_id}, '{granted_role}', "
        f"ARRAY_CONSTRUCT({schemas_str}), '{warehouse_name}', '{granted_by}'"
    ).collect()
