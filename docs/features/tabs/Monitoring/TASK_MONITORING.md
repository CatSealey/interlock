# Specification: Task Monitoring & Workflow Health Tab (Monitoring)

## 1. Executive Overview & Management Pain Points

Snowflake Tasks execute scheduled SQL statements, stored procedures, or complex DAG pipelines. Managing task infrastructure introduces operational friction:

* **Silent Pipeline Failures:** Scheduled tasks failing due to timeout, syntax errors, or warehouse unavailability without notifying data engineering teams.
* **DAG Cascade Disruptions:** A failure in a root task causing downstream child tasks to skip execution, leading to stale reporting data.
* **Overlapping Execution / Warehouse Contention:** Long-running task executions overlapping with subsequent scheduled runs, causing compute warehouse exhaustion and soaring credit burn.
* **Lack of Centralized Execution History:** Standard Snowflake tools require querying task history functions individually per schema rather than offering a unified account-wide dashboard.

This specification details the **Task Monitoring Tab**, providing account-wide DAG visualization, execution latency tracking, failure alerting, and manual task controls.

---

## 2. Tab Architecture & UI Layout

The Task Monitoring Tab consists of 4 main operational modules:

1. **Task Fleet Health & Execution Summary**: Account-wide metrics on task success rates, failure counts, and credit spend.
2. **Interactive DAG & Dependency Graph Visualizer**: Tree view illustrating parent-child task relationships and run status.
3. **Task Failure & Performance Latency Queue**: Filterable roster of failed or long-running tasks.
4. **Task Control & Manual Execution Workbench**: Interface to resume, suspend, or trigger task runs on-demand.

```
+---------------------------------------------------------------------------------------------------+
| [RBAC Drift] [Tasks] [Alerts] [Data Ingestion] [Trust Center] [Access History] [Login History] ...|
+---------------------------------------------------------------------------------------------------+
| TASK FLEET OVERVIEW & METRICS                                                                     |
| Total Tasks: 142   Active Scheduled: 120   Failed (24h): 3 ⚠   Avg Execution Duration: 12.4s      |
| Filter Database: [ ALL v ]   Filter Status: [ Failed / Skipped v ]                                |
+---------------------------------------------------------------------------------------------------+
| TASK EXECUTION & FAILURE QUEUE                                                                    |
| Task Path              | Schedule     | Last Run Time       | Duration  | Error Message / Status  | Action |
| -----------------------+--------------+---------------------+-----------+-------------------------+--------|
| FIN_DB.ETL.TASK_NIGHTLY| USING CRON.. | 2026-08-03 02:00 UTC| 1,240s    | TIMEOUT_EXCEEDED ✗      | [RETRY]|
| HR_DB.STAGE.SYNC_USERS | 30 Mins      | 2026-08-03 14:30 UTC| 4.2s      | SUCCESS ✓               | [PAUSE]|
| SALES.PUBLIC.AGG_DAILY | AFTER TASK.. | 2026-08-03 02:20 UTC| 0s        | CANCELLED_BY_PARENT ⚠   | [RESUME|
+---------------------------------------------------------------------------------------------------+
| TASK DAG GRAPH INSPECTOR (Selected: FIN_DB.ETL.TASK_NIGHTLY)                                      |
| Root Task: TASK_NIGHTLY (FAILED)                                                                  |
|   ├── Child 1: TASK_CALCULATE_BONUS (SKIPPED due to Parent Failure)                                |
|   └── Child 2: TASK_GENERATE_REPORTS (SKIPPED due to Parent Failure)                              |
|                                                                                                   |
| Execution Log: "Statement timed out after 1200 seconds. Warehouse: ETL_WH."                       |
| [ FORCE TRIGGER TASK NOW ] [ RESUME TASK TREE ] [ ADJUST TIMEOUT PARAMETER ]                      |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Account-Wide Task Fleet Discovery

* Ingests task execution history across all databases using `ACCOUNT_USAGE.TASK_HISTORY`.
* Displays real-time status: `SCHEDULED`, `EXECUTING`, `SUCCEEDED`, `FAILED`, `CANCELLED`, `SKIPPED`.

### 3.2 Visual DAG Graph Inspector

* Renders hierarchical directed graphs for multi-tiered task trees (`CREATE TASK ... AFTER <parent_task>`).
* Highlights failure propagation points where parent task crashes cause downstream children to skip.

### 3.3 Task State Control Workbench

* Allows administrators to execute on-demand control commands directly from the UI:
* `ALTER TASK <name> RESUME` / `SUSPEND`
* `EXECUTE TASK <name>` (Immediate manual trigger).



---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native Implementation | Databricks Unity Catalog | AWS Redshift / Postgres |
| --- | --- | --- | --- |
| **Task History** | `ACCOUNT_USAGE.TASK_HISTORY` | Databricks Jobs API (`/jobs/runs/list`) | `pg_cron` / AWS Step Functions |
| **DAG Management** | `AFTER` clause task trees | Databricks Multi-Task Jobs | Airflow / Step Functions DAGs |
| **Manual Execution** | `EXECUTE TASK <name>` | `POST /jobs/run-now` | Trigger Job API |

---

## 5. REST API & Data Schema

```json
{
  "task_name": "FIN_DB.ETL.TASK_NIGHTLY",
  "state": "FAILED",
  "error_code": "100001",
  "error_message": "Statement timed out after 1200 seconds.",
  "duration_seconds": 1240,
  "child_tasks_affected": ["TASK_CALCULATE_BONUS", "TASK_GENERATE_REPORTS"]
}

```

---

## 6. Edge Cases & Exception Handling

* **Serverless Task Credit Spikes:** Monitors credit consumption of serverless tasks and alerts if serverless execution costs exceed traditional virtual warehouse baselines.
