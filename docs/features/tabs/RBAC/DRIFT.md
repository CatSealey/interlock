# Specification: Reconciliation & Drift Detection Tab (RBAC Orchestration)

## 1. Executive Overview & Management Pain Points

Discrepancies between defined governance control tables and actual database access create compliance and security risks:
* **Rogue Out-of-Band Grants:** Administrators or automated pipelines executing direct DDL grants (`GRANT ROLE ... TO USER ...`) outside governance channels[cite: 48, 49].
* **Broken Application Access:** Roles defined in corporate security matrices missing required database permissions due to failed deployment scripts[cite: 47, 49].
* **Audit Scramble:** Inability to produce real-time proof of compliance alignment for external auditors[cite: 47, 48].

This specification details the **Reconciliation & Drift Detection Tab**, providing continuous dual-engine scanning (Type A & Type B Drift), Compliance Indexing, and Rogue Actor Identification[cite: 47, 48, 49].

---

## 2. Tab Architecture & UI Layout

The Reconciliation & Drift Detection Tab consists of 4 primary operational zones:
1. **Compliance Drift Scorecard**: Overview displaying the global alignment score ($0\%$ to $100\%$), total drifted roles, and active violations[cite: 47, 49].
2. **Drift Exception Categorization Grid**: Side-by-side view categorizing Type A Drift (Missing in DB) vs Type B Drift (Rogue Grants in DB)[cite: 47, 49].
3. **Rogue Actor & Audit Log Inspector**: Details showing the exact user, API key, and query timestamp that created out-of-band grants[cite: 48, 49].
4. **Remediation & One-Click Sync Workbench**: Controls to auto-provision missing grants or strip unauthorized access[cite: 47, 49].

```text
+---------------------------------------------------------------------------------------------------+
| [Account Roles] [Quick Start Templates] [Database Roles] [Lifecycle] [Mutation] [Drift] [Guardrails]|
+---------------------------------------------------------------------------------------------------+
| RECONCILIATION & DRIFT DETECTION CENTER                                                           |
| Overall Alignment Score: [ 88% ⚠️ ]   Type A Drifts: 2   Type B (Rogue) Drifts: 5   Last Scan: 2m ago|
| [ RUN FULL DRIFT SCAN ] [ AUTO-REMEDIATE ALL TYPE A ] [ EXPORT AUDIT REPORT ]                    |
+---------------------------------------------------------------------------------------------------+
| DRIFT EXCEPTION BREAKDOWN                                                                         |
| Discrepancy Category | Role Name       | Target Object / Grant | Executed By (Actor)| Severity   |
| ---------------------+-----------------+-----------------------+--------------------+----------- |
| Type B (Rogue Grant) | `DATA_ANALYST`  | `ACCOUNTADMIN`        | `ALEX_ADMIN` (UI)  | CRITICAL ⛔ |
| Type B (Rogue Grant) | `ETL_SERVICE`   | `FINANCE_DB.PAYROLL`  | `UNKNOWN_API_KEY`  | HIGH ⚠️    |
| Type A (Missing)     | `ROLE_AUDITOR`  | `GOV_DB.AUDIT_LOGS`   | N/A (Deployment)   | MEDIUM     |
+---------------------------------------------------------------------------------------------------+
| DRIFT REMEDIATION WORKBENCH (Selected: Type B - DATA_ANALYST -> ACCOUNTADMIN)                     |
| Violation: `DATA_ANALYST` granted `ACCOUNTADMIN` directly via Snowsight on 2026-08-07 10:14:00.    |
| Recommended Remediation: Revoke rogue grant immediately.                                          |
|                                                                                                   |
| [ REVOKE ROGUE GRANT NOW ] [ WHITELIST AS TEMPORARY EXCEPTION ]                                   |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Dual-Engine Drift Scanner

* **Type A Drift (Missing Grants):** Privileges authorized in control tables but missing in the target database.

* **Type B Drift (Rogue Grants):** Privileges active in the target database environment but missing from control tables.

* Combines cached usage history with real-time checks to prevent false positives caused by metadata latency.

### 3.2 Compliance Alignment Index

* Calculates a real-time compliance score ($0\%$ to $100\%$) measuring database state alignment against baseline security definitions.

### 3.3 Rogue Actor Attribution

* Integrates with query execution histories (`SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY`) to pinpoint the specific human identity or service principal responsible for out-of-band DDL statements.

---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native | Databricks Unity Catalog | PostgreSQL / Redshift |
| --- | --- | --- | --- |
| **Live Metadata Check** | `SHOW GRANTS ON / TO` queries

 | Unity Catalog Information Schema | `information_schema` & `pg_roles` |
| **Audit Query Log** | `SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY`<br> | Databricks System Audit Logs | `pg_stat_activity` / Audit Logs |
| **Drift Remediation** | Transactional `GRANT` / `REVOKE` DDL | Unity Catalog REST API Updates | Direct DDL Execution |

---

## 5. REST API & Data Schema

```json
{
  "compliance_score": 88.5,
  "drift_summary": {
    "type_a_missing_count": 2,
    "type_b_rogue_count": 5
  },
  "detected_drifts": [
    {
      "drift_type": "TYPE_B_ROGUE",
      "role_name": "DATA_ANALYST",
      "granted_privilege": "ACCOUNTADMIN",
      "executed_by_actor": "ALEX_ADMIN",
      "timestamp": "2026-08-07T10:14:00Z",
      "severity": "CRITICAL"
    }
  ]
}

```

## 6. Edge Cases & Exception Handling

* **Metadata Refresh Latency:** If Snowflake `ACCOUNT_USAGE` views lag by up to 3 hours, InterLock runs real-time fallback queries (`SHOW GRANTS`) before executing auto-remediation to avoid duplicate statements.

* **Whitelisted Maintenance Windows:** Allows security administrators to pause drift alerts during scheduled infrastructure maintenance windows.
