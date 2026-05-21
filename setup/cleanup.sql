-- ============================================================
-- CLEANUP SCRIPT: Reset all marketplace data and revoke business user grants
-- ============================================================

USE ROLE ACCOUNTADMIN;

-- 1. Delete all grants log entries
TRUNCATE TABLE DATA_MARKETPLACE.APP.GRANTS_LOG;

-- 2. Delete all access requests
TRUNCATE TABLE DATA_MARKETPLACE.APP.ACCESS_REQUESTS;

-- 3. Delete all data products
TRUNCATE TABLE DATA_MARKETPLACE.APP.DATA_PRODUCTS;

-- 4. Revoke all schema grants from UNIPOL_BUSINESSUSER_ROLE
REVOKE USAGE ON SCHEMA POWERUTILITY.CXSEARCH FROM ROLE UNIPOL_BUSINESSUSER_ROLE;

-- 5. Revoke all database grants from UNIPOL_BUSINESSUSER_ROLE (except DATA_MARKETPLACE which is needed for the app)
REVOKE USAGE ON DATABASE POWERUTILITY FROM ROLE UNIPOL_BUSINESSUSER_ROLE;

-- 6. Revoke SELECT on all tables granted through the approval workflow
REVOKE SELECT ON TABLE POWERUTILITY.CXSEARCH.DOC_CHUNKS FROM ROLE UNIPOL_BUSINESSUSER_ROLE;
REVOKE SELECT ON TABLE POWERUTILITY.CXSEARCH.RAW_TEXT FROM ROLE UNIPOL_BUSINESSUSER_ROLE;

-- 7. Revoke the dedicated warehouse created by the approval workflow
REVOKE USAGE ON WAREHOUSE WH_UNIPOL_BUSINESSUSER_XS FROM ROLE UNIPOL_BUSINESSUSER_ROLE;

-- 8. Optionally drop the dedicated warehouse
DROP WAREHOUSE IF EXISTS WH_UNIPOL_BUSINESSUSER_XS;
