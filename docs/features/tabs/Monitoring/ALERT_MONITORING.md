# Specification: Alert Monitoring & Trigger Health Tab (Monitoring)

## 1. Executive Overview & Management Pain Points

Snowflake Alerts (`CREATE ALERT`) evaluate condition SQL queries on a schedule and execute action SQL statements (e.g., sending email/webhooks) when thresholds are met. Managing alert infrastructure presents several operational difficulties:

* **Silent Alert Failure:** Alerts failing due to underlying schema changes or syntax errors without triggering notifications about their own failure.
* **Notification Fatigue:** Poorly configured alert conditions firing continuously every minute, spamming Slack or security channels.
* **Misconfigured Trigger Conditions:** Conditions that evaluate to `TRUE` unexpectedly due to missing `NULL` handling or wrong timestamp comparisons.
* **Lack of Centralized Execution Metrics:** Difficulty assessing whether alerts are executing successfully and within expected SLA windows.

This specification details the **Alert Monitoring Tab**, providing centralized tracking of all Snowflake alert objects, execution history profiling, payload inspection, and alert testing.

---

## 2. Tab Architecture & UI Layout

The Alert Monitoring Tab features 4 primary operational zones:

1. **Alert Fleet Summary & Health Index**: Account-level count of active, suspended, and failing alerts.
2. **Alert Execution & Failure Roster**: Detailed log of recent alert condition evaluations and action executions.
3. **Alert Payload & Condition Inspector**: Inspection portal showing condition SQL, action DDL, and last evaluation result.
4. **Interactive Alert Test Workbench**: Interface to test alert conditions and fire manual test payloads.

```
+---------------------------------------------------------------------------------------------------+
| [RBAC Drift] [Tasks] [Alerts] [Data Ingestion] [Trust Center] [Access History] [Login History] ...|
+---------------------------------------------------------------------------------------------------+
| ALERT FLEET HEALTH OVERVIEW                                                                       |
| Total Alerts: 28   Active Monitored: 24   Suspended: 3   Failing Execution: 1 ⚠                   |
| Filter Database: [ ALL v ]   Filter Action Status: [ Failed / Error v ]                           |
+---------------------------------------------------------------------------------------------------+
| ALERT OBJECT ROSTER & EXECUTION HISTORY                                                           |
| Alert Path               | Schedule | Condition Status | Action Execution | Last Evaluated | Action|
| -------------------------+----------+------------------+------------------+----------------+-------|
| GOV_DB.ALERTS.CREDIT_CAP | 1 Hour   | TRIGGERED (TRUE) | SUCCESS ✓        | 10 mins ago    | [PAUSE|
| SEC_DB.ALERTS.UNAUTH_IP  | 5 Mins   | CLEARED (FALSE)  | SKIPPED (No-Op)  | 2 mins ago     | [TEST]|
| FIN_DB.ALERTS.STALE_PIPE | 12 Hours | ERROR ✗          | FAILED ✗         | 1 hour ago     | [FIX] |
+---------------------------------------------------------------------------------------------------+
| ALERT INSPECTOR WORKBENCH (Selected: FIN_DB.ALERTS.STALE_PIPE)                                    |
| Condition SQL: `SELECT COUNT(*) FROM PIPE_HISTORY WHERE STATUS = 'STALLED' > 0`                   |
| Error: "Object `PIPE_HISTORY` does not exist or invalid privileges."                              |
| Action SQL: `CALL SYSTEM$SEND_EMAIL('GOV_NOTIFY', 'admin@co.com', 'Pipe Stalled', ...)`           |
|                                                                                                   |
| [ TEST ALERT CONDITION SQL ] [ RESUME ALERT ] [ SUSPEND ALERT ]                                   |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Account-Wide Alert Discovery & Telemetry

* Ingests alert execution metadata using `ACCOUNT_USAGE.ALERT_HISTORY`.
* Tracks condition evaluation results (`TRIGGERED`, `CLEARED`, `FAILED`) and action execution status (`SUCCESS`, `FAILED`, `CANCELLED`).

### 3.2 Alert Condition Tester

* Renders and executes the alert's condition SQL query in a dry-run sandbox to verify syntax correctness and output values without triggering downstream notifications.

### 3.3 Alert State Lifecycle Control

* Allows 1-click execution of alert state commands:
* `ALTER ALERT <name> RESUME` / `SUSPEND`
* `ALTER ALERT <name> MODIFY CONDITION ...`



---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native Implementation | Databricks Unity Catalog | AWS Redshift / Postgres |
| --- | --- | --- | --- |
| **Alert Object** | `CREATE ALERT` | Databricks SQL Alerts API | AWS CloudWatch Alarms / EventBridge |
| **History Tracking** | `ACCOUNT_USAGE.ALERT_HISTORY` | Alert Execution History API | CloudWatch Alarm History |

---

## 5. REST API & Data Schema

```json
{
  "alert_name": "FIN_DB.ALERTS.STALE_PIPE",
  "schedule": "12 Hours",
  "condition_result": "ERROR",
  "action_result": "FAILED",
  "error_message": "Object PIPE_HISTORY does not exist.",
  "last_evaluation_timestamp": "2026-08-03T15:00:00Z"
}

```

---

## 6. Edge Cases & Exception Handling

* **Notification Webhook Rate Limiting:** Detects if downstream webhooks (e.g., Slack/Teams) are returning HTTP 429 (Too Many Requests) errors and automatically applies exponential backoff buffering.
