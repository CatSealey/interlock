# Specification: Data Ingestion & Pipeline Health Tab (Monitoring)

## 1. Executive Overview & Management Pain Points

Continuous data ingestion pipelines (Snowpipe, Streaming Ingestion, Kafka Connectors) feed real-time data platforms. Governing data ingestion involves major operational difficulties:

* **Silent Ingestion Halts:** Snowpipe files stalling in S3/GCS stages due to expired IAM credentials or malformed JSON payloads without throwing hard errors.
* **Uncontrolled Credit Burn:** Snowpipe virtual warehouses burning excessive credits processing millions of microscopic files instead of optimized file batches.
* **Pipe Configuration Drift:** Mismatches between stage definitions, file formats, and target table schemas following upstream application deployments.
* **Lack of Pipeline File-Level Lineage:** Difficulty tracing why a specific raw data file failed to load into the target table.

This specification details the **Data Ingestion Tab**, tracking Snowpipe health, ingestion error rates, credit consumption, and file-level load status.

---

## 2. Tab Architecture & UI Layout

The Data Ingestion Tab consists of 4 primary operational zones:

1. **Ingestion Fleet Health Summary**: Real-time throughput (GB/hour), active pipes, and error rate metrics.
2. **Snowpipe Status & Error Roster**: Detailed catalog of active pipes, execution states, and error counts.
3. **Pipe File Load History & Error Log**: Granular file-by-file load status inspection.
4. **Pipe Configuration & Credit Burn Inspector**: Compute cost attribution and parameter tuning.

```
+---------------------------------------------------------------------------------------------------+
| [RBAC Drift] [Tasks] [Alerts] [Data Ingestion] [Trust Center] [Access History] [Login History] ...|
+---------------------------------------------------------------------------------------------------+
| INGESTION FLEET OVERVIEW                                                                          |
| Total Managed Pipes: 18   Active Running: 16   Stalled / Error: 2 ⚠   Ingestion Rate: 12.4 GB/h  |
| Filter Database: [ RAW_STAGE_DB v ]   Filter Status: [ Errors / Stalled v ]                       |
+---------------------------------------------------------------------------------------------------+
| SNOWPIPE STATUS ROSTER                                                                            |
| Pipe Name                | Target Table           | Status   | Files Loaded (24h) | Errors (24h) | Credits|
| -------------------------+------------------------+----------+--------------------+--------------+--------|
| RAW_DB.PIPES.PIPE_EVENTS | RAW_DB.PUBLIC.EVENTS   | RUNNING  | 142,000            | 0            | 14.2 CR|
| RAW_DB.PIPES.PIPE_LOGS   | RAW_DB.PUBLIC.APP_LOGS | STALLED⚠ | 0 (Last 6 hours)   | 42 ✗         | 0.0 CR |
+---------------------------------------------------------------------------------------------------+
| PIPE FILE LOAD FORENSICS (Selected: RAW_DB.PIPES.PIPE_LOGS)                                       |
| Stage Path: `@RAW_DB.STAGES.S3_APP_LOGS/2026/08/03/`                                               |
| Error: "JSON parsing error at character 142: Invalid UTF-8 encoding."                             |
| Failed File: `app_log_20260803_0912.json.gz`                                                      |
|                                                                                                   |
| [ RE-SCHEDULE PIPE LOAD ] [ PURGE BAD FILE FROM STAGE ] [ PAUSE PIPE ]                            |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Account-Wide Snowpipe Discovery

* Ingests pipe execution telemetry using `ACCOUNT_USAGE.PIPE_USAGE_HISTORY` and `SNOWFLAKE.ACCOUNT_USAGE.COPY_HISTORY`.
* Tracks real-time status (`RUNNING`, `PAUSED`, `STALLED`, `STOPPED`).

### 3.2 File-Level Load Error Forensics

* Captures exact file names, stage locations, row counts, and parse error descriptions for failed ingestion attempts.

### 3.3 Pipe Lifecycle Control

* Allows 1-click execution of pipe control commands:
* `ALTER PIPE <name> REFRESH`
* `ALTER PIPE <name> SET PIPE_EXECUTION_PAUSED = TRUE / FALSE`



---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native Implementation | Databricks Unity Catalog | AWS Redshift / Postgres |
| --- | --- | --- | --- |
| **Ingestion Engine** | Snowpipe / Snowpipe Streaming | Auto Loader / Delta Live Tables | Redshift Auto-Copy / AWS Glue |
| **Load History** | `ACCOUNT_USAGE.COPY_HISTORY` | Event Log API (`read_stream`) | `sys_load_history` |

---

## 5. REST API & Data Schema

```json
{
  "pipe_name": "RAW_DB.PIPES.PIPE_LOGS",
  "status": "STALLED",
  "failed_file": "s3://my-bucket/logs/app_log_20260803_0912.json.gz",
  "error_message": "JSON parsing error: Invalid UTF-8 encoding.",
  "error_count_24h": 42
}

```

---

## 6. Edge Cases & Exception Handling

* **S3 Bucket Access Key Expiration:** Identifies when pipe failures are caused by cloud IAM permission denials (`HTTP 403 Access Denied`) and raises critical infrastructure alerts.
