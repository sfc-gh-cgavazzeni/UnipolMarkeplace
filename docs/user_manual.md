# Data Marketplace - User Manual

## Overview

The Data Marketplace is an internal Streamlit application that enables self-service data product discovery, access management, and governance within a single Snowflake account. It supports three personas, each with role-based access determined automatically by the logged-in user's Snowflake role.

---

## Personas & Roles

| Persona | Snowflake Role | Capabilities |
|---------|---------------|--------------|
| Business User | `UNIPOL_BUSINESSUSER_ROLE` | Browse catalog, request access |
| Data Steward | `UNIPOLSTEWARD_ROLE` | Browse catalog, create & manage data products |
| Authorizer | `UNIPOLAUTHORIZER_ROLE` | Browse catalog, approve/reject access requests |

---

## Business User

### Browse Catalog

The catalog page displays all active data products with:
- **Name** and **description**
- **Schemas** included in the product
- **Owner** name
- **SLA level** (Gold, Silver, Bronze)
- **Dual approval badge** if the product requires two authorizers

### Request Access

1. Click the **GET** button on a data product card.
2. A dialog appears showing the product name and your role.
3. If the product requires dual approval, an info banner is displayed.
4. Enter your email address (for notifications).
5. Click **Confirm request**.
6. Your request appears in "My requests" with status **Pending**.

### My Requests

Below the catalog, a section lists your submitted requests with their current status:
- **Pending** (orange) — awaiting authorizer review
- **Approved** (green) — access has been granted
- **Rejected** (red) — includes the rejection reason

---

## Data Steward

### Browse Catalog

Same functionality as the Business User.

### Create New Data Product

1. Navigate to **Manage products** > **Create new product** tab.
2. Fill in the form:
   - **Product name** — must be unique among active products
   - **Description** — purpose and contents
   - **SLA level** — Gold, Silver, or Bronze
   - **Owner name** — defaults to current user
   - **Owner email** — for notifications
3. Select schemas to include:
   - Choose a **Database** from the dropdown
   - Select one or more **Schemas** from the multiselect
4. **Approval settings**:
   - Check **"Require dual approval"** if two different authorizers must approve access requests for this product
5. Click **Create data product**.

### Manage Existing Products

In the **Manage existing** tab:
- View all data products (active and inactive)
- **Deactivate** a product to hide it from the catalog
- **Activate** an inactive product to make it visible again

---

## Authorizer

### Browse Catalog

Same functionality as the Business User.

### Approve Requests

Navigate to **Approve requests** to see all pending access requests.

Each request card shows:
- Product name, description, and schemas
- Requestor user and role
- SLA level and owner
- **Dual approval badge** if applicable, showing approval progress (e.g., "1/2 approved")

#### Single Approval Products

Click **Approve** to:
1. Create a dedicated XS warehouse for the requestor
2. Grant SELECT on all tables/views in the product's schemas
3. Grant USAGE on the warehouse to the requestor's role
4. Update the request status to APPROVED
5. Send an email notification to the requestor

#### Dual Approval Products

- **First approver** clicks Approve → status stays PENDING, shows "1/2 approved"
- **Second approver** (must be a different user) clicks Approve → access is provisioned
- The same user cannot provide both approvals

#### Reject a Request

1. Click **Reject**.
2. A dialog prompts for a rejection reason.
3. Click **Confirm rejection**.
4. The requestor receives an email notification with the reason.

### Recent Decisions

A table at the bottom shows the last 20 resolved requests with:
- Product name, requestor, status
- Resolved timestamp and who resolved it
- Approver 1 and Approver 2 (for dual-approval products)

---

## Technical Notes

- The app uses **Restricted Caller's Rights (RCR)** — your persona is detected automatically from your Snowflake role.
- Data operations (grants, warehouse creation) run with owner's rights (ACCOUNTADMIN).
- Identity detection runs with caller's rights to determine who you are.
- The app runs on a dedicated **container runtime** compute pool.
