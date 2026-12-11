# TODO: Migration

> Status key: `[✓]` complete in the React/FastAPI version · `[➔]` partially done · `[ ]` not started

> Last updated: 10/08/2026

## Phase 1: Basic Features (MVP)

### 1. Database Schema, Data Models & Core APIs (FastAPI)
- [ ] **Data Models & Schemas (Pydantic / SQLAlchemy)**
  - [ ] Define Pydantic request/response models for all 7 sub-tabs: Assessment, Import & Normalize, Sector-Specific Migration, Plan & Dry Run, Staged Execution, Post-Migration Validation, and Cleanup.
  - [ ] Create database models for local governance state (`MIG_ASSESSMENTS`, `MIG_STAGING_MAPPINGS`, `MIG_SECTOR_PACKS`, `MIG_PLANS`, `MIG_EXECUTION_LOGS`, `MIG_VALIDATIONS`, `MIG_CLEANUP_PIPELINE`).
- [ ] **Core Governance Engine & Base Functions**
  - [ ] Build basic Metadata Crawler & Catalog Reader (`INFORMATION_SCHEMA`, `ACCOUNT_USAGE`).
  - [ ] Build basic Role Mapping & Normalization Engine (Adopt, Merge, Split, Retire, Exclude).
  - [ ] Build basic DAG Dependency Builder & Phased DDL Generator.
  - [ ] Build basic Pre-Flight Validation Check Engine (`PERMISSIONS_MATCH`, `CYCLE_DETECTION`).
  - [ ] Build Sequential DDL Executor & Live Query ID Logger.
- [ ] **Core API Endpoints (`/api/v1/migration/...`)**
  - [ ] **Assessment (`/assessment`):** Trigger discovery scans, fetch inventory summaries, and retrieve risk finding lists.
  - [ ] **Import & Normalize (`/normalize`):** CRUD operations for staging mappings, similarity scoring, and role splitting.
  - [ ] **Sector-Specific (`/sector`):** CRUD operations for sector packs, regulatory policy overlays, and compliance checks.
  - [ ] **Plan & Dry Run (`/plan`):** Generate phased execution DAGs, execute dry-run simulations, and manage approval sign-offs.
  - [ ] **Staged Execution (`/execution`):** Control live phase launches, fetch statement execution logs, and trigger phase rollbacks.
  - [ ] **Post-Migration Validation (`/validation`):** Fetch access diff scorecards, generate audit bundles, and register target baselines.
  - [ ] **Cleanup (`/cleanup`):** CRUD operations for retirement pipelines, usage checks, and DDL archival recovery.

### 2. Tab Shells & Core UI Components (React)
- [ ] **Tab Navigation Shell**
  - [ ] Construct primary sub-navigation bar to switch between Assessment, Import & Normalize, Sector-Specific Migration, Plan & Dry Run, Staged Execution, Post-Migration Validation, and Cleanup.
- [ ] **Sub-Tab 1: Assessment UI**
  - [ ] Discovery Overview metrics panel & Findings & Vulnerability Matrix table.
  - [ ] Usage & Dormancy Profiler & Baseline Snapshots drawer.
- [ ] **Sub-Tab 2: Import & Normalize UI**
  - [ ] Staging Queue grid & Role Mapping Workbench modal.
  - [ ] Overlap & Redundancy Inspector & Standardized Naming Rule Config panel.
- [ ] **Sub-Tab 3: Sector-Specific Migration UI**
  - [ ] Sector Selector grid & Regulatory Policy Overlay Studio panel.
  - [ ] Specialized SoD Matrix & Compliance Audit Evidence Exporter.
- [ ] **Sub-Tab 4: Plan & Dry Run UI**
  - [ ] Phased Plan View & Pre-Flight Validation Matrix table.
  - [ ] Access Impact Matrix & Approval Workbench drawer.
- [ ] **Sub-Tab 5: Staged Execution UI**
  - [ ] Live Execution Monitor panel & Statement Console table.
  - [ ] Rollback Control Center & Concurrent Drift Alerts panel.
- [ ] **Sub-Tab 6: Post-Migration Validation UI**
  - [ ] Verification Scorecard panel & Before vs After Access Diff table.
  - [ ] Master Audit Package Exporter & Drift Monitoring Handover panel.
- [ ] **Sub-Tab 7: Cleanup UI**
  - [ ] Legacy Retirement Pipeline board & Dormancy Telemetry Monitor table.
  - [ ] Service Account Claims Workbench & Archive & DDL Recovery Library.

### 3. Native Engine Driver (Single Engine - Snowflake)
- [ ] Implement Snowflake Native Migration Adapter:
  - [ ] Execute Catalog Crawls (`SHOW ROLES`, `SHOW GRANTS`, `ACCOUNT_USAGE.ACCESS_HISTORY`).
  - [ ] Execute Migration DDL (`CREATE / ALTER / DROP ROLE`, `GRANT / REVOKE PRIVILEGES`).
  - [ ] Execute Governance DDL (`CREATE / ALTER ROW ACCESS POLICY`, `CREATE / ALTER MASKING POLICY`).
  - [ ] Read Real-Time Query History (`ACCOUNT_USAGE.QUERY_HISTORY` for latency and dormancy checks).

---

## Phase 2: Advanced Features, Guardrails & Integration

### 1. Multi-Database Abstraction Layer (FastAPI Engine Adapters)
- [ ] Abstract discovery crawling, mapping logic, DDL generation, and execution behind a unified engine adapter interface.
- [ ] **Databricks Unity Catalog Adapter:**
  - [ ] Implement Unity Catalog Information Schema crawler and System Table access history parser.
  - [ ] Implement Catalog/Schema/Table grant DDL generators and Service Principal mapping engine.
