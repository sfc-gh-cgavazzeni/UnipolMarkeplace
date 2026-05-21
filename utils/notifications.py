from utils.connection import get_owner_session


def send_request_notification(to_email: str, product_name: str, requestor: str):
    session = get_owner_session()
    subject = f"Data Marketplace: New access request for '{product_name}'"
    body = (
        f"A new access request has been submitted.\\n\\n"
        f"Product: {product_name}\\n"
        f"Requestor: {requestor}\\n\\n"
        f"Please review the request in the Data Marketplace app."
    )
    try:
        session.sql(
            f"CALL SYSTEM$SEND_EMAIL('MARKETPLACE_EMAIL_INT', "
            f"'{to_email}', '{subject}', '{body}')"
        ).collect()
    except Exception:
        pass


def send_approval_notification(to_email: str, product_name: str, status: str, reason: str = ""):
    session = get_owner_session()
    if status == "APPROVED":
        subject = f"Data Marketplace: Access APPROVED for '{product_name}'"
        body = (
            f"Your access request for '{product_name}' has been approved.\\n\\n"
            f"You now have SELECT access to the included schemas and a dedicated warehouse."
        )
    else:
        subject = f"Data Marketplace: Access REJECTED for '{product_name}'"
        body = (
            f"Your access request for '{product_name}' has been rejected.\\n\\n"
            f"Reason: {reason}"
        )
    try:
        session.sql(
            f"CALL SYSTEM$SEND_EMAIL('MARKETPLACE_EMAIL_INT', "
            f"'{to_email}', '{subject}', '{body}')"
        ).collect()
    except Exception:
        pass
