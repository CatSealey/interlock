# Data Lineage Tab - Detailed Governance Features

## Overview
The **Data Lineage** tab provides end-to-end, column-level visibility into how data flows from source ingestion through transformations, intermediate models, and final business intelligence tools. It resolves the difficulties of impact analysis, breaking schema changes, and tracing root causes for data inaccuracies.

---

## 1. Management Difficulties Addressed

* **Opaque Transformation Logic:** Complex nested views, stored procedures, dynamic SQL, and external pipeline scripts make manual lineage tracking impossible.
* **High Risk of Breaking Changes:** Engineers drop or alter table columns without understanding downstream dependencies in BI tools (Tableau, PowerBI) or financial reports.
* **Root-Cause Investigation Delays:** When an executive metric on a dashboard is incorrect, tracing back through dozens of ETL transformations to find the corrupted source takes hours or days.
* **Cross-Tool Lineage Gaps:** Disconnect between database-level lineage (Snowflake views) and orchestration/transformation tools (dbt, Airflow, Fivetran).

---

## 2. Core Governance Features & Workflow

### A. Dynamic Query History & SQL Parsing Engine
* **SQL AST Parser:** Ingests Snowflake `ACCOUNT_USAGE.ACCESS_HISTORY` and `QUERY_HISTORY` to parse SQL Abstract Syntax Trees (AST), building deterministic column-to-column dependency graphs.
* **Stored Procedure & DML Analysis:** Parses `INSERT INTO ... SELECT`, `MERGE`, `CREATE TABLE AS SELECT (CTAS)`, and dynamic SQL to capture non-static transformations.
* **Multi-Engine Parser Readiness:** Designed to parse ANSI SQL, Snowflake dialect, Transact-SQL, and PostgreSQL dialects for future multi-database integrations.

### B. Multi-Tier Lineage Granularity
* **System/Database Level:** Macro-level view of database-to-database and schema-to-schema data movement.
* **Table/View Level:** Micro-level graph showing table dependencies, staging tables, and final gold models.
* **Column-Level Lineage (DLL):** Deepest level showing exact source columns contributing to target columns, including expression transformations (e.g., `CONCAT`, `CASE WHEN`, aggregations).

### C. Visual Impact Analysis Simulator (Pre-DDL Check)
* **What-If Simulation Engine:** Allows engineers to simulate deleting or modifying a column/table before executing DDL.
* **Downstream Radius Report:** Displays all impacted tables, dbt models, scheduled tasks, and connected BI dashboards/reports.
* **Safety Guardrails:** Integrates with CI/CD pipelines via API to fail deployment jobs if critical Tier 1 downstream assets will be broken without migration path.

### D. Ecosystem Connectors & Cross-Tool Stacks
* **dbt Cloud & Core Integration:** Ingests `manifest.json` and `catalog.json` to overlay dbt model transformations, test statuses, and documentation directly onto the lineage nodes.
* **BI Tool Lineage Extenders:** Connects to Tableau, PowerBI, and Looker APIs to complete the lineage graph from database columns to visual report tiles.

---

## 3. Step-by-Step UI Workflow & Configuration

```
Data Governance → Data Lineage
 ├── [Tab] Interactive Graph Canvas (Node-Link Diagram with Column Drill-down)
 ├── [Tab] Impact Analysis Workbench (Simulate Schema Changes & Radius Assessment)
 ├── [Tab] Pipeline Dependency Matrix (Upstream & Downstream Table Trees)
 └── [Tab] Lineage Parsing Logs & Unparsed SQL Diagnostics
```

1. **Select Asset:** Search for any table, view, or column in the graph.
2. **Set Depth & Node Filters:** Toggle between Table-level and Column-level view; filter nodes by Data Quality status or Sensitivity level.
3. **Trace Root Cause:** On a flagged table, click "Trace Upstream" to highlight the exact path and source transformation that introduced anomalous data.
4. **Run Impact Analysis:** Before modifying a column, open the *Impact Analysis Workbench*, select the column, and generate the *Downstream Blast Radius Report*.