- [ ] **AWS Redshift / PostgreSQL Adapter:**
  - [ ] Implement `pg_catalog` crawler, `pgaudit` log parser, and IAM role mapping engine.
  - [ ] Implement Redshift RLS/CLS policy generators and transactional DDL execution drivers.

### 2. Sub-Tab 1: Assessment Advanced Enhancements
- [ ] **Multi-Scope Legacy Discovery Crawler:**
  - [ ] Deep crawler interrogating 12 core security scopes including RLS, masking policies, and resource monitors.
- [ ] **Automated Risk Triage & Finding Engine:**
  - [ ] Categorize findings by severity (Critical, High, Medium, Low) and flag orphaned/ownerless objects.
- [ ] **Live Baseline Diffing & Drift Scanner:**
  - [ ] Save timestamped snapshots (`SNAPSHOT_ID`) and highlight post-baseline drift.

### 3. Sub-Tab 2: Import & Normalize Advanced Enhancements
- [ ] **AI-Assisted Overlap & Redundancy Detection:**
  - [ ] Calculate Jaccard similarity indices across permission sets to recommend role consolidations.
- [ ] **Usage-Based Split Recommender & Naming Engine:**
  - [ ] Analyze actual query history to recommend least-privilege role splits and enforce standard naming templates.

### 4. Sub-Tab 3: Sector-Specific Migration Advanced Enhancements
- [ ] **Pre-Built Sector Compliance Packs:**
  - [ ] Apply targeted role templates and policy overlays for Financial Services (SOX/PCI-DSS), Healthcare (HIPAA), and Tech/SaaS (SOC2).
- [ ] **Regulatory Audit Evidence Exporter:**
  - [ ] Generate 1-click regulatory verification packages matching SOX, HIPAA, and SOC2 matrices.

### 5. Sub-Tab 4: Plan & Dry Run Advanced Enhancements
- [ ] **Automated DAG Execution Sequencing Engine:**
  - [ ] Construct explicit execution DAGs and pre-generate paired reverse Rollback DDL scripts for every phase.
- [ ] **8-Point Pre-Flight Simulation Suite:**
  - [ ] Execute pre-flight checks covering `PERMISSIONS_MATCH`, `CYCLE_DETECTION`, `SOD_COMPLIANCE`, and `PRIVILEGE_CONFLICT`.

### 6. Sub-Tab 5: Staged Execution Advanced Enhancements
- [ ] **Step-Locked Execution Control & Drift Lock:**
  - [ ] Force sequential phase progression with pre-phase lock verification and out-of-band change detection.
- [ ] **Real-Time Statement Console & 1-Click Rollback:**
  - [ ] Live execution logging with query ID tracing and immediate fault containment with 1-click reversal.

### 7. Sub-Tab 6: Post-Migration Validation Advanced Enhancements
- [ ] **Empirical Before-vs-After Access Diff Engine:**
  - [ ] Calculate user-by-user effective permission diffs and produce a composite Migration Health Score (0–100%).
- [ ] **Continuous Monitoring Enrollment & Master Archive:**
  - [ ] Export complete tamper-proof audit bundles and auto-enroll target roles into continuous drift monitoring.

### 8. Sub-Tab 7: Cleanup Advanced Enhancements
- [ ] **5-Stage Staged Retirement Lifecycle Engine:**
  - [ ] Enforce Quarantine $\rightarrow$ Drain $\rightarrow$ Observe $\rightarrow$ Revoke $\rightarrow$ Drop pipeline with automatic abort on query detection.
- [ ] **Reversible Archival & DDL Recovery Library:**
  - [ ] Automatically archive full recreation DDLs prior to object drops with searchable recovery workbench.

---

## Phase 3: Testing & Quality Assurance

- [ ] **Backend Unit & Integration Tests (pytest)**
  - [ ] Test discovery catalog crawling and finding scoring algorithms across Snowflake, Databricks, and Redshift.
  - [ ] Test Jaccard similarity role overlap calculation and DDL phase generator DAG logic.
  - [ ] Test pre-flight simulation rule checks (`PERMISSIONS_MATCH`, `CYCLE_DETECTION`, `SOD_COMPLIANCE`).
  - [ ] Test execution step locking, error handling, and pre-generated rollback script execution.
- [ ] **Frontend Component & Integration Tests (Jest / React Testing Library)**
  - [ ] Test Role Mapping Studio action triggers (Adopt, Merge, Split, Retire) and staging queue state.
  - [ ] Test Phased Plan DAG visualizer rendering and Approval Workbench sign-off modal.
  - [ ] Test Live Execution Monitor real-time status updates and Rollback button state transitions.
  - [ ] Test Legacy Retirement Pipeline Kanban drag-and-drop and usage telemetry alerts.
- [ ] **End-to-End Tests (Playwright / Cypress)**
  - [ ] E2E Test: Run discovery scan $\rightarrow$ Map legacy roles $\rightarrow$ Generate plan $\rightarrow$ Run dry-run simulation $\rightarrow$ Execute phases $\rightarrow$ Validate target access.
  - [ ] E2E Test: Apply Healthcare Compliance Pack $\rightarrow$ Verify PHI masking policies auto-generated $\rightarrow$ Export compliance package.
  - [ ] E2E Test: Trigger 5-stage legacy cleanup pipeline $\rightarrow$ Monitor 30-day dormancy simulation $\rightarrow$ Confirm DDL archived and object dropped.
