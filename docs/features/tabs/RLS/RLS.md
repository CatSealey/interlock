# Specification: Row-Level Security (RLS) Governance Tab

## 1. Executive Overview & Management Pain Points
Row-Level Security (RLS) restricts data access at the row level based on the executing user's context (roles, department, region, attributes). While Snowflake supports Row Access Policies natively, enterprise governance faces severe operational challenges:
- **Policy Sprawl & Drift:** Hundreds of fragmented policies across schemas leading to inconsistent filtering.
- **Entitlement Table Complexity:** Managing mapping tables (e.g., User-to-Store mappings) without breaking query performance or introducing circular dependencies.
- **Impersonation & Testing Friction:** Inability to safely preview "What does User X see?" without logging in as that user or switching security roles in production.
- **Performance Overhead:** Complex subqueries inside policy definitions causing high query latency and credit consumption.
- **Database Portability:** Lock-in to Snowflake `ROW ACCESS POLICY` syntax, preventing clean migration or cross-cloud sync to Databricks, BigQuery, or PostgreSQL.

This specification details the **RLS Governance Tab**, designed to provide an end-to-end control plane for defining, testing, deploying, and auditing row-level security across multi-tenant and multi-database architectures.

---

## 2. Tab Architecture & UI Layout

The RLS Tab is structured into 4 primary sub-panels:
1. **Policy Matrix & Builder**: Visual drag-and-drop & SQL condition builder.
2. **Entitlement & Lookup Manager**: Management of user-to-attribute mapping tables.
3. **"View As" Impersonation Sandbox**: Safe dry-run query execution engine.
4. **Performance & Query Analyzer**: Query plan impact analysis for active policies.


