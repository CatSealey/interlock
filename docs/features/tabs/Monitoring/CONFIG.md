# Specification: Monitoring Configuration & Observability Dashboard Tab

## 1. Executive Overview & Management Pain Points

The **Monitoring Configuration & Dashboard Tab** serves as the central command center for the entire monitoring suite. Governing observability across enterprise data platforms requires balancing depth with operational overhead:

* **Excessive Telemetry Warehouse Costs:** Running continuous heavy monitoring queries against Snowflake `ACCOUNT_USAGE` system views burning excessive virtual warehouse credits.
* **Uncoordinated Monitoring Schedules:** Overlapping background monitoring jobs causing database compute contention during peak business hours.
* **Fragmented Observability Views:** Lack of a single executive dashboard consolidating task failures, RBAC drift, ingestion errors, and authentication security.
* **Missing Retention Policies:** Unmanaged retention of historical monitoring logs creating storage clutter or failing compliance retention mandates.

This specification details the **Monitoring Configuration & Dashboard Tab**, providing executive observability widgets, schedule optimization controls, cost-cap guardrails, and central monitoring parameters.

---

## 2. Tab Architecture & UI Layout

The Monitoring Configuration & Dashboard Tab consists of 4 primary operational zones:

1. **Executive Observability Control Dashboard**: Consolidated widget layout showing real-time health across all 8 monitoring pillars.
2. **Monitoring Schedule & Warehouse Cost Guardrails**: Scheduling controls and credit burn caps for background monitoring jobs.
3. **Sub-System Telemetry Refresh Controls**: Manual and automated refresh triggers per monitoring module.
4. **Log Retention & Purge Policy Manager**: Data retention settings for historical audit logs.

```
+---------------------------------------------------------------------------------------------------+
| [RBAC Drift] [Tasks] [Alerts] [Data Ingestion] [Trust Center] [Access History] [Login History] [Config]|
+---------------------------------------------------------------------------------------------------+
| EXECUTIVE OBSERVABILITY DASHBOARD                                                                 |
| Overall System Health: [ 94% OPERATIONAL ✓ ]   Monthly Monitoring Compute Cost: 42 Credits ($126)   |
+---------------------------------------------------------------------------------------------------+
| CONSOLIDATED SUB-SYSTEM WIDGETS                                                                   |
| +-------------------------+ +-------------------------+ +-------------------------+               |
| | RBAC DRIFT STATUS       | | TASK FLEET HEALTH       | | DATA INGESTION PIPES    |               |
| | 3 Unmanaged Findings ⚠  | | 120 Passed / 3 Failed ⚠| | 16 Running / 2 Stalled ⚠|               |
| +-------------------------+ +-------------------------+ +-------------------------+               |
| +-------------------------+ +-------------------------+ +-------------------------+               |
| | AUTHENTICATION SECURITY | | TRUST CENTER POSTURE    | | ACTIVE NOTIFICATIONS    |               |
| | 98.4% Success Rate ✓    | | 88/100 Health Score ✓   | | 4 Channels Active ✓     |               |
| +-------------------------+ +-------------------------+ +-------------------------+               |
+---------------------------------------------------------------------------------------------------+
| MONITORING ENGINE CONFIGURATION & COST GUARDRAILS                                                 |
| Assigned Monitoring Warehouse: [ GOV_MONITORING_WH (XSMALL) v ]                                   |
| Monthly Credit Limit         : [ 100 Credits v ] (Action: Pause Non-Critical Monitoring Jobs)    |
|                                                                                                   |
| Execution Schedules:                                                                              |
| - RBAC Drift Scanner    : [ Daily at 06:00 UTC v ]                                                |
| - Task & Alert Monitor  : [ Every 15 Minutes v ]                                                  |
| - Trust Center Scanner  : [ Weekly on Sunday v ]                                                  |
|                                                                                                   |
| Historical Log Retention: [ 365 Days v ] (Complies with SOC2 / HIPAA mandates)                    |
|                                                                                                   |
| [ SAVE CONFIGURATION ] [ RUN FULL SYSTEM HEALTH SCAN NOW ]                                        |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Consolidated Executive Dashboard

* Renders real-time status widgets aggregating findings from all monitoring tabs: RBAC Drift, Tasks, Alerts, Ingestion, Trust Center, Access History, Login History, and Notifications.

### 3.2 Monitoring Cost Guardrails & Warehouse Tuning

* Assigns a dedicated, low-cost virtual warehouse (e.g., `XSMALL` with 60-second auto-suspend) for monitoring queries.
* Enforces monthly credit caps on background telemetry collection.

### 3.3 Log Retention Policy Manager

* Configures retention windows for historical telemetry logs stored in InterLock internal tables (e.g., 90 days, 365 days, 7 years for SOX compliance).

---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native Implementation | Databricks Unity Catalog | AWS Redshift / Postgres |
| --- | --- | --- | --- |
| **Monitoring Compute** | Dedicated Virtual Warehouse | Serverless SQL Warehouse | Dedicated Query Queue |
| **Telemetry Storage** | InterLock Governance Schema | Unity Catalog Audit Schema | PostgreSQL System Schema |

---

## 5. REST API & Data Schema

```json
{
  "assigned_warehouse": "GOV_MONITORING_WH",
  "monthly_credit_cap": 100,
  "schedules": {
    "rbac_drift": "DAILY_0600",
    "tasks_and_alerts": "EVERY_15M",
    "trust_center": "WEEKLY_SUN"
  },
  "log_retention_days": 365
}

```

---

## 6. Edge Cases & Exception Handling

* **Warehouse Credit Cap Exhaustion:** If background monitoring query costs reach 100% of the allocated credit cap, non-critical heavy queries (e.g., deep Access History JSON parsing) are automatically paused while critical security alerts (e.g., Login Brute-Force) remain active.
