# Specification: User Provisioning & Lifecycle Tab (User Management)

## 1. Executive Overview & Management Pain Points
Provisioning database users across cloud data platforms introduces governance, security, and administrative friction:
- **SCIM vs. Manual Identity Discrepancies:** Users provisioned via SCIM (e.g., Okta, Azure AD) often lack required database-level tags, default warehouses, or custom attributes needed for row-level security (RLS).
- **Service Principal Identity Bloat:** Non-human service accounts (e.g., dbt, Tableau) created manually without registered application owners, security contacts, or key rotation policies.
- **Missing Baseline Defaults:** New users created directly in Snowflake without default roles (`DEFAULT_ROLE`), warehouses (`DEFAULT_WAREHOUSE`), or proper authentication policies, leading to immediate connection failures or security policy bypasses.
- **Multi-Engine Configuration Overhead:** Different engines enforce different syntax and parameters for user creation (e.g., Snowflake `CREATE USER` vs Databricks SCIM/Users API vs Postgres `CREATE ROLE`).

This specification details the **User Provisioning Tab**, offering automated baseline templates, SCIM attribute synchronization, service principal onboarding workflows, and dry-run DDL provisioning controls.

---

## 2. Tab Architecture & UI Layout

The User Provisioning Tab consists of 4 primary operational zones:
1. **Provisioning Queue & Identity Type Selector**: Toggle between Human SSO Users, Local Break-Glass Accounts, and Service Principals.
2. **Identity Attribute & Metadata Configurator**: Setting core database parameters (Email, Default Warehouse, Default Role, IdP External ID).
3. **SCIM Sync & Attribute Mapping Inspector**: Validating SCIM attributes (e.g., Department, Region, Cost Center) used for Attribute-Based Access Control (ABAC).
4. **Provisioning Execution & Dry-Run Workbench**: 1-click execution, SQL preview, and automated ticket generation.

```text
+---------------------------------------------------------------------------------------------------+
| [User Provisioning] [Role & SoD Assignment] [User Offboarding] [Credentials & Tokens] [Partner Access] |
+---------------------------------------------------------------------------------------------------+
| USER PROVISIONING WORKBENCH                                                                       |
| Identity Type: [ Human User (SCIM Sync) v ]    Target Engine: [ Snowflake (v1) ]                  |
| Provisioning Source: [ SCIM Ingestion Queue (Okta) v ]   Selected Identity: [ alex.johnson@co.com ]|
+---------------------------------------------------------------------------------------------------+
| USER CONFIGURATION & ATTRIBUTE MAPPING                                                            |
| Username          : ALEX_JOHNSON                                                                  |
| Email / IdP Name  : alex.johnson@company.com                                                      |
| Authentication    : SAML SSO (Human Standard Policy)                                            |
| Default Warehouse : `ANALYTICS_WH`   Default Role : `ROLE_DATA_ANALYST`                          |
| SCIM Attributes   : Department = 'Finance' | Region = 'NA' | Manager = 'mgr@company.com'           |
+---------------------------------------------------------------------------------------------------+
| PROVISIONING IMPACT & DRY-RUN DDL                                                                 |
| DDL Script to Execute:                                                                            |
| CREATE USER ALEX_JOHNSON                                                                          |
|   TYPE = PERSON                                                                                   |
|   EMAIL = 'alex.johnson@company.com'                                                              |
|   DEFAULT_WAREHOUSE = 'ANALYTICS_WH'                                                              |
|   DEFAULT_ROLE = 'ROLE_DATA_ANALYST'                                                              |
|   COMMENT = 'Provisioned via InterLock SCIM Sync on 2026-08-04';                                  |
|                                                                                                   |
| [ PROVISION USER NOW ] [ STAGE FOR APPROVAL ] [ DOWNLOAD DDL ]                                    |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Automated Identity Provisioning Templates

* Standardized templates for core identity archetypes:
* **Human Standard (SSO):** Disables local password, binds corporate SAML SSO, assigns default compute warehouse, attaches `HUMAN_STANDARD` auth policy.
* **Service Principal (Non-Human):** Requires application owner email, business justification, forces RSA key-pair or PAT auth, attaches `SERVICE_PRINCIPAL` auth policy.
* **Break-Glass Emergency Admin:** Forces local password + hardware MFA, short password expiration, attaches `HUMAN_ADMIN` auth policy.



### 3.2 SCIM 2.0 Endpoint Integration & Schema Extensions

* Exposes standard SCIM 2.0 endpoints for incoming IdP webhooks (Okta, Azure AD, PingFederate):
* `POST /v2/Users` (User Provisioning)
* `GET /v2/Users/{id}` & `GET /v2/Users` (Search/Retrieval)
* `PUT /v2/Users/{id}` (Full Update)
* `PATCH /v2/Users/{id}` (Partial Update)


* Implements custom SCIM schema extensions (`urn:ietf:params:scim:schemas:extension:interlock:2.0:User`) to ingest database-specific attributes not present in base SCIM:
```json
{
  "schemas": [
    "urn:ietf:params:scim:schemas:core:2.0:User",
    "urn:ietf:params:scim:schemas:extension:interlock:2.0:User"
  ],
  "userName": "alex.johnson@company.com",
  "emails": [{"value": "alex.johnson@company.com", "primary": true}],
  "urn:ietf:params:scim:schemas:extension:interlock:2.0:User": {
    "default_warehouse": "ANALYTICS_WH",
    "default_role": "ROLE_DATA_ANALYST",
    "department": "Finance",
    "region": "NA"
  }
}

```


* Synchronizes user metadata into database comments or user tags (`DEPARTMENT`, `REGION`, `COST_CENTER`) to fuel Row-Level Security (RLS) policies.

### 3.3 Dry-Run & Approval Workflow

* Renders exact DDL before execution on target database engines.
* Supports dual-approval workflow for high-risk provisioning (e.g., creating direct local password users).

---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native | Databricks Unity Catalog | PostgreSQL / Redshift |
| --- | --- | --- | --- |
| **User Creation** | `CREATE USER <name> TYPE = PERSON ...` | Databricks SCIM / Users API | `CREATE ROLE <name> WITH LOGIN ...` |
| **Default Warehouse/Schema** | `DEFAULT_WAREHOUSE = <wh>` | User Workspace Settings | `SET search_path TO ...` |
| **IdP Linkage** | `LOGIN_NAME = <email>` | Account User UPN | IAM / SAML Mapping |

---

## 5. REST API & Data Schema

```json
{
  "username": "ALEX_JOHNSON",
  "email": "alex.johnson@company.com",
  "identity_type": "HUMAN_SSO",
  "default_warehouse": "ANALYTICS_WH",
  "default_role": "ROLE_DATA_ANALYST",
  "scim_attributes": {
    "department": "Finance",
    "region": "NA"
  },
  "provisioning_status": "STAGED_FOR_EXECUTION"
}

```

---

## 6. Edge Cases & Exception Handling

* **Non-Human Identity Exclusion Filter:** Excludes non-human service accounts (`TYPE = SERVICE`) from automated SCIM sync rules to prevent IdP operations from overwriting automated pipeline accounts.
* **Duplicate Username Collisions:** If a user with the same email already exists under a legacy naming convention (e.g., `AJOHNSON` vs `ALEX_JOHNSON`), InterLock flags the collision and provides 1-click account aliasing.
