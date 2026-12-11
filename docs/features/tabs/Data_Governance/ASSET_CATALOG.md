# Asset Catalog Tab - Detailed Governance Features

## Overview
The **Asset Catalog** tab provides a centralized, searchable inventory of all data assets across Snowflake accounts and future connected databases. It solves the critical governance challenge of data fragmentation, unknown database objects, missing business context, and unassigned data ownership.

---

## 1. Management Difficulties Addressed

* **Stale & Missing Metadata:** Data teams create tables/views faster than documentation can be manually updated, leading to "dark data" and low trust in analytics.
* **Orphaned Objects & Lack of Stewardship:** Unassigned database objects with no clear business owner or technical lead responsible for lifecycle, security, and quality.
* **Schema Drift & Unannounced Changes:** Upstream schema changes (column additions, deletions, type changes) breaking downstream dashboards without warning.
* **Multi-Engine Governance Fragmentation:** Managing metadata across multiple Snowflake accounts or heterogenous database engines (Postgres, Databricks, BigQuery) leads to siloed documentation.

---

## 2. Core Governance Features & Workflow

### A. Automated Object Discovery & Auto-Cataloging
* **Metadata Crawler Engine:** Periodically scans database information schemas (`INFORMATION_SCHEMA`, `ACCOUNT_USAGE.TABLES`, `ACCOUNT_USAGE.COLUMNS`) to auto-discover newly created databases, schemas, tables, views, external stages, and materialized views.
* **Delta Change Detection:** Identifies newly created, modified, or dropped objects since the last sync window and highlights them in the "Unverified Assets" inbox.
* **Multi-Database Provider Abstraction:** Built on a decoupled connector architecture that abstracts Snowflake objects (`ACCOUNT.DATABASE.SCHEMA.TABLE`) while supporting generic SQL metadata models (`CATALOG.SCHEMA.TABLE`) for upcoming connectors (Postgres, Databricks, BigQuery).

### B. Business Glossary & Stewardship Assignment Engine
* **Business Glossary Mapping:** Links technical table/column names to standardized enterprise business terms (e.g., `ARR`, `LTV`, `Churn Rate`, `Active Subscriber`).
* **Stewardship Matrix:** Enforces primary and secondary ownership assignment for every asset:
  * **Technical Owner:** Engineer or team responsible for pipeline and DDL.
  * **Business Owner:** Business unit leader responsible for definition and data utility.
  * **Security Steward:** Compliance officer responsible for sensitivity classification.
* **Unassigned Asset Escalation:** Automated alerts to domain admins when assets remain unassigned >7 days after creation.

### C. AI/LLM-Assisted Documentation & Auto-Description
* **Automated Column Description Generator:** Uses column sample statistics, naming conventions, and query execution context to generate proposed descriptions for un-documented columns.
* **Human-in-the-Loop Verification Workflow:** Proposed AI descriptions enter a draft state requiring 1-click approval or edit by the assigned Technical Owner before publishing.
* **Bulk Tagging & Documentation Import:** Supports CSV/YAML import and export to sync metadata with dbt `schema.yml` or external catalogs.

### D. Asset Lifecycle & Freshness Tracking
* **Usage & Popularity Index:** Computes asset utility scores based on query execution frequency, distinct querying users, and downstream BI dashboard references (`ACCOUNT_USAGE.QUERY_HISTORY` & `ACCESS_HISTORY`).
* **Deprecation & Sunset Workflow:**
  * Allows stewards to mark assets as **Deprecated** with an explicit sunset target date and recommended replacement asset.
  * In-App & Email alerts sent automatically to users who queried the deprecated asset within the last 30 days.

---

## 3. Step-by-Step UI Workflow & Configuration

```
Data Governance → Asset Catalog
 ├── [Tab] Asset Explorer (Filter by Database, Domain, Tier, Stewardship Status)
 ├── [Tab] Business Glossary (Enterprise terms & metric definitions)
 ├── [Tab] Unverified & Orphaned Inbox (Newly discovered objects needing stewards)
 └── [Tab] Schema Drift Logs (Recent DDL changes across tracked databases)
```

1. **Discover & Catalog:** Crawlers automatically register new objects. Unassigned assets land in the *Orphaned Inbox*.
2. **Assign Stewardship:** Domain Lead receives notification to assign Technical and Business Owners.
3. **Enrich Metadata:** Technical Owner approves auto-generated descriptions, links Glossary terms, and sets Data Tier (Tier 1 Critical, Tier 2 Operational, Tier 3 Ad-hoc).
4. **Publish & Maintain:** Asset becomes searchable in global catalog; schema drift triggers automatic re-review.
