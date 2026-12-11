# TODO: Monitoring

> Status key: `[✓]` complete in the React/FastAPI version · `[➔]` partially done · `[ ]` not started

> Last updated: 10/08/2026

## Phase 1: Basic Features (MVP)

### 1. Database Schema, Data Models & Core APIs (FastAPI)
- [ ] **Data Models & Schemas (Pydantic / SQLAlchemy)**
  - [ ] Define Pydantic request/response models for all 8 sub-tabs: RBAC Drift, Tasks, Alerts, Data Ingestion, Trust Center, Access History, Login History, and Monitoring Config & Dashboard.
  - [ ] Create database models for local monitoring state (`MON_RBAC_DRIFT`, `MON_TASK_HISTORY`, `MON_ALERT_HISTORY`, `MON_INGESTION_PIPES`, `MON_TRUST_CENTER`, `MON_ACCESS_LOGS`, `MON_LOGIN_LOGS`, `MON_CONFIG`).
- [ ] **Core Governance Engine & Base Functions**
  - [ ] Build basic Metadata Crawler & Log Parser (`ACCOUNT_USAGE.LOGIN_HISTORY`, `ACCOUNT_USAGE.TASK_HISTORY`).
  - [ ] Build basic RBAC Drift Detection Engine (Compare InterLock desired baseline vs engine grants).
  - [ ] Build basic Pipe & Task Control Engine (`ALTER PIPE REFRESH`, `EXECUTE TASK`).
  - [ ] Build basic Alert Condition Tester Sandbox.
  - [ ] Build basic Access History JSON Parser (`direct_objects_accessed`, `base_objects_accessed`).
- [ ] **Core API Endpoints (`/api/v1/monitoring/...`)**
  - [ ] **RBAC Drift (`/rbac-drift`):** Trigger drift scans, fetch unmanaged grant findings, and execute 1-click revert DDLs.
  - [ ] **Tasks (`/tasks`):** Fetch task fleet health, render DAG dependency trees, and trigger manual task execution.
  - [ ] **Alerts (`/alerts`):** Track alert condition evaluations, execute dry-run condition checks, and manage alert lifecycle state.
  - [ ] **Data Ingestion (`/ingestion`):** Monitor Snowpipe statuses, fetch file-level load errors, and trigger pipe refreshes.
  - [ ] **Trust Center (`/trust-center`):** Fetch security posture scores, triage findings, and execute 1-click remediation DDLs.
  - [ ] **Access History (`/access-history`):** Search column-level access logs, generate lineage flows, and flag bulk data exports.
  - [ ] **Login History (`/login-history`):** Profile auth success/error rates, identify brute-force IPs, and execute 1-click IP blocks.
  - [ ] **Configuration (`/config`):** Update monitoring schedules, set credit spend caps, and configure log retention policies.

### 2. Tab Shells & Core UI Components (React)
- [ ] **Tab Navigation Shell**
  - [ ] Construct primary sub-navigation bar to switch between RBAC Drift, Tasks, Alerts, Data Ingestion, Trust Center, Access History, Login History, and Config.
- [ ] **Sub-Tab 1: RBAC Drift UI**
  - [ ] Drift Control Plane summary header & Detected Drift Queue table.
  - [ ] Visual Hierarchy Tree Diff Inspector & Auto-Reconciliation Workbench modal.
- [ ] **Sub-Tab 2: Tasks UI**
  - [ ] Task Fleet Overview metrics panel & Execution Failure Queue table.
  - [ ] Visual DAG Graph Inspector & Task Control Workbench.
- [ ] **Sub-Tab 3: Alerts UI**
  - [ ] Alert Fleet Health summary & Alert Execution Roster table.
  - [ ] Alert Inspector Workbench & Condition Tester modal.
- [ ] **Sub-Tab 4: Data Ingestion UI**
  - [ ] Ingestion Fleet Overview panel & Snowpipe Status Roster table.
  - [ ] Pipe File Load Forensics panel & Lifecycle Control actions.
- [ ] **Sub-Tab 5: Trust Center UI**
  - [ ] Security Posture Scorecard & Findings Queue table.
  - [ ] Remediation & Exception Workbench drawer.
- [ ] **Sub-Tab 6: Access History UI**
  - [ ] Column Audit Search panel & Access Event Audit Log table.
  - [ ] Object Lineage Graph Inspector drawer.
- [ ] **Sub-Tab 7: Login History UI**
  - [ ] Auth Telemetry Summary panel & Event Log & Error Profiler table.
  - [ ] Brute-Force & Anomaly Inspector Workbench.
- [ ] **Sub-Tab 8: Configuration & Dashboard UI**
  - [ ] Executive Observability Dashboard grid with consolidated widgets.
  - [ ] Schedule Configurator & Monthly Credit Cap controls.

### 3. Native Engine Driver (Single Engine - Snowflake)
- [ ] Implement Snowflake Native Monitoring Adapter:
  - [ ] Query Grants & DDL Logs (`ACCOUNT_USAGE.GRANTS_TO_USERS`, `ACCOUNT_USAGE.QUERY_HISTORY`).
  - [ ] Query Task & Alert History (`ACCOUNT_USAGE.TASK_HISTORY`, `ACCOUNT_USAGE.ALERT_HISTORY`).
  - [ ] Query Pipe & Copy History (`ACCOUNT_USAGE.PIPE_USAGE_HISTORY`, `ACCOUNT_USAGE.COPY_HISTORY`).
  - [ ] Query Access & Login History (`ACCOUNT_USAGE.ACCESS_HISTORY`, `ACCOUNT_USAGE.LOGIN_HISTORY`).
  - [ ] Fetch Trust Center Evaluations (`SNOWFLAKE.TRUST_CENTER` system views).

