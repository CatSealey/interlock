# TODO: Data Governance

> Status key: `[✓]` complete in the React/FastAPI version · `[➔]` partially done · `[ ]` not started

> Last updated: 10/08/2026

## Phase 1: Basic Features (MVP)

### 1. Database Schema, Data Models & Core APIs (FastAPI)
- [ ] **Data Models & Schemas (Pydantic / SQLAlchemy)**
  - [ ] Define Pydantic request/response models for all 5 sub-tabs: Asset Catalog, Data Lineage, Sensitivity Labels, Quality Metrics, and Audit Logs.
  - [ ] Create database models for local governance metadata (`GOV_ASSETS`, `GOV_STEWARDSHIP`, `GOV_LINEAGE_NODES`, `GOV_SENSITIVITY_TAGS`, `GOV_QUALITY_RULES`, `GOV_AUDIT_LOGS`).
- [ ] **Core Governance Engine & Base Functions**
  - [ ] Build basic Metadata Crawler Engine for automated object discovery (`INFORMATION_SCHEMA`).
  - [ ] Build basic SQL AST parser for static table/view dependency extraction.
  - [ ] Build Regex pattern matcher for identifying basic PII (SSNs, emails, credit cards).
  - [ ] Build basic Data Profiler calculating null counts, row counts, and freshness metrics.
  - [ ] Build Audit Telemetry Log Ingestion engine for database access and session events.
- [ ] **Core API Endpoints (`/api/v1/governance/...`)**
  - [ ] **Asset Catalog (`/catalog`):** Fetch catalog inventory, filter by domain/tier, and update stewardship assignments.
  - [ ] **Data Lineage (`/lineage`):** Fetch dependency graphs at table/view levels and return node connections.
  - [ ] **Sensitivity Labels (`/sensitivity`):** Fetch classified columns queue, confirm tags, and trigger masking policy deployments.
  - [ ] **Quality Metrics (`/quality`):** List baseline metrics, run assertions, and view pass/fail test results.
  - [ ] **Audit Logs (`/audit`):** Query filtered audit event streams, severity levels, and event deep-dives.

### 2. Tab Shells & Core UI Components (React)
- [ ] **Tab Navigation Shell**
  - [ ] Construct primary navigation bar to switch between Asset Catalog, Data Lineage, Sensitivity Labels, Quality Metrics, and Audit Logs.
- [ ] **Sub-Tab 1: Asset Catalog UI**
  - [ ] Asset Explorer grid, Business Glossary list, and Unverified/Orphaned Assets Inbox.
  - [ ] Asset Detail & Stewardship Assignment Workbench.
- [ ] **Sub-Tab 2: Data Lineage UI**
  - [ ] Interactive Node-Link Graph Canvas with zoom/pan and node filters.
  - [ ] Impact Analysis Workbench drawer.
- [ ] **Sub-Tab 3: Sensitivity Labels UI**
  - [ ] Discovery & Classification Inbox, Taxonomy Manager, and Policy Studio.
- [ ] **Sub-Tab 4: Quality Metrics UI**
  - [ ] Data Quality Summary Dashboard, Rules & Assertions Studio, and Incident Feed.
- [ ] **Sub-Tab 5: Audit Logs UI**
  - [ ] Audit Stream & Event Metrics summary bar.
  - [ ] Real-Time Unified Audit Event Stream table & Event Inspector drawer.

### 3. Native Engine Driver (Single Engine - Snowflake)
- [ ] Implement Snowflake Native Governance Adapter:
  - [ ] Read metadata schema and usage views (`ACCOUNT_USAGE.TABLES`, `COLUMNS`, `ACCESS_HISTORY`, `QUERY_HISTORY`).
  - [ ] Execute Snowflake Tag DDL (`ALTER TABLE ... SET TAG`) and Dynamic Masking DDL (`CREATE / ALTER MASKING POLICY`).
  - [ ] Read Audit & Security Log Views (`ACCOUNT_USAGE.LOGIN_HISTORY`, `QUERY_HISTORY`, `SESSIONS`).

---

## Phase 2: Advanced Features, Guardrails & Integration

### 1. Multi-Database Abstraction Layer (FastAPI Engine Adapters)
- [ ] Abstract metadata cataloging, lineage parsing, classification, quality profiling, and audit logging behind a unified engine adapter interface.
- [ ] **Databricks Unity Catalog Adapter:**
  - [ ] Implement Unity Catalog Metastore APIs, system lineage tables (`system.access.lineage`), and Unity Catalog Column Masks.
  - [ ] Implement System Audit Tables (`system.access.audit`).
