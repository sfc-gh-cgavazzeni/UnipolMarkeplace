import streamlit as st


def get_owner_connection():
    return st.connection("snowflake")


def get_owner_session():
    return get_owner_connection().session()


def get_caller_connection():
    return st.connection("snowflake-callers-rights")


def get_connection():
    return get_owner_connection()


def get_session():
    return get_owner_session()


@st.cache_data(ttl=60, scope="session")
def get_current_user():
    cr = get_caller_connection()
    result = cr.query("SELECT CURRENT_USER() AS USERNAME")
    return result.iloc[0]["USERNAME"]


@st.cache_data(ttl=60, scope="session")
def get_current_role():
    cr = get_caller_connection()
    result = cr.query("SELECT CURRENT_ROLE() AS ROLENAME")
    return result.iloc[0]["ROLENAME"]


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
