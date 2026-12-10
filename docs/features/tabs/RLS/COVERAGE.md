# Specification: Policy Coverage & Governance Dashboard Tab

## 1. Executive Overview & Management Pain Points

Executive stakeholders, CISOs, and compliance auditors need clear proof that sensitive data is secure. Raw database logs and disjointed policy definitions do not provide a clear picture of compliance posture. Core management pain points include:

* **Blind Spots & Unknown Exposure:** Inability to quantify what percentage of PII/sensitive data across the warehouse is currently unprotected.
* **Auditor Report Generation Overhead:** Weeks spent manually pulling DDL definitions, user grants, and query logs to satisfy SOC2, HIPAA, or GDPR audits.
* **Unmonitored Performance Impact:** Lack of visibility into how RLS/CLS policies affect warehouse performance and credit consumption.
* **Anomalous Access Spikes:** Inability to catch unusual spikes in queries accessing masked or row-restricted data.

This specification details the **Coverage Dashboard Tab**, delivering high-level executive KPIs, automated gap detection, query performance tracking, and one-click auditor report generation.

---

## 2. Tab Architecture & UI Layout

The Coverage Dashboard Tab is organized into 4 primary visualization zones:

1. **Executive Governance Scorecard**: Overall compliance score & policy coverage metrics.
2. **Exposure & Policy Gap Detector**: Catalog of unprotected sensitive assets.
3. **Engine Performance & Credit Monitor**: RLS/CLS query overhead metrics.
4. **Auditor Export & Compliance Report Generator**: One-click PDF/CSV attestation reports.

```
+---------------------------------------------------------------------------------------------------+
|  [RLS Governance]   [CLS Governance]   [Tag-based DDM]   [Policy Review]   [Coverage Dashboard]   |
+---------------------------------------------------------------------------------------------------+
| EXECUTIVE GOVERNANCE SCORECARD                                                                    |
| +-------------------------+ +-------------------------+ +-------------------------+               |
| | OVERALL PROTECTION SCORE| | SENSITIVE COLUMN COVERAGE| | RLS PROTECTED TABLES    |               |
| |       94.2% [ A ]       | |   1,840 / 1,920 (95.8%) | |    142 / 150 (94.6%)    |               |
| +-------------------------+ +-------------------------+ +-------------------------+               |
+---------------------------------------------------------------------------------------------------+
| UNPROTECTED SENSITIVE ASSETS (POLICY GAPS DETECTED: 8)                                            |
| [ Filter by Engine: All v ] [ Filter by Severity: High v ]                                        |
| Table / Column                  | Detected Type | Sensitivity | Recommended Action                |
| --------------------------------+---------------+-------------+---------------------------------- |
| SALES_DB.PUBLIC.LEADS.PHONE_NO  | PII (Phone)   | High        | [ + Apply Tag GOV.PII_TYPE='PHONE']|
| HR_DB.FINANCE.BONUS.AMOUNT      | Financial     | Medium      | [ + Create CLS Masking Policy ]   |
+---------------------------------------------------------------------------------------------------+
| REAL-TIME POLICY OVERHEAD & ANOMALY MONITORING                                                    |
| Avg Query Latency Impact: +4.2%  | Snowflake Credit Overhead: ~12.4 Credits/Month                   |
| Anomalous Access Attempts (Last 24h): 3 Blocked unauthorized row access attempts                  |
|                                                                                                   |
| EXPORT AUDITOR COMPLIANCE PACK                                                                    |
| Framework: [ SOC2 Type II v ]  Format: [ Detailed PDF Report v ]   [ GENERATE AUDIT PACKET ]      |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Executive Protection Scorecard & Metrics

Calculates an aggregate **Governance Protection Score (0-100%)** based on:

* **Tagged Asset Coverage:** `% of classified sensitive columns bound to an active masking policy.`
* **Table Isolation Coverage:** `% of high-risk multi-tenant tables protected by RLS.`
* **Attestation Currency:** `% of policies re-certified within their mandatory review cycle.`

### 3.2 Automated Policy Gap & Exposure Detector

* Continuously queries Snowflake `ACCOUNT_USAGE` metadata and system views.
* Automatically flags:
* Columns profiled as PII that lack both Tags and CLS Masking.
* Multi-tenant tables with `CUSTOMER_ID` or `TENANT_ID` columns lacking RLS policies.
* Policies in `DRAFT` state for longer than 14 days without deployment.



### 3.3 Query Overhead & Credit Usage Analytics

* Tracks the compute overhead incurred by policy evaluations:
* Compares execution time of queries touching RLS/CLS tables against historical baseline unmasked queries.
* Calculates estimated Snowflake credit usage attributable to policy subqueries.



### 3.4 One-Click Auditor Compliance Report Generator

* Generates downloadable, audit-ready compliance packages formatted for specific regulatory frameworks (**SOC2**, **HIPAA**, **GDPR**, **ISO 27001**, **PCI-DSS**).
* Includes:
* Active policy roster & binding matrices.
* Complete change history and approval sign-offs for the audit period.
* List of exceptions, break-glass events, and denied query access attempts.



---

## 4. Multi-Database Abstraction Layer

| Dashboard Metric | Snowflake Metric Source | Databricks Metric Source |
| --- | --- | --- |
| **Object Inventory** | `SNOWFLAKE.ACCOUNT_USAGE.TABLES` | `system.information_schema.tables` |
| **Policy Bindings** | `SNOWFLAKE.ACCOUNT_USAGE.POLICY_REFERENCES` | `system.information_schema.column_masks` |
| **Access Audit** | `SNOWFLAKE.ACCOUNT_USAGE.ACCESS_HISTORY` | `system.access.audit` |

---

## 5. REST API & Data Schema

### Coverage Metrics Summary Schema (`JSON`)

```json
{
  "timestamp": "2026-08-03T12:00:00Z",
  "governance_score": 94.2,
  "metrics": {
    "total_sensitive_columns": 1920,
    "protected_sensitive_columns": 1840,
    "cls_coverage_pct": 95.8,
    "total_multi_tenant_tables": 150,
    "rls_protected_tables": 142,
    "rls_coverage_pct": 94.6,
    "unattested_policies_count": 3
  },
  "detected_gaps": [
    {
      "gap_id": "GAP-102",
      "asset_path": "SALES_DB.PUBLIC.LEADS.PHONE_NO",
      "detected_type": "PII_PHONE",
      "severity": "HIGH",
      "recommendation": "APPLY_TAG_GOV_PII_PHONE"
    }
  ]
}

```

---

## 6. Edge Cases & Exception Handling

* **Missing Telemetry Permissions:** If the app service account lacks `IMPORTED PRIVILEGES` on `SNOWFLAKE.ACCOUNT_USAGE`, the dashboard displays clear setup instructions without crashing.
* **Multi-Cloud Aggregation:** For hybrid setups, the dashboard normalizes metrics from Snowflake, Databricks, and BigQuery into a unified overall compliance percentage score.
