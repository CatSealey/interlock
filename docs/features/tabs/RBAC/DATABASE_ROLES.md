# Specification: Database Roles & Access Control Tab (RBAC Orchestration)

## 1. Executive Overview & Management Pain Points

Managing access to specific database schemas and objects using top-level account roles leads to severe governance issues:
* **Account Role Inflation:** Organizations accumulating thousands of global account roles to satisfy schema-level access combinations[cite: 20].
* **Inconsistent Object Ownership:** Schema objects owned by individual user accounts or inconsistent roles, blocking schema drops or modifications[cite: 20].
* **Lack of Granular Access Standards:** Differing access naming conventions across databases (e.g., `ANALYTICS_READ` vs `READ_ANALYTICS`), making automated access control impossible[cite: 20].

This specification details the **Database Roles Tab**, providing metadata-driven control tables, standardized database/schema-level role inheritance (`DB__<DB>__<LEVEL>` and `SC__<SCHEMA>__<LEVEL>`), matrix grid management, automated object discovery, and enforcement pipelines[cite: 20, 21].

---

## 2. Tab Architecture & UI Layout

The Database Roles Tab consists of 5 primary operational modules:
1. **Managed Database Registry & Onboarding**: Discovery and onboarding registry to toggle standard and imported databases into managed control[cite: 20, 21].
2. **Control Table & Privilege Mapping Editor**: Interactive UI to configure privilege definitions (e.g., Iceberg Tables, Dynamic Tables) without raw DDL[cite: 21].
3. **Access Control Matrix Editor**: Interactive grid mapping Account Roles (rows) to Database/Schema Access Levels (columns)[cite: 20].
4. **Recursive Privilege & Inheritance Tree Visualizer**: Rendering parent-child grants from Object Privileges (`DIRECT` & `CHILD`) -> Schema Roles -> Database Roles -> Account Roles[cite: 20, 21].
5. **Automated DDL Deployment Drawer**: Dry-run preview and execution engine for generated database role DDLs[cite: 20, 21].

```text
+---------------------------------------------------------------------------------------------------+
| [Account Roles] [Quick Start Templates] [Database Roles] [Lifecycle] [Mutation] [Drift] [Guardrails]|
+---------------------------------------------------------------------------------------------------+
| DATABASE ROLES & ACCESS MATRIX                                                                    |
| Managed Database: [ SALES_DB (Active) v ]   Selected Schema: [ ALL SCHEMAS (4) v ]                 |
+---------------------------------------------------------------------------------------------------+
| ACCESS CONTROL MATRIX GRID                                                                        |
| Account Role   | DB Level Access | Schema: PUBLIC   | Schema: RAW      | Schema: STAGING        |
| ---------------+-----------------+------------------+------------------+----------------------- |
| `DATA_ENGINEER`| `DB_SALES__OWN` | `SC_PUBLIC__OWN` | `SC_RAW__WRITE`  | `SC_STAGING__OWN`      |
| `DATA_ANALYST` | `DB_SALES__USE` | `SC_PUBLIC__READ`| `SC_RAW__READ`   | [ None               v]|
| `BI_REPORTER`  | `DB_SALES__USE` | `SC_PUBLIC__READ`| [ None         v]| [ None               v]|
+---------------------------------------------------------------------------------------------------+
| GENERATED ROLE INHERITANCE PATH                                                                   |
| Privilege (`SELECT ON TABLES`) -> Role `SC_RAW__READ` -> Role `DB_SALES__USE` -> Role `DATA_ANALYST`|
|                                                                                                   |
| [ PREVIEW GENERATED DDL ] [ SAVE MATRIX & DEPLOY ] [ ONBOARD DATABASES ] [ SYNC UNMANAGED SCHEMAS ]|
+---------------------------------------------------------------------------------------------------+

```

## 3. Core Features & Functional Requirements

### 3.1 Control Schema & Metadata Initialization

Auto-initializes governance control tables upon onboarding target database instances:

* `INTERLOCK_DB.INTERLOCK_CONTROLS.ACCESS_PRIVILEGES`: Maps object-level privileges (including Dynamic Tables, Iceberg Tables) to access levels.

