# Quality Metrics Tab - Detailed Governance Features

## Overview
The **Quality Metrics** tab enables automated data quality profiling, assertion testing, freshness monitoring, and anomaly detection. It mitigates the financial and operational risks caused by silent data corruption, delayed data loads, and broken business reporting.

---

## 1. Management Difficulties Addressed

* **Silent Data Corruption:** Invalid values, unexpected nulls, or duplicate records entering production tables without throwing hard database execution errors.
* **Pipeline Delays & Freshness Breach:** Out-dated dashboards caused by delayed batch loads without automated alert systems notifying business users.
* **Compute Cost Overhead of Quality Profiling:** Traditional data profiling queries running `COUNT(DISTINCT)` or `MIN/MAX` over billion-row tables can incur massive Snowflake compute charges.
* **Uncoordinated Alert Fatigue:** Too many raw alerts sent to engineers without severity classification, leading to missed critical data incidents.

---

## 2. Core Governance Features & Workflow

### A. Cost-Conscious Sampling & Dynamic Profiling Engine
* **Incremental & Sampled Profiling:** Uses Snowflake `TABLE_SAMPLE` or metadata stats (`ROW_COUNT`, `LAST_ALTERED`, `BYTES`) to compute baseline metrics without scanning entire datasets.
* **Automated Metric Baselining:** Tracks historical distributions over time (Volume, Null %, Uniqueness %, Cardinality, Distribution Shift) and calculates moving standard deviations.
* **Unsupervised Anomaly Detection:** Flags statistical outliers (e.g., table row count dropped by 40% compared to typical Tuesday loads) without requiring manual threshold setup.

### B. Custom Assertion Engine & Quality Rules
* **No-Code / Low-Code Rule Builder:** Create rules across 6 core data quality dimensions:
  1. **Completeness:** Null count / percentage thresholds.
  2. **Uniqueness:** Primary key duplication checks.
  3. **Validity:** Regex pattern validation (email formats, phone numbers, zip codes).
  4. **Accuracy & Range:** Numerical bounds (`AMOUNT > 0`, `AGE BETWEEN 0 AND 120`).
  5. **Consistency:** Referencing cross-table foreign key integrity.
  6. **Freshness & Timeliness:** Maximum allowed hours since last row insertion (`MAX(created_at)`).

### C. Data Quality Incident & SLA Management
* **Data Product SLA Tracking:** Define Service Level Agreements (SLAs) for critical assets (e.g., "Gold Sales Fact must update by 06:00 AM UTC daily with <0.01% nulls").
* **Automated Table Quarantining / Circuit Breaking:** InterLock can execute automated DDL/DML actions (e.g., updating a table comment to `STATUS: DEGRADED` or revoking read privileges on raw staging) when critical SLA checks fail.
* **Incident Lifecycle Workflow:** Automatic ticket creation (Jira, ServiceNow, Slack, PagerDuty) with assignment, root-cause tagging, and resolution SLA tracking.

### D. Multi-Database Unified Telemetry
* Integrates native database quality tools (dbt tests, Snowflake Data Quality functions / Great Expectations) into a single, unified scoring telemetry view across heterogeneous storage systems.

---

## 3. Step-by-Step UI Workflow & Configuration

```
Data Governance → Quality Metrics
 ├── [Tab] Data Quality Dashboard (Aggregated pass/fail rates across domains)
 ├── [Tab] Rules & Assertions Studio (Create & deploy custom SQL quality rules)
 ├── [Tab] Anomaly Detection Feed (AI detected volume and distribution spikes)
 └── [Tab] Incidents & SLA Monitor (Active quality alerts, tickets, & quarantine status)
```

1. **Set Quality Baseline:** Select a dataset and enable *Auto-Profiling*. InterLock calculates 30-day baseline statistical distributions.
2. **Define SLA & Rules:** Add custom business assertions using the *Rules Studio* (e.g., `TOTAL_PRICE >= 0`).
3. **Monitor & Alert:** Automated schedules run checks post-ETL load. Anomaly detection flags statistical deviations.
4. **Remediate Incident:** On failure, InterLock logs an Incident, alerts the team on Slack with query context, and optionally triggers a pipeline circuit breaker.
