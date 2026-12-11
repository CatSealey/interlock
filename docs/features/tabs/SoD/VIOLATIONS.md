# Specification: SoD Violation Scanner & Drift Detection Tab

## 1. Executive Overview & Management Pain Points

Even with strict rule definitions, enterprise data warehouses suffer from continuous **"Access Drift"**—where out-of-band role grants bypass centralized governance tools (e.g., a DBA running manual `GRANT ROLE` in the Snowflake console). Governance challenges include:

* **Silent Violations:** Toxic role combinations introduced directly in production that go unnoticed for months until a formal audit occurs.
* **Nested & Hidden Path Analysis:** Inability to visualize *how* a user acquired a toxic combination through multi-tier role inheritance chains.
* **Alert Fatigue:** Bombarding security teams with raw violation logs without risk categorization or actionable remediation steps.
* **Lack of Automated Remediation:** Requiring security admins to manually draft and execute complex `REVOKE` DDL statements across dozens of databases.

This specification details the **SoD Violation Scanner Tab**, delivering continuous static/dynamic role hierarchy scanning, graph-based toxic path visualization, automated drift detection, and 1-click remediation.

---

## 2. Tab Architecture & UI Layout

The Violation Scanner Tab features 4 operational sub-panels:

1. **Continuous Scan Engine & Execution Controls**: Manual on-demand triggers and schedule settings.
2. **Detected Violations & Drift Queue**: Categorized list of active violations across the organization.
3. **Toxic Path Graph Inspector**: Visual node-and-edge graph showing exact role inheritance paths.
4. **Remediation & Auto-Revoke Workbench**: 1-click execution of corrective Snowflake DDL scripts.

```
+---------------------------------------------------------------------------------------------------+
|  [Conflict Matrix]   [Violation Scanner]   [Break-Glass Exceptions]   [Exception Audit]            |
+---------------------------------------------------------------------------------------------------+
| SCAN ENGINE CONTROL PANEL                                                                         |
| Status: [ IDLE ]   Last Completed Scan: 2026-08-03 14:00 BST (Scan Time: 4.2s)                    |
| Active Violations: 4 (2 Critical, 1 High, 1 Medium) | Unapproved Drift Events (Last 24h): 2       |
| [ RUN FULL SCAN NOW ] [ CONFIGURE SCHEDULE: Hourly v ]                                           |
+---------------------------------------------------------------------------------------------------+
| DETECTED SOD VIOLATIONS                                                                           |
| User        | Conflicting Rule | Risk Level | Origin Path                  | Detected | Status    |
| ------------+------------------+------------+------------------------------+----------+---------- |
| JOHN_TRADER | SOD-FIN-01       | CRITICAL   | TRADER -> FIN_MGR -> APPROVER| 2h ago   | UNREMEDIATED|
| MARY_FIN    | SOD-FIN-02       | HIGH       | Direct Role Assignment       | 1d ago   | EXCEPTION |
+---------------------------------------------------------------------------------------------------+
| TOXIC PATH INSPECTOR (Selected User: JOHN_TRADER)                                                 |
| Rule: Toxic Pair - Trading Execution & Approval                                                   |
|                                                                                                   |
| Inheritance Path Visualizer:                                                                      |
| [User: JOHN_TRADER] ---> (Direct: ROLE_TRADER) [Side A Match]                                     |
|                  \---> (Direct: ROLE_FIN_MGR) ---> (Inherits: ROLE_TRADE_APPROVER) [Side B Match] |
|                                                                                                   |
| Recommended Remediation DDL:                                                                      |
| REVOKE ROLE ROLE_FIN_MGR FROM USER JOHN_TRADER;                                                   |
|                                                                                                   |
| [ 1-CLICK AUTO-REMEDIATE (EXECUTE DDL) ] [ IGNORE / CREATE EXCEPTION REQUEST ]                   |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Continuous & Real-Time Scan Engine

* **Scheduled Scans:** Automated background scanning running on configurable intervals (e.g., hourly, daily).
* **Event-Driven Triggers:** Integrates with Snowflake `ACCOUNT_USAGE.GRANTS_TO_USERS` and `SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY` to trigger immediate micro-scans when `GRANT ROLE` or `GRANT PRIVILEGE` DDL commands are executed.

### 3.2 Toxic Path Graph Inspector

* Renders interactive directed graphs illustrating how a user acquired Side A and Side B of a conflict rule.
* Highlights intermediate bridging roles (e.g., `USER` $\rightarrow$ `ROLE_A` $\rightarrow$ `ROLE_PARENT` $\rightarrow$ `ROLE_B`).
* Identifies the minimal-impact revocation target (i.e., revoking 1 key bridge role that breaks the toxic combination without stripping valid business permissions).

### 3.3 Access Drift Detection

* Compares actual database grant states against the "Desired Governance State" stored in InterLock.
* Flags any out-of-band grant created directly in Snowflake console as an **Unapproved Drift Event**.

### 3.4 1-Click Automated Remediation

* Generates precise, validated SQL DDL scripts to break toxic role links:
* `REVOKE ROLE <toxic_role> FROM USER <username>;`
* `REVOKE ROLE <inherited_role> FROM ROLE <parent_role>;`


* Supports both **Direct Execution** (executing via InterLock's administrative service account) and **PR Generation** (committing DDL changes to a Git CI/CD repository).

---

## 4. Multi-Database Abstraction Layer

| Concept | Snowflake Native | Databricks Unity Catalog | BigQuery |
| --- | --- | --- | --- |
| **Grant Inspection** | `ACCOUNT_USAGE.GRANTS_TO_USERS` | `system.information_schema.table_privileges` | IAM Policy Analyzer APIs |
| **Remediation Action** | `REVOKE ROLE / PRIVILEGE` | Databricks Account API Group Removal | Google Cloud IAM Binding Revoke |

---

## 5. REST API & Data Schema

### Detected Violation Payload (`JSON`)

```json
{
  "violation_id": "vio-88301",
  "rule_id": "SOD-FIN-01",
  "user_id": "JOHN_TRADER",
  "risk_level": "CRITICAL",
  "detection_timestamp": "2026-08-03T14:02:11Z",
  "drift_type": "OUT_OF_BAND_GRANT",
  "path_summary": {
    "side_a_source": "DIRECT_GRANT: ROLE_TRADER",
    "side_b_source": "INHERITED_GRANT: ROLE_FIN_MGR -> ROLE_TRADE_APPROVER"
  },
  "remediation_ddl": "REVOKE ROLE ROLE_FIN_MGR FROM USER JOHN_TRADER;",
  "status": "UNREMEDIATED"
}

```

---

## 6. Edge Cases & Exception Handling

* **Service Account Blind Spots:** Ensures service accounts / ETL users are scanned with specialized rules to prevent batch processing engines from holding toxic administrative + execution privileges.
* **AccountAdmin Monitoring:** Dedicated detection for `ACCOUNTADMIN` assignments, flagging any user holding `ACCOUNTADMIN` alongside operational execution roles.