* `INTERLOCK_DB.INTERLOCK_CONTROLS.ACCESS_HIERARCHY`: Defines parent-child role inheritance structures.

* `INTERLOCK_DB.INTERLOCK_CONTROLS.MANAGED_DATABASES`: Tracks onboarded enterprise databases.

* `INTERLOCK_DB.INTERLOCK_CONTROLS.MANAGED_DATABASES_FROM_SHARES`: Manages inbound data share databases.

### 3.2 Standardized Naming Convention Engine

Enforces structured database and schema role patterns:

* **Database Level:** `DB__<DATABASE_NAME>__OWNER`, `DB__<DATABASE_NAME>__USAGE`.

* **Schema Level:** `SC__<SCHEMA_NAME>__OWNER`, `SC__<SCHEMA_NAME>__WRITER`, `SC__<SCHEMA_NAME>__READER`, `SC__<SCHEMA_NAME>__METADATA`.

### 3.3 Dynamic Matrix Editor & Inheritance Generator

* Interactive matrix editor updating control tables (`ACCESS_PRIVILEGES` and `ACCOUNT_ROLE_ACCESS`).

* Computes deterministic recursive inheritance: Object Privileges (`DIRECT` / `CHILD`) $\rightarrow$ Schema Roles $\rightarrow$ Database Roles $\rightarrow$ Account Roles.

### 3.4 Automated Unmanaged Database & Schema Discovery

* Scans target platforms (`SHOW DATABASES`, schema metadata scans) to detect unmanaged databases and newly created schemas, enabling security administrators to onboard them with auto-generated role structures.

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native | Databricks Unity Catalog | PostgreSQL / Redshift |
| --- | --- | --- | --- |
| **Database Roles** | Native `CREATE DATABASE ROLE <name>`<br> | UC Catalog/Schema Securable Grants

 | Schema-level Group Roles

 |
| **Future Grants** | `GRANT SELECT ON FUTURE TABLES IN SCHEMA`<br> | Inheritance from Schema Securable

 | Default Privileges (`ALTER DEFAULT PRIVILEGES`)

 |
| **Ownership Control** | `GRANT OWNERSHIP ON ALL TABLES IN SCHEMA`<br> | `ALTER SCHEMA <name> OWNER TO`<br> | `REASSIGN OWNED BY`<br> |
| **Database Discovery** | `SHOW DATABASES;` with `RESULT_SCAN`<br> | `GET /api/2.1/unity-catalog/catalogs`<br> | `SELECT datname FROM pg_database`<br> |

## 5. REST API & Data Schema

```json
{
  "database_name": "SALES_DB",
  "is_imported_share": false,
  "is_managed": true,
  "schema_name": "RAW",
  "access_matrix": [
    {
      "account_role": "DATA_ENGINEER",
      "assigned_access_level": "WRITER",
      "generated_database_role": "SC_RAW__WRITER",
      "direct_privileges": ["INSERT", "UPDATE"],
      "child_privileges": ["SELECT ON FUTURE TABLES", "SELECT ON FUTURE DYNAMIC TABLES"]
    },
    {
      "account_role": "DATA_ANALYST",
      "assigned_access_level": "READER",
      "generated_database_role": "SC_RAW__READER",
      "direct_privileges": ["USAGE"],
      "child_privileges": ["SELECT ON FUTURE TABLES", "SELECT ON FUTURE VIEWS"]
    }
  ]
}

```

## 6. Edge Cases & Exception Handling

* **Shared Data Share Databases:** Identifies inbound Snowflake Data Shares or Databricks Delta Sharing catalogs (`IS_IMPORTED_SHARE = TRUE`) and restricts role generation to read-only database grants (`USAGE` / `SELECT`).

* **Orphaned Schema Roles:** When a database schema is dropped, InterLock flags corresponding database roles for automated cleanup.

* **Control Schema Absence:** Executes auto-provisioning DDL scripts to create the governance database and control schema (`INTERLOCK_DB.INTERLOCK_CONTROLS`) if uninitialized upon first run.
