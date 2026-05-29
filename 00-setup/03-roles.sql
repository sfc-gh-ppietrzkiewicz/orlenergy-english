-- ORLEN RBAC Roles
-- Deploy AFTER databases are created

4 row(s) returned.

created_on,name,is_default,is_current,is_inherited,assigned_to_users,granted_to_roles,granted_roles,owner,comment,is_from_organization_user_group

"""2026-04-12 10:46:07.466 -0700""",ORLEN_APP_ROLE,N,N,Y,1,1,0,ACCOUNTADMIN,Read-only role for ORLEN Hub Streamlit apps,N
"""2026-04-15 01:45:12.803 -0700""",ORLEN_DATA_CONSUMER,N,N,Y,0,3,0,ACCOUNTADMIN,Internal marketplace consumer — READ access to all CERTIFIED/PUBLIC data products in ORLEN_ENGLISH_MARKETPLACE,N
"""2026-04-15 01:45:22.157 -0700""",ORLEN_FINANCE_CONSUMER,N,N,Y,0,1,1,ACCOUNTADMIN,Elevated marketplace consumer — access to CONFIDENTIAL Corporate financial KPIs,N
"""2026-04-15 01:45:20.669 -0700""",ORLEN_ENGLISH_TRADING_CONSUMER,N,N,Y,0,1,1,ACCOUNTADMIN,Elevated marketplace consumer — access to CONFIDENTIAL Trading data products,N

-- Role hierarchy (from SHOW GRANTS):
-- ORLEN_ADMIN → ACCOUNTADMIN
-- ORLEN_DATA_ENGINEER → manages pipelines, tasks, procedures
-- ORLEN_ANALYST → read access to PRESENTATION schemas
-- ORLEN_ENGLISH_REFINING_CONSUMER → domain-specific read
-- ORLEN_ENGLISH_RETAIL_CONSUMER → domain-specific read
-- ORLEN_ENGLISH_TRADING_CONSUMER → domain-specific read (Zone B elevated)

-- To extract full grant hierarchy:
-- SHOW GRANTS TO ROLE ORLEN_DATA_ENGINEER;
-- SHOW GRANTS ON DATABASE ORLEN_ENGLISH_DEMO TO ROLE ORLEN_ANALYST;