```

+---------------------------------------------------------------------------------------------------+
|  [RLS Governance]   [CLS Governance]   [Tag-based DDM]   [Policy Review]   [Coverage Dashboard]   |
+---------------------------------------------------------------------------------------------------+
| +-------------------------+ +------------------------------------------------------------------+ |
| | POLICY NAVIGATOR        | | POLICY EDITOR & MATRIX: RLS_PATIENT_CLINICIAN_FILTER               | |
| | Search: [          ]    | | Target Table: HEALTHCARE_DB.PATIENTS.RECORDS                       | |
| | Filter: [ All Status ]  | | Determinant Column: ASSIGNED_CLINICIAN_ID                          | |
| |                         | | Engine: [ Snowflake (v1) ] [ Databricks (Target) ]                 | |
| | > RLS_PATIENT_CLINICIAN | +------------------------------------------------------------------+ |
| | > RLS_FINANCE_REGION    | | POLICY EXPRESSION BUILDER                                        | |
| | > RLS_STORE_MANAGER     | | Mode: [ Visual Builder ] [ Advanced SQL ]                        | |
| |                         | | Rule 1: IF Role = 'CLINICIAN' -> ASSIGNED_CLINICIAN = USER()     | |
| | [ + New RLS Policy ]    | | Rule 2: IF Role = 'REGIONAL_MGR' -> REGION = USER_ATTR('REGION') | |
| +-------------------------+ +------------------------------------------------------------------+ |
|                             | [ SIMULATE / "VIEW AS" ] [ VIEW COMPILED DDL ] [ COMMIT TO DRAFT ]| |
|                             +------------------------------------------------------------------+ |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Visual & Advanced Policy Builder
- **Multi-Attribute ABAC & RBAC Hybrid Rules:**
  - Support both Role-Based Access Control (`IS_ROLE_IN_SESSION('ADMIN')`) and Attribute-Based Access Control (`CURRENT_USER_ATTRIBUTE('DEPARTMENT')`).
  - Dropdown condition logic: `EQUALS`, `IN SET`, `MATCHES LOOKUP TABLE`, `BETWEEN`, `EXISTS IN ENTITLEMENTS`.
- **Universal Abstract Expression Engine:**
  - Translates abstract rules into native SQL for target database engines:
    - **Snowflake:** `CREATE OR REPLACE ROW ACCESS POLICY ... AS (val VARCHAR) RETURNS BOOLEAN -> ...`
    - **Databricks:** `CREATE ROW FILTER ... ON ... RETURN ...`
    - **PostgreSQL:** `CREATE POLICY ... ON ... USING (...)`

### 3.2 Entitlement & Lookup Table Management
- Directly configure mapping tables (e.g., `SECURITY_DB.GOV.USER_REGION_MAPPINGS`) inside the UI.
- **Cache & Refresh Policies:** Option to wrap mapping tables in Snowflake Materialized Views or Secure Views to avoid table scan penalties during RLS evaluation.
- **Validation Rules:** Automatic detection of orphaned user IDs, missing attributes, or circular references in lookup tables.

### 3.3 "View As" Impersonation & Testing Sandbox
- **Zero-Risk Dry Run:** Executes sample queries in a isolated test context using Snowflake's `EXECUTE AS USER` or by evaluating the policy expression in a wrapped `WHERE` clause without altering production roles.
- **Side-by-Side Comparison:**
  - Left pane: Raw table output (Unfiltered - Admin view).
  - Right pane: Filtered output for designated target persona (e.g., `JANE_DOCTOR`, Role: `CLINICIAN`, Region: `US-EAST`).
- **Diff Counter:** Displays `Total Rows: 1,250,000 | Rows Visible: 14,200 | Filtered Out: 1,235,800 (98.8%)`.

### 3.4 Performance & Query Impact Analyzer
- **Cost & Latency Profiling:** Measures query execution overhead introduced by RLS subqueries.
- **Indexing & Clustering Recommendations:** Recommends Micro-partition clustering keys for determinant columns (e.g., `CLUSTER BY (STORE_ID)`).
- **Subquery Warning System:** Flags policies that use unindexed `SELECT` subqueries within the row policy body.

---

## 4. Multi-Database Abstraction Layer

| Governance Concept | Snowflake Native | Databricks Unity Catalog | PostgreSQL / Redshift |
| :--- | :--- | :--- | :--- |
| **Object Type** | `ROW ACCESS POLICY` | `ROW FILTER` | `POLICY ... ON <table>` |
| **Context Retrieval** | `CURRENT_USER()`, `CURRENT_ROLE()` | `current_user()`, `is_account_group_member()` | `CURRENT_USER`, `SESSION_USER` |
| **Binding Mechanism** | `ALTER TABLE ... ADD ROW ACCESS POLICY` | `ALTER TABLE ... SET ROW FILTER` | `ALTER TABLE ... ENABLE ROW LEVEL SECURITY` |

---

## 5. REST API & Data Schema

### Policy Definition Schema (`JSON`)
```json
{
  "policy_id": "rls-pol-09823",
  "policy_name": "RLS_PATIENT_RECORDS_SECURITY",
  "target_table": "HEALTHCARE_DB.PATIENTS.RECORDS",
  "determinant_columns": ["ASSIGNED_CLINICIAN_ID", "FACILITY_ID"],
  "rules": [
    {
      "role": "CLINICIAN",
      "condition_type": "EXACT_MATCH",
      "expression": "ASSIGNED_CLINICIAN_ID = CURRENT_USER()"
    },
    {
      "role": "FACILITY_MANAGER",
      "condition_type": "LOOKUP_TABLE",
      "lookup_table": "SECURITY_DB.GOV.USER_FACILITY_MAPPING",
      "expression": "FACILITY_ID IN (SELECT facility_id FROM SECURITY_DB.GOV.USER_FACILITY_MAPPING WHERE username = CURRENT_USER())"
    },
    {
      "role": "SYSTEM_ADMIN",
      "condition_type": "BYPASS",
      "expression": "TRUE"
    }
  ],
  "default_action": "DENY_ALL"
}

```

---

## 6. Edge Cases & Exception Handling

* **Service Account Bypass:** Dedicated service accounts (e.g., ETL pipeline jobs) must be explicitly granted bypass rules to avoid failing data loads or truncation tasks.
* **Owner Role Overrides:** Prevent `ACCOUNTADMIN` or table owners from silently seeing rows if business policy mandates strict zero-trust isolation, utilizing Snowflake Secure Views where appropriate.
* **Null Determinant Values:** System automatically defaults missing/null determinant values to `FALSE` (Deny) rather than unintentionally leaking orphan rows.