---

## Phase 2: Advanced Features, Guardrails & Integration

### 1. Multi-Database Abstraction Layer (FastAPI Engine Adapters)
- [ ] Abstract telemetry crawling, drift detection, log parsing, and control actions behind a unified monitoring adapter interface.
- [ ] **Databricks Unity Catalog Adapter:**
  - [ ] Implement System Table lineage & audit log crawlers (`system.lineage`, workspace audit logs).
  - [ ] Implement Databricks Jobs & SQL Alerts API integration.
- [ ] **AWS Redshift / PostgreSQL Adapter:**
  - [ ] Implement `sys_query_history`, `sys_load_history`, and `sys_connection_log` crawlers.
  - [ ] Implement AWS CloudWatch Alarms & Security Hub integration.

### 2. Sub-Tab 1: RBAC Drift Advanced Enhancements
- [ ] **Near-Instant Event-Driven Drift Scanning:**
  - [ ] Parse `QUERY_HISTORY` DDL events (`GRANT%`, `REVOKE%`) for real-time drift alerts.
- [ ] **Automated Git CI/CD Reconciliation PR Generator:**
  - [ ] Automatically open Pull Requests in connected Git repositories to sync desired state code.

### 3. Sub-Tab 2: Tasks Advanced Enhancements
- [ ] **Multi-Tiered DAG Failure Cascade Analyzer:**
  - [ ] Automatically calculate downstream child task impact when root tasks fail.
- [ ] **Serverless Task Cost Optimization Guardrail:**
  - [ ] Monitor serverless compute credit spikes vs standard virtual warehouse baselines.

### 4. Sub-Tab 3: Alerts Advanced Enhancements
- [ ] **Automated Webhook Rate Limiting & Backoff:**
  - [ ] Apply exponential backoff buffering when downstream webhooks return HTTP 429 errors.
- [ ] **Dry-Run Sandbox Condition Evaluator:**
  - [ ] Execute complex condition SQL in isolated sandbox without executing alert actions.

### 5. Sub-Tab 4: Data Ingestion Advanced Enhancements
- [ ] **Cloud IAM Permission Denial Forensics Engine:**
  - [ ] Identify `HTTP 403 Access Denied` errors in S3/GCS stages and raise critical storage alerts.
- [ ] **Unoptimized Small File Credit Burn Alerting:**
  - [ ] Detect microscopic file load patterns burning excessive Snowpipe credits.

### 6. Sub-Tab 5: Trust Center Advanced Enhancements
- [ ] **Compliance Exception Lifecycle Engine:**
  - [ ] Manage approved security exceptions with mandatory expiration dates and justification notes.
- [ ] **Missing Role/Privilege Fallback UI:**
  - [ ] Gracefully guide users when `TRUST_CENTER_VIEWER` roles are unassigned without crashing.

### 7. Sub-Tab 6: Access History Advanced Enhancements
- [ ] **Data Exfiltration Forensics Engine:**
  - [ ] Detect bulk exports ($>100k$ sensitive rows) or `COPY INTO @stage` unloads.
- [ ] **Multi-Level Column Lineage Graph Builder:**
  - [ ] Trace base table column origins through nested database views to query outputs.

### 8. Sub-Tab 7: Login History Advanced Enhancements
- [ ] **Brute-Force & Credential Stuffing Detection Engine:**
  - [ ] Automatically flag client IPs with $>10$ failed password attempts in 15 minutes.
- [ ] **GeoIP Threat Intelligence Map Integration:**
  - [ ] Map incoming authentication attempts against global threat intelligence IP feeds.

### 9. Sub-Tab 8: Configuration & Notifications Advanced Enhancements
- [ ] **Automated Warehouse Credit Cap Guardrail:**
  - [ ] Automatically pause non-critical monitoring queries if monthly credit limit is hit.
- [ ] **Multi-Channel Notification Router & DLQ:**
  - [ ] Route notifications to Slack, Teams, PagerDuty with exponential retry Dead-Letter Queue.

---

## Phase 3: Testing & Quality Assurance

- [ ] **Backend Unit & Integration Tests (pytest)**
  - [ ] Test RBAC drift detection logic comparing mock engine state vs desired InterLock state.
  - [ ] Test task failure cascade detection and alert condition dry-run evaluator.
  - [ ] Test Snowpipe error parsing and Access History JSON column extraction.
  - [ ] Test brute-force IP detection threshold rules and credit cap auto-pause logic.
- [ ] **Frontend Component & Integration Tests (Jest / React Testing Library)**
  - [ ] Test Visual Role Tree Diff Inspector node rendering and Revert button actions.
  - [ ] Test Interactive Task DAG Visualizer status rendering.
  - [ ] Test Object Lineage Graph rendering and Access History column search filters.
  - [ ] Test Notification Routing Matrix configuration and test payload triggers.
- [ ] **End-to-End Tests (Playwright / Cypress)**
  - [ ] E2E Test: Out-of-band grant occurs $\rightarrow$ Drift detected $\rightarrow$ Revert DDL executed $\rightarrow$ Baseline restored.
  - [ ] E2E Test: Task pipeline fails $\rightarrow$ DAG failure visualizer updates $\rightarrow$ Manual retry triggered.
  - [ ] E2E Test: Excessive failed logins detected $\rightarrow$ Brute-force alert raised $\rightarrow$ 1-click IP block executed.
  - [ ] E2E Test: High volume access query executed $\rightarrow$ Data exfiltration flag raised $\rightarrow$ Lineage flow inspected.
