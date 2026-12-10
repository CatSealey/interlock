# Specification: Compliance & Audit Tab (Auth & Network Security)

## 1. Executive Overview & Management Pain Points

Demonstrating authentication and network perimeter compliance to internal and external auditors is a complex task:

* **Audit Evidence Assembly:** Security teams waste weeks manually exporting and formatting database access logs for SOC2, ISO 27001, HIPAA, or PCI-DSS audits.
* **Undetected Security Drift:** Configuration changes (e.g., an engineer adding `0.0.0.0/0` to an IP allowlist) made directly in Snowflake going unnoticed for months.
* **Forensic Investigation Slowdown:** Difficulty correlating login failures across identity providers, network boundaries, and database query executions.
* **Tamper Evident Logging:** Ensuring security logs cannot be deleted or altered by high-privilege administrators (`ACCOUNTADMIN`).

This specification details the **Compliance & Audit Tab**, offering real-time drift detection, forensic investigation tools, and 1-click compliance evidence package generation.

---

## 2. Tab Architecture & UI Layout

The Compliance & Audit Tab consists of 4 main operational zones:

1. **Compliance Posture Summary**: Real-time status across regulatory frameworks (SOC2, ISO 27001, PCI-DSS, HIPAA).
2. **Governance Drift & Security Events Log**: Real-time stream of unapproved policy alterations.
3. **Forensic Investigator Workbench**: Joint investigation portal correlating IP, auth mode, and user queries.
4. **1-Click Audit Evidence Generator**: Export portal for auditor-ready compliance documentation.

```
+---------------------------------------------------------------------------------------------------+
| [Network Explorer] [Authentication] [Auth Policies] [Network Policies] [Compliance] [Service Principals] |
+---------------------------------------------------------------------------------------------------+
| COMPLIANCE & AUDIT FORENSICS HUB                                                                  |
| Compliance Posture: SOC2 (Pass ✓) | ISO 27001 (Pass ✓) | PCI-DSS (1 Warning ⚠)                     |
| Unresolved Drift Alerts: 2   Blocked Access Attempts (24h): 42                                  |
| [ EXPORT AUDIT EVIDENCE PACK ] [ RUN REAL-TIME DRIFT SCAN ]                                      |
+---------------------------------------------------------------------------------------------------+
| GOVERNANCE DRIFT & SECURITY EVENTS LOG                                                            |
| Timestamp (UTC)   | Entity        | Event Type          | Triggered By   | Status / Severity| Action  |
| ------------------+---------------+---------------------+----------------+------------------+-------- |
| 2026-08-03 14:10  | AUTH_ADMIN_POL| Network Rule Drift  | Direct SQL DBA | HIGH (UNMANAGED) | [FIX DDL]|
| 2026-08-03 12:04  | USER_DEV_01   | Auth Failure (3x)   | 88.14.22.1 (IP)| MEDIUM (BLOCKED) | [INSPECT]|
| 2026-08-02 09:00  | ACCOUNT_CONFIG| Auth Policy Detached| UNKNOWN        | CRITICAL         | [REVERT]|
+---------------------------------------------------------------------------------------------------+
| FORENSIC INVESTIGATOR (Selected: Network Rule Drift on AUTH_ADMIN_POL)                            |
| Drift Details: CIDR 0.0.0.0/0 was added to allowlist via manual ALTER NETWORK POLICY command.      |
| Compliance Impact: Violates SOC2 CC6.1 & PCI-DSS Requirement 1.3.                                 |
|                                                                                                   |
| Remediation DDL:                                                                                  |
| ALTER NETWORK POLICY AUTH_ADMIN_POL SET ALLOWED_IP_LIST = ('192.168.1.0/24');                     |
|                                                                                                   |
| [ AUTO-REMEDIATE DRIFT ] [ APPROVE DRIFT AS TEMPORARY EXCEPTION ]                                 |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Automated Security Drift Detection

* Continuously polls Snowflake engine state and compares actual network/auth policies against InterLock's **Desired Baseline Model**.
* Flags out-of-band modifications executed directly in Snowflake console by DBAs.

### 3.2 1-Click Audit Evidence Pack Generator

* Exports comprehensive audit packages (PDF/CSV/JSON) mapped to specific compliance controls:
* **SOC2 Type II:** CC6.1 (Access Controls), CC6.6 (Boundary Protection).
* **PCI-DSS v4.0:** Requirement 1.3 (Network Access Control), Requirement 8.3 (MFA Enforcement).
* **HIPAA:** 45 CFR § 164.312(d) (Person or Entity Authentication).



### 3.3 Unified Forensic Investigation Portal

* Joins data from `ACCOUNT_USAGE.LOGIN_HISTORY`, `SESSIONS`, and `QUERY_HISTORY` into a single timeline to investigate suspicious access attempts.

---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native Implementation | Databricks Unity Catalog | AWS Redshift / Postgres |
| --- | --- | --- | --- |
| **Audit Logs** | `ACCOUNT_USAGE.LOGIN_HISTORY` / `SESSIONS` | Unity Catalog Audit Logs | `sys_connection_log` / `pg_audit` |
| **Drift Monitoring** | Policy DDL comparison engine | Workspace API configuration polling | CloudTrail & Security Group Polling |
| **Access Failure Codes** | `LOGIN_HISTORY.ERROR_CODE` | Audit Log Action Types | Database Error Status Codes |

---

## 5. REST API & Data Schema

```json
{
  "event_id": "EVT-894102",
  "timestamp": "2026-08-03T14:10:00Z",
  "event_type": "GOVERNANCE_DRIFT",
  "severity": "CRITICAL",
  "affected_object": "AUTH_ADMIN_POL",
  "compliance_framework_impact": ["SOC2_CC6_1", "PCI_DSS_1_3"],
  "remediation_ddl": "ALTER NETWORK POLICY AUTH_ADMIN_POL SET ALLOWED_IP_LIST = ('192.168.1.0/24');"
}

```

---

## 6. Edge Cases & Exception Handling

* **Log Ingestion Latency:** Displays real-time status indicating if Snowflake `ACCOUNT_USAGE` log latency (up to 45 mins) affects the current audit view window.
