# Specification: Audit & Security Logs Tab (Auth & Network Security)

## 1. Executive Overview & Management Pain Points

Auditing system access, administrative alterations, and security telemetry is essential for maintaining a strong security posture across cloud data platforms:

* **High-Volume Log Noise:** Security Operation Center (SOC) teams are overwhelmed by millions of raw database login and query events without contextual risk scoring.
* **Fragmented Telemetry:** Disconnect between authentication events, network policy evaluation results, and SQL query executions.
* **Historical Retention & Storage Costs:** Cloud database engines limit online log retention (e.g., Snowflake `ACCOUNT_USAGE` limits or log ingestion latency up to 45 minutes).
* **Unauthorized Schema & Policy Alterations:** Inability to instantly flag out-of-band administrative DDL changes (`ALTER NETWORK POLICY`, `ALTER USER`, `GRANT`) executed directly by privileged users.

## 2. Tab Architecture & UI Layout

The **Audit Tab** features 4 primary operational zones:

1. **Audit Stream & Event Metrics**: High-level counters for total events, high-severity alerts, login failures, and policy modifications.
2. **Real-Time Security Event Stream**: Filtering and search interface for authentication, network, and policy audit logs.
3. **Deep-Dive Event Inspector**: Detailed metadata panel showing user, client IP, client driver, query text, and error codes.
4. **Log Retention & Export Workbench**: Tools for streaming logs to external SIEMs (Datadog, Splunk, Sentinel) and triggering compliance exports.

```
+---------------------------------------------------------------------------------------------------+
| [Network Explorer] [Authentication] [Auth Policies] [Network Policies] [Compliance] [Audit]       |
+---------------------------------------------------------------------------------------------------+
| AUDIT & SECURITY TELEMETRY EXPLORER                                                              |
| Total Events (24h): 142,890   Failed Logins: 42   Policy Alterations: 3   High Risk Events: 2 ⚠   |
| Timeframe: [ Past 24 Hours v ]  Severity: [ All Severities v ]  Event Category: [ All Categories v ]|
+---------------------------------------------------------------------------------------------------+
| UNIFIED AUDIT EVENT STREAM                                                                        |
| Timestamp (UTC)   | Category     | Event Name            | Performed By   | Client IP    | Risk Level|
| ------------------+--------------+-----------------------+----------------+--------------+-----------|
| 2026-08-10 11:15  | AUTH         | LOGIN_FAILURE_MFA     | J_SMITH        | 192.168.1.45 | MEDIUM    |
| 2026-08-10 10:42  | NETWORK_POL  | CIDR_ADDED            | DBA_ADMIN      | 10.0.1.12    | HIGH ⚠    |
| 2026-08-10 09:30  | ACCESS       | ABORT_SESSION_EXEC    | SEC_OPERATOR   | 172.16.0.5   | INFO      |
+---------------------------------------------------------------------------------------------------+
| AUDIT EVENT INSPECTOR (Selected: CIDR_ADDED by DBA_ADMIN)                                        |
| Event ID: AUD-992104 | Event Type: ALTER NETWORK POLICY                                          |
| Details: Modified CORP_GLOBAL_PERIMETER adding 0.0.0.0/0 to allowed CIDRs.                       |
| Session ID: SESS-881204 | Client Driver: Snowsight UI v1.2                                       |
|                                                                                                   |
| [ STREAM TO SIEM ] [ EXPORT EVENT JSON ] [ TRIGGER DRIFT INVESTIGATION ]                          |
+---------------------------------------------------------------------------------------------------+

```

## 3. Core Features & Functional Requirements

### 3.1 Centralized Audit Stream & Filter Engine

* Aggregates telemetry across authentication (`LOGIN_HISTORY`), network evaluation (`NETWORK_POLICIES`), and query history (`QUERY_HISTORY`) into a unified log.
* Provides real-time filtering by identity type, client IP, event severity, and target database object.

### 3.2 High-Risk Action & Policy Drift Alerting

* Automatically tags critical actions such as adding overly permissive CIDRs (`0.0.0.0/0`), detaching auth policies, or failing MFA multiple times.
* Triggers real-time alerts to security channels (Slack/PagerDuty/Email) upon detecting unapproved structural alterations.

### 3.3 SIEM Integration & Export Pipeline

* Supports continuous streaming of formatted audit payloads to SIEM solutions (Splunk, Datadog, AWS CloudWatch, Azure Sentinel) via Webhooks or S3/GCS buckets.

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native Implementation | Databricks Unity Catalog | AWS Redshift / Postgres|
| --- | --- | --- | --- |
| **Audit Log Source** | `ACCOUNT_USAGE.LOGIN_HISTORY` / `QUERY_HISTORY`<br> | System Tables (`system.access.audit`) | `sys_connection_log` / `pg_audit`<br> |
| **Policy Event Tracking** | `ACCOUNT_USAGE.QUERY_HISTORY` filtering for DDL | Unity Catalog Audit Logs | CloudTrail Database DDL Events |
| **Session Tracking** | `ACCOUNT_USAGE.SESSIONS`<br> | Workspace Audit Session Events | `pg_stat_activity`<br> |

---

## 5. REST API & Data Schema

```json
{
  "audit_event_id": "AUD-992104",
  "timestamp": "2026-08-10T10:42:00Z",
  "category": "NETWORK_POLICY",
  "event_name": "ALTER_NETWORK_POLICY_ADD_CIDR",
  "actor": "DBA_ADMIN",
  "client_ip": "10.0.1.12",
  "session_id": "SESS-881204",
  "severity": "HIGH",
  "details": {
    "target_policy": "CORP_GLOBAL_PERIMETER",
    "added_cidr": "0.0.0.0/0"
  }
}

```

## 6. Edge Cases & Exception Handling

* **Log Latency Handling:** Displays an active warning banner when underlying database view ingestion delays (e.g., Snowflake `ACCOUNT_USAGE` up to 45 minutes) affect real-time event completeness.

* **High-Volume Throttling:** Automatically aggregates repeated login failure bursts from the same IP to prevent UI performance degradation.
