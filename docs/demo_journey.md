# Data Marketplace - Full Demo Journey

This document walks through a complete end-to-end demonstration of the Data Marketplace application, covering all three roles in sequence.

---

## Prerequisites

| User | Role | Password |
|------|------|----------|
| UNIPOLSTEWARD | UNIPOLSTEWARD_ROLE | viaSandelle2026! |
| UNIPOLAUTHORIZER | UNIPOLAUTHORIZER_ROLE | viaSandelle2026! |
| UNIPOLAUTHORIZER2 | UNIPOLAUTHORIZER_ROLE | viaSandelle2026! |
| UNIPOL_BUSINESSUSER | UNIPOL_BUSINESSUSER_ROLE | viaSandelle2026! |

**App URL:** `https://app.snowflake.com/SFSEEUROPE/demo_cgavazzeni/#/streamlit-apps/DATA_MARKETPLACE.APP.DATA_MARKETPLACE_APP`

---

## Act 1: Data Steward Creates a Data Product

### Login
1. Open Snowsight and log in as **UNIPOLSTEWARD**.
2. Navigate to the Data Marketplace app.
3. The sidebar shows: user `UNIPOLSTEWARD`, role `UNIPOLSTEWARD_ROLE`, badge "Data Steward".

### Create a Single-Approval Product
1. Click **Manage products** in the left navigation.
2. In the **Create new product** tab, fill in:
   - Product name: `Customer Analytics`
   - Description: `Customer segmentation and lifetime value metrics`
   - SLA: **Gold**
   - Owner name: `UNIPOLSTEWARD`
   - Owner email: `steward@company.com`
3. Select database: `INSURANCE_DB`
4. Select schemas: `CUSTOMER_MGMT`
5. Leave "Require dual approval" **unchecked**.
6. Click **Create data product**.
7. Success message appears.

### Create a Dual-Approval Product
1. Stay in the Create tab. Fill in:
   - Product name: `Claims Sensitive Data`
   - Description: `Sensitive claims data requiring dual authorization`
   - SLA: **Gold**
   - Owner name: `UNIPOLSTEWARD`
   - Owner email: `steward@company.com`
2. Select database: `INSURANCE_DB`
3. Select schemas: `CLAIMS`
4. Check **"Require dual approval (two authorizers must approve)"**.
5. Click **Create data product**.
6. Success message appears.

### Verify in Manage Existing
1. Switch to the **Manage existing** tab.
2. Both products appear with "Active" badge.

---

## Act 2: Business User Requests Access

### Login
1. Log out of Snowsight. Log in as **UNIPOL_BUSINESSUSER**.
2. Navigate to the Data Marketplace app.
3. The sidebar shows: badge "Business User". Only "Browse catalog" is available.

### Request Access to Single-Approval Product
1. Find **Customer Analytics** in the catalog.
2. Note the Gold SLA badge and schema details.
3. Click **GET**.
4. The dialog shows product info and your role.
5. Enter email: `businessuser@company.com`.
6. Click **Confirm request**.
7. Scroll down to "My requests" — status shows **Pending** (orange).

### Request Access to Dual-Approval Product
1. Find **Claims Sensitive Data** in the catalog.
2. Note the info banner: "This product requires dual approval from two different authorizers."
3. Click **GET**.
4. Enter email: `businessuser@company.com`.
5. Click **Confirm request**.
6. Both requests now appear as Pending.

---

## Act 3: First Authorizer Approves

### Login
1. Log out. Log in as **UNIPOLAUTHORIZER**.
2. Navigate to the Data Marketplace app.
3. The sidebar shows: badge "Authorizer". "Approve requests" page is available.

### Approve Single-Approval Request
1. Click **Approve requests**.
2. Find the **Customer Analytics** request from UNIPOL_BUSINESSUSER.
3. Click **Approve**.
4. Spinner shows "Provisioning access..."
5. Success: "Access granted to UNIPOL_BUSINESSUSER. Warehouse: WH_UNIPOL_BUSINESSUSER_XS"

### First Approval on Dual-Approval Request
1. Find the **Claims Sensitive Data** request.
2. Note the badge: "Dual approval required".
3. Click **Approve**.
4. Message: "First approval recorded. Awaiting second approver."
5. The request remains in the pending list with badge "1/2 approved" and "First approval by: UNIPOLAUTHORIZER".

### Attempt Second Approval (Same User - Should Fail)
1. Click **Approve** again on the same request.
2. Error: "You already provided the first approval. A different authorizer must approve."

---

## Act 4: Second Authorizer Completes Dual Approval

### Login
1. Log out. Log in as **UNIPOLAUTHORIZER2**.
2. Navigate to the Data Marketplace app.

### Provide Second Approval
1. Click **Approve requests**.
2. Find the **Claims Sensitive Data** request.
3. Note badge: "1/2 approved" with "First approval by: UNIPOLAUTHORIZER".
4. Click **Approve**.
5. Spinner: "Both approvals received. Provisioning access..."
6. Success: "Dual approval complete. Access granted to UNIPOL_BUSINESSUSER."

### Verify in Recent Decisions
1. Scroll to "Recent decisions" table.
2. Both approved requests appear with Approver 1 and Approver 2 columns populated.

---

## Act 5: Business User Verifies Access

### Login
1. Log out. Log in as **UNIPOL_BUSINESSUSER**.
2. Navigate to the Data Marketplace app.

### Check Request Status
1. In "Browse catalog", scroll to "My requests".
2. Both requests now show **Approved** (green badge).

### Verify Data Access
1. Open a Snowsight worksheet.
2. Use role `UNIPOL_BUSINESSUSER_ROLE`.
3. Run:
   ```sql
   USE WAREHOUSE WH_UNIPOL_BUSINESSUSER_XS;
   SELECT * FROM INSURANCE_DB.CUSTOMER_MGMT.CUSTOMERS LIMIT 10;
   SELECT * FROM INSURANCE_DB.CLAIMS.CLAIMS_DATA LIMIT 10;
   ```
4. Both queries return data — access has been granted.

---

## Act 6: Rejection Flow (Optional)

### Login as Authorizer
1. Log in as **UNIPOLAUTHORIZER**.

### Create Another Request (as Business User first)
1. Log in as UNIPOL_BUSINESSUSER, request access to another product, then log back as authorizer.

### Reject the Request
1. In **Approve requests**, find the pending request.
2. Click **Reject**.
3. Enter reason: "Data not yet certified for external consumption."
4. Click **Confirm rejection**.
5. The request moves to "Recent decisions" with REJECTED status.

### Business User Sees Rejection
1. Log in as UNIPOL_BUSINESSUSER.
2. In "My requests", the rejected request shows red badge with the rejection reason.

---

## Summary of What Was Demonstrated

| Feature | Demonstrated |
|---------|-------------|
| Role-based persona detection (RCR) | All logins |
| Data product creation | Act 1 |
| Single-approval workflow | Acts 2 & 3 |
| Dual-approval workflow | Acts 2, 3 & 4 |
| Same-user double-approval prevention | Act 3 |
| Automatic warehouse provisioning | Acts 3 & 4 |
| Automatic GRANT execution | Acts 3 & 4 |
| Rejection with reason | Act 6 |
| Email notifications | All approval/rejection actions |
| Duplicate product prevention | Try creating same name twice in Act 1 |
