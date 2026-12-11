# Specification: RBAC Drift & Access Hierarchy Tab (Monitoring)

## 1. Executive Overview & Management Pain Points
In enterprise database environments, **RBAC Drift** occurs when the actual privileges granted in Snowflake deviate from the intended governance baseline defined in InterLock or infrastructure-as-code (Terraform/Git). Operational challenges include:
- **Out-of-Band DDL Modifications:** DBAs or data engineers executing manual `GRANT ROLE` or `GRANT PRIVILEGE` statements directly in the Snowflake console, bypassing security reviews.
- **Role Hierarchy Distortion:** Unintended circular role relationships or deep inheritance chains created during ad-hoc project setups (`GRANT ROLE A TO ROLE B`).
- **Manual Reconciliation Overhead:** Security teams spending days manually comparing `SHOW GRANTS` outputs against desired state matrices before compliance audits.
- **Delayed Drift Discovery:** Out-of-band grants lingering silently in production for months until picked up in quarterly audits.

This specification details the **RBAC Drift Tab**, offering automated daily/event-driven drift scanning, visual inheritance tree comparison, impact analysis, and 1-click remediation.

---

## 2. Tab Architecture & UI Layout

The RBAC Drift Tab features 4 primary operational zones:
1. **Drift Status Header & Scanner Controls**: Real-time summary of unmanaged grants, drift severity, and manual scan triggers.
2. **Detected Drift Queue & Severity Triage**: Categorized list of out-of-band grants and hierarchy changes.
3. **Visual Hierarchy Tree Diff Inspector**: Interactive node graph comparing Desired vs Actual role structures.
4. **Automated Reconciliation Workbench**: 1-click execution of corrective `REVOKE` or `GRANT` DDL scripts.


```

```text
Successfully generated 9 Monitoring specification files.


```

+---------------------------------------------------------------------------------------------------+
| [RBAC Drift] [Tasks] [Alerts] [Data Ingestion] [Trust Center] [Access History] [Login History] ...|
+---------------------------------------------------------------------------------------------------+
| RBAC DRIFT MONITORING CONTROL PLANE                                                               |
| Scanner Status: [ ACTIVE ]   Daily Schedule: [ 06:00 UTC v ]   Unmanaged Drift Findings: 3 ⚠      |
| [ RUN DRIFT SCAN NOW ] [ EXPORT DRIFT REPORT ] [ RE-SYNC BASELINE ]                               |
+---------------------------------------------------------------------------------------------------+
| DETECTED DRIFT FINDINGS QUEUE                                                                     |
| Finding ID | Target Entity | Drift Type         | Detected Change            | Risk Level | Action  |
| -----------+---------------+--------------------+----------------------------+------------+-------- |
| DRF-9921   | ROLE_ANALYST  | Out-of-Band Grant  | + GRANT DROP ON TABLE PAYOUTS| CRITICAL  | [REVERT]|
| DRF-9918   | USER_J_DOE    | Direct Role Grant  | + ROLE_FINANCE_MGR assigned| HIGH       | [REVERT]|
| DRF-9904   | ROLE_STAGING  | Hierarchy Change   | + Granted to ROLE_ANALYTICS| MEDIUM     | [INSPECT|
+---------------------------------------------------------------------------------------------------+
| VISUAL HIERARCHY TREE DIFF INSPECTOR (Selected: DRF-9918 - USER_J_DOE)                            |
| Target User: USER_J_DOE | Triggered By: DIRECT_SQL (ACCOUNTADMIN) at 2026-08-02 14:12 UTC         |
|                                                                                                   |

| DESIRED BASELINE (InterLock State) | ACTUAL ENGINE STATE (Snowflake) |
| --- | --- |
| USER_J_DOE | USER_J_DOE |
| └─ ROLE_ANALYST | ├─ ROLE_ANALYST |
|  | └─ ROLE_FINANCE_MGR  [+ DRIFT DETECTED] |
|  |  |
| Recommended Remediation DDL: |  |
| REVOKE ROLE ROLE_FINANCE_MGR FROM USER USER_J_DOE; |  |
|  |  |
| [ 1-CLICK AUTO-REVERT (EXECUTE DDL) ] [ ACKNOWLEDGE DRIFT AS NEW BASELINE ] |  |
| +---------------------------------------------------------------------------------------------------+ |  |

```

---

## 3. Core Features & Functional Requirements

### 3.1 Continuous & Event-Driven Drift Scanning
- **Scheduled Scans:** Automated daily scan running at 06:00 UTC (configurable).
- **Event-Driven Micro-Scans:** Evaluates DDL events in `ACCOUNT_USAGE.QUERY_HISTORY` matching `GRANT%` or `REVOKE%` statements to trigger near-instant drift alerts.

### 3.2 Visual Role Tree Diff Inspector
- Side-by-side visual comparison displaying the **InterLock Desired RBAC Baseline** versus the live **Snowflake Metastore State**.
- Highlights added roles/privileges in green (`+`) and missing grants in red (`-`).

### 3.3 1-Click Auto-Reconciliation Engine
- Generates exact DDL to restore Snowflake to the desired baseline state:
  - Direct execution via InterLock administrative service account.
  - Pull Request generation committing DDL changes to a Git CI/CD repository.

---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native Implementation | Databricks Unity Catalog | AWS Redshift / Postgres |
| :--- | :--- | :--- | :--- |
| **Grants Metadata** | `ACCOUNT_USAGE.GRANTS_TO_USERS` / `ROLES` | `system.information_schema.table_privileges` | `information_schema.role_usage_grants` |
| **DDL Event Stream**| `QUERY_HISTORY` filtered by DDL | System Audit Logs (`action_name = 'grant'`) | `sys_query_history` |

---

## 5. REST API & Data Schema

```json
{
  "finding_id": "DRF-9918",
  "entity_type": "USER",
  "entity_name": "USER_J_DOE",
  "drift_type": "OUT_OF_BAND_ROLE_GRANT",
  "detected_grant": "ROLE_FINANCE_MGR",
  "risk_severity": "HIGH",
  "remediation_ddl": "REVOKE ROLE ROLE_FINANCE_MGR FROM USER USER_J_DOE;"
}

```

---

## 6. Edge Cases & Exception Handling

* **Temporary Maintenance Window Exceptions:** Allows suppressing drift alerts during pre-scheduled maintenance windows.
