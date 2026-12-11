# Executive Breakdown of Data Governance Features by Tab

## 1. Asset Catalog Tab
* **Management Difficulties Addressed:** Stale documentation; orphaned tables/schemas without clear business owners; unknown database objects created in ad-hoc pipelines; metadata fragmentation across multi-database environments.
* **Core Governance Controls:**
  * **Automated Object Discovery Engine:** Periodically crawls database schemas (`INFORMATION_SCHEMA` / `ACCOUNT_USAGE`) to register new objects and delta changes automatically.
  * **Stewardship Assignment Matrix:** Enforces technical, business, and security owner assignments with automated escalation for orphaned assets.
  * **AI-Assisted Documentation:** Generates draft column and table descriptions from sample data and query context for steward approval.
  * **Business Glossary Linkage:** Maps enterprise business metrics (`ARR`, `Customer Churn`) directly to physical database objects.

## 2. Data Lineage Tab
* **Management Difficulties Addressed:** Opaque dynamic SQL and stored procedure logic; high risk of unannounced breaking schema changes; delayed root-cause analysis when dashboard metrics break; disconnected cross-tool lineage.
* **Core Governance Controls:**
  * **SQL AST Parsing Engine:** Ingests `ACCESS_HISTORY` and `QUERY_HISTORY` to build deterministic, column-level dependency graphs.
  * **Visual Impact Analysis Simulator:** Allows engineers to simulate DDL changes (e.g., dropping a column) to inspect a downstream "blast radius" across models and BI dashboards.
  * **Multi-Tier Lineage Canvas:** Interactive graph canvas supporting System-, Table-, and Column-Level lineage visualization.
  * **Ecosystem Stack Connectors:** Seamlessly merges dbt models and BI tool APIs (Tableau, PowerBI) into a single end-to-end lineage map.

## 3. Quality Metrics Tab
* **Management Difficulties Addressed:** Silent data corruption in production tables; pipeline freshness delays causing stale dashboard reporting; high compute cost overhead from full-table profiling queries; alert fatigue from unprioritized checks.
* **Core Governance Controls:**
  * **Cost-Conscious Sampling Profiler:** Computes statistical distributions (nulls, uniqueness, cardinality) using light-weight sampling and database metadata to minimize compute costs.
  * **Data Product SLA & Circuit Breaking:** Monitors data SLAs and triggers automated table quarantining or alerts when critical metrics fail.
  * **Assertion & Rules Studio:** No-code/low-code rule builder covering Completeness, Uniqueness, Validity, Range, and Timeliness.
  * **Unsupervised Anomaly Detection:** Uses historical baselines to flag volume drops or statistical distribution shifts automatically.

## 4. Sensitivity Labels Tab
* **Management Difficulties Addressed:** Undiscovered PII/PHI/PCI data in staging tables or free-text columns; manual tagging bottlenecks; security policy enforcement drift between documentation and database engines; lack of auditor-ready sensitive data access logs.
* **Core Governance Controls:**
  * **Automated Sensitive Pattern & ML Scanner:** Detects PII, PCI, and PHI using regex patterns and semantic ML models across all database columns.
  * **Native Policy Synchronization Engine:** Automatically applies Snowflake Tags and deploys dynamic masking policies (`CREATE MASKING POLICY`) and Row-Level Security (RLS) directly to the database.
  * **Sensitive Access Audit Trail:** Captures and visualizes every query accessing restricted data, flagging anomalous access patterns or bulk downloads.
  * **Compliance Gap & Audit Reporting:** Generates 1-click compliance mapping reports for GDPR, HIPAA, CCPA, and SOC2 readiness.
