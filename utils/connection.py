import streamlit as st


def get_connection():
    return st.connection("snowflake")


def get_session():
    return get_connection().session()


@st.cache_data(ttl=60)
def get_current_user():
    conn = get_connection()
    result = conn.query("SELECT CURRENT_USER() AS USERNAME")
    return result.iloc[0]["USERNAME"]


@st.cache_data(ttl=60)
def get_current_role():
    conn = get_connection()
    result = conn.query("SELECT CURRENT_ROLE() AS ROLENAME")
    return result.iloc[0]["ROLENAME"]


@st.cache_data(ttl=60)
def get_user_marketplace_roles(_user: str):
    conn = get_connection()
    result = conn.query(
        f"SELECT ROLE FROM (SELECT gr.ROLE "
        f"FROM SNOWFLAKE.ACCOUNT_USAGE.GRANTS_TO_USERS gr "
        f"WHERE gr.GRANTEE_NAME = '{_user}' "
        f"AND gr.ROLE IN ('MARKETPLACE_BUSINESS_USER','MARKETPLACE_DATA_STEWARD','MARKETPLACE_AUTHORIZER') "
        f"AND gr.DELETED_ON IS NULL) "
        f"UNION "
        f"SELECT 'MARKETPLACE_BUSINESS_USER' AS ROLE "
        f"FROM (SELECT 1) WHERE EXISTS ("
        f"SELECT 1 FROM SNOWFLAKE.ACCOUNT_USAGE.GRANTS_TO_ROLES "
        f"WHERE GRANTEE_NAME = (SELECT CURRENT_ROLE()) "
        f"AND NAME IN ('MARKETPLACE_BUSINESS_USER','MARKETPLACE_DATA_STEWARD','MARKETPLACE_AUTHORIZER'))"
    )
    roles = result["ROLE"].tolist() if not result.empty else []
    return roles


ROLE_TO_PERSONA = {
    "MARKETPLACE_BUSINESS_USER": "business_user",
    "MARKETPLACE_DATA_STEWARD": "data_steward",
    "MARKETPLACE_AUTHORIZER": "authorizer",
}

PERSONA_LABELS = {
    "business_user": "Business User",
    "data_steward": "Data Steward",
    "authorizer": "Authorizer",
}


def detect_persona(role: str) -> str:
    role_upper = role.upper()
    if "STEWARD" in role_upper:
        return "data_steward"
    elif "AUTHORIZER" in role_upper:
        return "authorizer"
    elif "BUSINESS_USER" in role_upper:
        return "business_user"
    else:
        return "business_user"
