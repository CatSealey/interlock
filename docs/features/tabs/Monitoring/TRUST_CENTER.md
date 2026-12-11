# Specification: Trust Center & CIS Benchmark Tab (Monitoring)

## 1. Executive Overview & Management Pain Points

Snowflake's **Trust Center** evaluates database configurations against security scanner packages (e.g., CIS Benchmarks, Threat Intelligence) to identify security risks. Managing Trust Center findings introduces governance challenges:

* **Unresolved Security Scanner Findings:** Critical security recommendations (e.g., stale passwords, unencrypted stages) lingering unaddressed due to lack of ownership assignment.
* **Compliance Scanner Drift:** Discrepancies between native Snowflake Trust Center scanner passes and internal corporate security compliance rules.
* **Lack of Prioritized Remediation:** Security teams being overwhelmed by raw scanner outputs without clear risk prioritization (Critical vs Medium vs Informational).

This specification details the **Trust Center Tab**, integrating native Snowflake Trust Center findings, tracking security scanner evaluations, managing risk exceptions, and providing 1-click remediation.

---

## 2. Tab Architecture & UI Layout

The Trust Center Tab consists of 4 primary operational zones:

1. **Trust Center Executive Scorecard**: Overall security posture score (0-100%) and scanner pass rates.
2. **Scanner Package & Rule Catalog**: Management of active scanner packages (CIS Benchmark, Threat Detection).
3. **Security Finding Queue & Severity Triage**: Categorized list of active security risks.
4. **Remediation & Exception Workbench**: Interface to execute corrective DDLs or mark findings as approved business exceptions.

```
+---------------------------------------------------------------------------------------------------+
| [RBAC Drift] [Tasks] [Alerts] [Data Ingestion] [Trust Center] [Access History] [Login History] ...|
+---------------------------------------------------------------------------------------------------+
| TRUST CENTER SECURITY POSTURE                                                                     |
| Overall Trust Score: [ 88 / 100 ]   Active Scanners: 3   Open Security Findings: 4 ⚠            |
| CIS Benchmark Status: [ 92% PASS ]   Threat Detection Status: [ 100% PASS ]                       |
+---------------------------------------------------------------------------------------------------+
| TRUST CENTER SECURITY FINDINGS QUEUE                                                              |
| Finding ID | Scanner Package  | Security Rule Description          | Target Object | Risk Level |
| -----------+------------------+------------------------------------+---------------+------------|
| TC-8812    | CIS Benchmark    | Password Policy - Min Length < 14  | Account Config| HIGH ⚠     |
| TC-8809    | CIS Benchmark    | Stale User Password (>90 days)     | USER_M_SMITH  | MEDIUM     |
| TC-8801    | Threat Detection| Network Policy - Unrestricted IP   | ACCOUNT_PERIM | CRITICAL ✗ |
+---------------------------------------------------------------------------------------------------+
| FINDING REMEDIATION WORKBENCH (Selected: TC-8812 - Password Policy Length)                         |
| Rule: CIS 2.1 - Ensure Account Password Policy Enforces Minimum Length >= 14.                     |
| Current Setting: 8 characters.                                                                    |
|                                                                                                   |
| Corrective DDL Script:                                                                            |
| ALTER ACCOUNT SET PASSWORD_POLICY = GOV_DB.POLICIES.STRICT_PASSWORD_POLICY;                        |
|                                                                                                   |
| [ 1-CLICK APPLY REMEDIATION ] [ EXPORT DDL ] [ APPROVE TEMPORARY EXCEPTION ]                       |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Native Trust Center Telemetry Ingestion

* Ingests scanner evaluations using Snowflake `SNOWFLAKE.TRUST_CENTER` system views and APIs.
* Displays pass/fail rates across active scanner packages:
* **CIS Snowflake Benchmark Package**
* **Threat Intelligence & Misconfiguration Package**



### 3.2 Finding Exception Management

* Allows compliance officers to mark intentional business overrides as "Approved Exceptions" with mandatory expiration dates and justification notes, preventing scanner noise.

---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native Implementation | Databricks Unity Catalog | AWS Redshift / Postgres |
| --- | --- | --- | --- |
| **Security Scanner** | Snowflake Trust Center | Databricks Security Analysis Tool | AWS Security Hub / GuardDuty |
| **CIS Benchmark** | Native CIS Scanner Package | Databricks CIS Compliance Engine | AWS Security Hub CIS Standards |

---

## 5. REST API & Data Schema

```json
{
  "finding_id": "TC-8812",
  "scanner_package": "CIS_BENCHMARK",
  "rule_id": "CIS_2_1",
  "description": "Password Policy Min Length < 14",
  "severity": "HIGH",
  "status": "OPEN",
  "remediation_ddl": "ALTER ACCOUNT SET PASSWORD_POLICY = GOV_DB.POLICIES.STRICT_PASSWORD_POLICY;"
}

```

---

## 6. Edge Cases & Exception Handling

* **Missing Trust Center Privileges:** If the service account lacks `TRUST_CENTER_VIEWER` role grants, InterLock displays clear setup instructions without crashing.
