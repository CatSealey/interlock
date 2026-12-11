# Specification: Access History & Data Lineage Tab (Monitoring)

## 1. Executive Overview & Management Pain Points

Snowflake's **Access History** (`ACCOUNT_USAGE.ACCESS_HISTORY`) tracks read and write data access down to the column level, including underlying base tables accessed through database views. Governing access history presents severe challenges:

* **Auditing Complex Views:** Users querying database views without security teams knowing which underlying physical tables and sensitive PII columns were actually read.
* **Massive Log Volume & Query Latency:** Querying raw `ACCESS_HISTORY` JSON objects directly in Snowflake is extremely slow and burns high virtual warehouse compute credits.
* **Data Exfiltration Investigation:** Difficulty answering auditor questions like: *"Which exact user exported sensitive credit card numbers from the database in the last 30 days?"*
* **Column-Level Lineage Tracking:** Tracing how data flows from staging tables into reporting views and downstream BI tools.

This specification details the **Access History Tab**, offering optimized column-level access inspection, interactive lineage visualizers, and data exfiltration forensics.

---

## 2. Tab Architecture & UI Layout

The Access History Tab consists of 4 primary operational zones:

1. **Access History Search & Filter Panel**: High-performance search by user, table, column, or sensitivity tag.
2. **Column-Level Read/Write Audit Log**: Detailed log of user queries resolving underlying base objects.
3. **Interactive Object Lineage Graph**: Visual tree mapping data flow from base tables through views to user queries.
4. **Data Exfiltration Forensics Workbench**: Highlighting bulk data reads and `COPY INTO @stage` unloads.

```
+---------------------------------------------------------------------------------------------------+
| [RBAC Drift] [Tasks] [Alerts] [Data Ingestion] [Trust Center] [Access History] [Login History] ...|
+---------------------------------------------------------------------------------------------------+
| ACCESS HISTORY SEARCH & COLUMN AUDIT                                                              |
| Target Object: [ FIN_DB.PAYOUTS.SSN v ]   User Filter: [ ALL v ]   Timeframe: [ Past 7 Days v ]    |
| Total Read Events: 1,420   PII Column Accesses: 88 (CONFIDENTIAL)   Bulk Exports: 1 ⚠             |
+---------------------------------------------------------------------------------------------------+
| COLUMN ACCESS EVENT AUDIT LOG                                                                     |
| Timestamp (UTC)   | User Name    | Executing Role  | Object Accessed    | Base Columns Read  | Vol|
| ------------------+--------------+-----------------+--------------------+--------------------+----|
| 2026-08-03 14:10  | D_ANALYST    | ROLE_ANALYTICS  | V_MONTHLY_PAYOUTS  | PAYOUTS.SSN (PII)  | 140|
| 2026-08-03 11:22  | ETL_SERVICE  | ROLE_ETL        | STAGE_EMPLOYEES    | EMP.SALARY         | 10k|
+---------------------------------------------------------------------------------------------------+
| OBJECT LINEAGE GRAPH INSPECTOR (Selected Query by: D_ANALYST)                                     |
| Query Text: `SELECT * FROM V_MONTHLY_PAYOUTS WHERE MONTH = 'JULY'`                                |
|                                                                                                   |
| Lineage Flow:                                                                                     |
| [ Base Table: FIN_DB.PAYOUTS.RECORDS ] (Contains: SSN, SALARY)                                     |
|         │                                                                                         |
|         ▼                                                                                         |
| [ Secure View: V_MONTHLY_PAYOUTS ]                                                                |
|         │                                                                                         |
|         ▼                                                                                         |
| [ Executed Query by: D_ANALYST ] ---> Output: 140 Rows Returned                                   |
|                                                                                                   |
| [ EXPORT ACCESS EVIDENCE FOR AUDIT ] [ INSPECT USER ACCESS PERMISSIONS ]                          |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 High-Performance Column-Level Audit Search

* Parses Snowflake `ACCOUNT_USAGE.ACCESS_HISTORY` JSON payloads (`direct_objects_accessed`, `base_objects_accessed`, `columns_accessed`).
* Provides instant search by column name (e.g., `SSN`, `CREDIT_CARD`), identifying every user who accessed that field even through nested views.

### 3.2 Visual Object Lineage Graph

* Renders visual graphs mapping the flow of data from underlying physical tables through intermediate views to the final executing query.

### 3.3 Data Exfiltration Alerting

* Flags suspicious access patterns:
* Users reading >100,000 rows of sensitive PII columns in a single query.
* Usage of `COPY INTO @stage` or `UNLOAD` commands on sensitive tables.



---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native Implementation | Databricks Unity Catalog | AWS Redshift / Postgres |
| --- | --- | --- | --- |
| **Access History** | `ACCOUNT_USAGE.ACCESS_HISTORY` | Unity Catalog System Lineage Tables | Redshift `stl_query` / `sys_query_history` |
| **Column Lineage** | Base Column Resolution JSON | System Table Lineage (`system.lineage`) | Redshift Column Lineage System Tables |

---

## 5. REST API & Data Schema

```json
{
  "query_id": "01a8842f-0000-1201-0000-000012345678",
  "user_name": "D_ANALYST",
  "executing_role": "ROLE_ANALYTICS",
  "view_accessed": "FIN_DB.PUBLIC.V_MONTHLY_PAYOUTS",
  "base_table_accessed": "FIN_DB.PAYOUTS.RECORDS",
  "base_columns_read": ["SSN", "SALARY"],
  "rows_produced": 140
}

```

---

## 6. Edge Cases & Exception Handling

* **Access History Latency Buffer:** Snowflake `ACCESS_HISTORY` can experience up to 3 hours of ingestion lag. The UI clearly displays the latency timestamp to manage auditor expectations.

