# Assessment Tab - Detailed Governance Features

## Overview
The **Assessment** tab provides a complete, read-only discovery engine that inventories and analyzes an organization's existing legacy access controls, user assignments, security policies, and compute usage before any migration begins. It eliminates the risks of "migrating in the dark" by surfacing hidden dependencies, orphaned objects, dormant privileges, and high-risk security anti-patterns.

---

## 1. Management Difficulties Addressed

* **Opaque Legacy Estate ("Dark Roles"):** Decades of organic growth lead to hundreds of custom roles (e.g., `ANALYST_TEMP_2018_V2`) with zero documentation on why they were created or who uses them.
* **Over-Privileged Identity Proliferation:** Users and service accounts accumulating broad grants (`GRANT ALL ON ACCOUNT`, `ACCOUNTADMIN`) without clear business justification.
* **Stale & Moving Baseline:** Legacy environments continue to drift and change during the weeks or months spent planning a migration, rendering static spreadsheets obsolete.
* **Fear of Breaking Unidentified Pipelines:** Migration stalling because DBAs fear deleting or altering a role will break mission-critical production jobs or board-level executive dashboards.

---

## 2. Core Governance Features & Workflow

### A. Non-Disruptive Multi-Scope Scanner Engine
* **Exhaustive Metadata Crawling:** Executes non-locking, read-only queries against system catalog views (`INFORMATION_SCHEMA`, `ACCOUNT_USAGE`) across 12 core security scopes:
  1. `ACCOUNT_ROLES` & `DATABASE_ROLES`
  2. `USER_ASSIGNMENTS` & `ROLE_HIERARCHIES`
  3. `PRIVILEGES` (Object & Schema Level)
  4. `RLS_POLICIES` (Row Access Policies)
  5. `MASKING_POLICIES` (Column Masking)
  6. `NETWORK_POLICIES` & `AUTH_POLICIES` (MFA/SSO)
  7. `WAREHOUSES` & `RESOURCE_MONITORS`
* **Historical Access & Usage Correlation:** Ingests 90–365 days of `ACCESS_HISTORY` and `QUERY_HISTORY` to distinguish heavily used roles from completely dormant access paths.

### B. Automated Finding Triage & Risk Scoring
* **Severity-Based Finding Engine:** Categorizes discovery issues into Critical, High, Medium, and Low severity:
  * **Critical:** `ACCOUNTADMIN` assigned to non-human service accounts or broad wildcard grants (`GRANT ALL ON ALL TABLES`).
  * **High:** Orphaned roles with active user assignments but missing ownership tags.
  * **Medium:** Dormant roles (>90 days inactive) retaining write/DDL privileges over sensitive data.
  * **Low:** Naming convention violations or minor redundant role inheritance.
* **Orphaned & Ownerless Object Identification:** Automatically flags roles and policies where the grantor or designated owner no longer exists in the Identity Provider (IdP).

### C. Live Baseline Diffing & Drift Scanner
* **Immutable Snapshot Engine:** Saves timestamped baseline snapshots (`SNAPSHOT_ID`) of the scanned environment to serve as a fixed baseline for planning.
* **Continuous Drift Scanner:** Re-scans the source system periodically and highlights newly created roles, grant changes, or user additions that occurred *after* the baseline snapshot was captured.

### D. Engine-Agnostic Metadata Schema
* Stores assessed metadata in an abstracted intermediate format (`source_system`, `object_type`, `raw_definition`, `telemetry_data`), allowing seamless evaluation of Snowflake today and SQL Server, Oracle, or BigQuery in future platform expansions.

---

## 3. Step-by-Step UI Workflow & Configuration

```
Migration Studio → Assessment
 ├── [Tab] Discovery Overview (Inventory metrics, Total Roles, Users, & Risk Score)
 ├── [Tab] Findings & Vulnerability Matrix (Filter by Severity, Category, Scope)
 ├── [Tab] Usage & Dormancy Profiler (Correlated query execution vs granted access)
 └── [Tab] Baseline Snapshots & Drift Log (Compare current source state to baseline)
```

1. **Trigger Assessment Scan:** Select target connection, choose scopes to scan, and click "Run Full Assessment".
2. **Review Inventory & Findings:** Analyze the automatically generated risk findings and role inventory counts.
3. **Inspect Usage Correlation:** Filter findings by "Dormant Access" to identify candidate roles for direct retirement.
4. **Lock Baseline Snapshot:** Save the assessment state to serve as the reference target for the *Import & Normalize* phase.