- [ ] **AWS Redshift / PostgreSQL Adapter:**
  - [ ] Implement `pg_catalog` discovery, query log parsing, and security label bindings.
  - [ ] Implement `sys_connection_log` and `pg_audit` ingestion drivers.

### 2. Sub-Tab 1: Asset Catalog Advanced Enhancements
- [ ] **AI/LLM-Assisted Column Description Generator:**
  - [ ] Sample column stats and query contexts to propose descriptions with a Human-in-the-Loop approval workflow.
- [ ] **Usage & Popularity Index:**
  - [ ] Compute utility scores based on query execution frequency and distinct users from `QUERY_HISTORY`.
- [ ] **Deprecation & Sunset Workflow:**
  - [ ] Flag assets as Deprecated with target sunset dates and send automated notification alerts to recent querying users.

### 3. Sub-Tab 2: Data Lineage Advanced Enhancements
- [ ] **Column-Level Lineage (DLL) Parser:**
  - [ ] Advanced AST evaluation for non-static transformations (`INSERT INTO`, `MERGE`, `CTAS`, expression dependencies).
- [ ] **Visual Impact Analysis Simulator (Pre-DDL Check):**
  - [ ] What-if simulation engine rendering downstream radius reports before executing breaking column DDL.
- [ ] **Ecosystem Lineage Extenders:**
  - [ ] Ingest dbt `manifest.json` and BI tool APIs (Tableau, PowerBI, Looker) to extend lineage from source to report tile.

### 4. Sub-Tab 3: Sensitivity Labels Advanced Enhancements
- [ ] **ML Semantic Classifier:**
  - [ ] Use NLP context embeddings to detect cryptic or non-standard sensitive column names.
- [ ] **Dynamic Data Masking & Row-Level Security (RLS) Studio:**
  - [ ] Central policy editor deploying SQL mask functions and row entitlement filters mapped to user roles.
- [ ] **Sensitive Access Telemetry & Auditor-Ready Reports:**
  - [ ] Track queries hitting tagged PII columns and generate 1-click compliance export packages (GDPR, HIPAA, SOC2).

### 5. Sub-Tab 4: Quality Metrics Advanced Enhancements
- [ ] **Unsupervised Anomaly Detection Engine:**
  - [ ] Auto-calculate moving standard deviations over historical table volumes and flag statistical outliers without manual threshold setup.
- [ ] **Circuit Breaking & Table Quarantining:**
  - [ ] Automatically execute quarantine actions (set table comment to `STATUS: DEGRADED` or revoke read privileges) on critical SLA failure.
- [ ] **Incident Lifecycle Integration:**
  - [ ] Auto-create tickets (Jira, ServiceNow, Slack, PagerDuty) with query context and resolution SLA tracking.

### 6. Sub-Tab 5: Audit Logs Advanced Enhancements
- [ ] **Real-Time SIEM Streaming Pipeline:**
  - [ ] Outbound Webhook, S3, and GCS streaming pipelines for delivery of security logs to Splunk, Datadog, and Azure Sentinel.
- [ ] **Audit Burst Aggregation & Noise Suppression:**
  - [ ] Deduplication algorithms to collapse high-volume login/query failure bursts into single alert summaries.

---

## Phase 3: Testing & Quality Assurance

- [ ] **Backend Unit & Integration Tests (pytest)**
  - [ ] Test SQL AST parsing accuracy across complex nested views and CTEs.
  - [ ] Test PII regex and pattern matcher detection accuracy.
  - [ ] Test quality assertion runner and statistical anomaly threshold calculations.
  - [ ] Test audit event filtering and outbound SIEM streaming payload formatting.
- [ ] **Frontend Component & Integration Tests (Jest / React Testing Library)**
  - [ ] Test Interactive Lineage Canvas node rendering and filter controls.
  - [ ] Test Asset Catalog search, sorting, and stewardship assignment forms.
  - [ ] Test Audit Stream table filtering and Event Inspector metadata drawer.
- [ ] **End-to-End Tests (Playwright / Cypress)**
  - [ ] E2E Test: Discover new table $\rightarrow$ Assign steward $\rightarrow$ Classify PII column $\rightarrow$ Deploy dynamic masking policy.
  - [ ] E2E Test: Run Pre-DDL Impact Simulation on column $\rightarrow$ Verify downstream BI radius report output.
  - [ ] E2E Test: Query audit event log $\rightarrow$ Filter high-risk policy change $\rightarrow$ Export evidence JSON.
