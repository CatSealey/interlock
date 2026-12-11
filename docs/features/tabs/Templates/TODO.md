# TODO: Templates

> Status key: `[✓]` complete in the React/FastAPI version · `[➔]` partially done · `[ ]` not started

> Last updated: 10/08/2026

## Phase 1: Basic Features (MVP)

### 1. Database Schema, Data Models & Core APIs (FastAPI)
- [ ] **Data Models & Schemas (Pydantic / SQLAlchemy)**
  - [ ] Define Pydantic request/response models for all 10 sub-tabs: Access Review, Best Practices, Audit Trail, Bespoke Approvals, Change Requests, Compliance Docs, Role Register, Sector Guidance, Template Library, and Training.
  - [ ] Create database models for local governance state (`CAMPAIGNS`, `BEST_PRACTICE_RULES`, `AUDIT_EVENTS`, `BESPOKE_EXCEPTIONS`, `CHANGE_REQUESTS`, `ROLE_REGISTRY`, `BLUEPRINTS`).
- [ ] **Core Governance Engine & Base Functions**
  - [ ] Build basic Campaign Orchestration Engine for access recertifications.
  - [ ] Build basic Anti-Pattern Scanner for direct user grants and over-privileged accounts.
  - [ ] Build basic Immutable Security Ledger with identity attribution correlation.
  - [ ] Build basic Time-Bound Temporary Access Engine (Leases) with auto-teardown.
  - [ ] Build basic Change Request Management Engine & SQL Differential Generator.
  - [ ] Build basic Multi-Framework Control Mapping Engine (SOC 2, ISO 27001, HIPAA, SOX).
  - [ ] Build basic Central Role Register & Naming Convention Evaluator.
  - [ ] Build basic Dynamic Data Masking (DDM) & Row-Level Security (RLS) Orchestrator.
  - [ ] Build basic Abstract Governance Representation (AGR) Compiler Engine.
  - [ ] Build basic Role-Based Learning Track & Knowledge Check Engine.
- [ ] **Core API Endpoints (`/api/v1/governance/...`)**
  - [ ] **Access Review (`/reviews`):** Campaign creation, reviewer assignments, usage dossier fetch, and decision processing.
  - [ ] **Best Practices (`/guardrails`):** Run configuration scans, fetch health scores, and execute remediation cards.
  - [ ] **Audit Trail (`/audit-trail`):** Ingest audit events, search security ledger, and export forensic logs.
  - [ ] **Bespoke Approvals (`/exceptions`):** Register temporary leases, evaluate multi-tier sign-offs, and trigger manual revocations.
  - [ ] **Change Requests (`/change-requests`):** Submit DDL change tickets, fetch blast radius preview, and execute scheduled deployments.
  - [ ] **Compliance Docs (`/compliance`):** Generate assurance statements, fetch framework crosswalks, and export evidence packages.
  - [ ] **Role Register (`/roles`):** Query role directory, validate naming compliance, and perform role retirement workflows.
  - [ ] **Sector Guidance (`/sector`):** Fetch sector policy packs, preview dynamic data masking, and generate RLS SQL policies.
  - [ ] **Template Library (`/templates`):** Browse blueprint library, run pre-flight dry runs, and execute template deployments.
  - [ ] **Training (`/training`):** Fetch learning modules, submit sandbox requests, and log user knowledge check certifications.

### 2. Tab Shells & Core UI Components (React)
- [ ] **Tab Navigation Shell**
  - [ ] Construct sub-navigation bar to switch between Access Review, Best Practices, Audit Trail, Bespoke Approvals, Change Requests, Compliance Docs, Role Register, Sector Guidance, Template Library, and Training.
- [ ] **Sub-Tab 1: Access Review UI**
  - [ ] Campaign Orchestration Studio & Usage-Informed Certification UI panel.
- [ ] **Sub-Tab 2: Best Practices UI**
  - [ ] Architecture Health & Risk Scoring gauge & Interactive Remediation Playbook cards.
- [ ] **Sub-Tab 3: Audit Trail UI**
  - [ ] Forensic Investigation Search Console & Identity Attribution event stream.
- [ ] **Sub-Tab 4: Bespoke Approvals UI**
  - [ ] Time-Bound Temporary Access Lease manager & Bespoke Exception Registry table.
- [ ] **Sub-Tab 5: Change Requests UI**
  - [ ] DDL Differential & Blast Radius Preview modal & Decision Matrix workbench.
- [ ] **Sub-Tab 6: Compliance Docs UI**
  - [ ] Assurance Statement Builder & Continuous Control Assessment dashboard.
- [ ] **Sub-Tab 7: Role Register UI**
  - [ ] Central Role Directory table & Naming Convention Enforcer modal.
- [ ] **Sub-Tab 8: Sector Guidance UI**
  - [ ] Sector Policy Pack selector & Dynamic Masking Visualizer preview.
- [ ] **Sub-Tab 9: Template Library UI**
  - [ ] Blueprint Repository gallery & Deployment Mode selector (Merge/Takeover/Clean Slate).
- [ ] **Sub-Tab 10: Training UI**
  - [ ] Role-Based Learning Track dashboard & Simulated Access Request Sandbox.

### 3. Native Engine Driver (Single Engine - Snowflake)
- [ ] Implement Snowflake Native Governance Adapter:
  - [ ] Ingest Query & Access Telemetry (`SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY`, `ACCESS_HISTORY`).
  - [ ] Execute Atomic Auto-Revokes & Role Retirements (`REVOKE ROLE`, `REVOKE PRIVILEGE`, `DROP ROLE`).
  - [ ] Deploy Masking Policies & Row Access Policies (`CREATE MASKING POLICY`, `CREATE ROW ACCESS POLICY`).
  - [ ] Execute Native Blueprint Compilations (`GRANT USAGE ON DATABASE`, `GRANT SELECT ON FUTURE TABLES`).

---

## Phase 2: Advanced Features, Guardrails & Integration

### 1. Multi-Database Abstraction Layer (FastAPI Engine Adapters)
- [ ] Abstract audit normalization, guardrail scanning, lease teardowns, and template compilation behind a unified governance adapter interface.
- [ ] **Databricks Unity Catalog Adapter:**
  - [ ] Implement Unity Catalog Metastore Isolation scanner and Audit Log ingestion.
  - [ ] Implement Unity Catalog AGR Compiler (`CREATE CATALOG`, `GRANT USE CATALOG`, `GRANT SELECT ON SHARE`).
- [ ] **Google Cloud BigQuery Adapter:**
  - [ ] Implement BigQuery Dataset/Project Access scanner and Cloud Audit Log stream parser.
  - [ ] Implement IAM Binding JSON and Dataset Access Entry DDL AGR Compilers.

### 2. Sub-Tab 1: Access Review Advanced Enhancements
- [ ] **Automated Multi-Tier Escalation Daemon:**
  - [ ] SLA enforcer tracking campaign deadlines (Day 7 reminder, Day 14 CISO escalation, Day 21 auto-revoke).
- [ ] **Contextual User Dossier Integration:**
  - [ ] Sync direct managers, titles, and departments from Identity Providers (Okta / AzureAD).

### 3. Sub-Tab 2: Best Practices Advanced Enhancements
- [ ] **Real-Time Platform Anti-Pattern Scanner:**
  - [ ] Continuous scanner detecting shared service accounts, dormant high-privilege roles, and unrestricted network access.

### 4. Sub-Tab 3: Audit Trail Advanced Enhancements
- [ ] **Cryptographic Log Ledger Engine:**
  - [ ] Append-only logging with SHA-256 cryptographic hashing to guarantee tamper evidence.
- [ ] **SIEM Streaming & Cold Storage Archiver:**
  - [ ] Real-time connectors to Splunk, Datadog, Sentinel, Elastic, and S3/GCS cold archives.

### 5. Sub-Tab 4: Bespoke Approvals Advanced Enhancements
- [ ] **Automatic Lease Teardown Background Daemon:**
  - [ ] High-precision scheduler revoking access and dropping temporary roles upon TTL expiration.

### 6. Sub-Tab 5: Change Requests Advanced Enhancements
- [ ] **Enterprise ITSM Bi-Directional Sync:**
  - [ ] Validate ticket states live against ServiceNow and Jira Service Management before DDL execution.
- [ ] **Automated Impact Analysis & Rollback Generator:**
  - [ ] Detect affected BI dashboards/ETL pipelines and auto-generate down-migration SQL scripts.

### 7. Sub-Tab 6: Compliance Docs Advanced Enhancements
- [ ] **Continuous Control Assessment (CCA) Monitor:**
  - [ ] Live monitoring alerting on baseline compliance drift and publishing signed PDF/Word evidence packages.

### 8. Sub-Tab 7: Role Register Advanced Enhancements
- [ ] **Interactive DAG Visualizer & Cycle Detector:**
  - [ ] Node-and-edge visual rendering of role hierarchies with pre-flight cycle detection algorithms (`Role A -> Role B -> Role C -> Role A`).
- [ ] **Drift & Activity Heatmap Overlays:**
  - [ ] Visual overlays showing rogue unmanaged grants and dormant role nodes.

### 9. Sub-Tab 8: Sector Guidance Advanced Enhancements
- [ ] **Performance-Optimized RLS Generator:**
  - [ ] Compile join-free SQL row access policies using determinant entitlement table lookups.
- [ ] **Tag-Based DDM Orchestration:**
  - [ ] Auto-apply masking policies driven by column sensitivity tags (`TAG: SENSITIVITY = HIGH_CONFIDENTIAL`).

### 10. Sub-Tab 9: Template Library Advanced Enhancements
- [ ] **State-Aware Deployment Engine:**
  - [ ] Execute Merge & Append, Takeover & Align, or Clean Slate blueprint applications.
- [ ] **Pre-Flight Impact Heatmap & Dependency Validator:**
  - [ ] Compute full differential SQL preview and validate target schema/user dependencies before execution.

### 11. Sub-Tab 10: Training Advanced Enhancements
- [ ] **Automated Onboarding Recertifications:**
  - [ ] Micro-quizzes tied to IdP profiles enforcing mandatory completion for privilege retention.

---

## Phase 3: Testing & Quality Assurance

- [ ] **Backend Unit & Integration Tests (pytest)**
  - [ ] Test Cycle Detection algorithm for role hierarchy visualizer.
  - [ ] Test AGR Multi-Engine Compiler for Snowflake, Databricks, and BigQuery outputs.
  - [ ] Test Lease Teardown Daemon timer execution and revocation SQL accuracy.
  - [ ] Test Anti-Pattern Scanner rule matching on direct user grants and dormant roles.
- [ ] **Frontend Component & Integration Tests (Jest / React Testing Library)**
  - [ ] Test DAG Visualizer drag-and-drop hierarchy adjustments and cycle prevention alerts.
  - [ ] Test Access Review certification dossier rendering and decision actions.
  - [ ] Test Template Library pre-flight impact heatmap and SQL diff viewer.
  - [ ] Test Change Request Blast Radius impact preview component.
- [ ] **End-to-End Tests (Playwright / Cypress)**
  - [ ] E2E Test: Launch Access Review campaign $\rightarrow$ Review stale user access dossier $\rightarrow$ Deny privilege $\rightarrow$ Verify auto-revocation DDL execution.
  - [ ] E2E Test: Request Bespoke Exception lease $\rightarrow$ Pass Multi-Tier Sign-off $\rightarrow$ Verify active grant $\rightarrow$ Expire TTL $\rightarrow$ Verify background teardown.
  - [ ] E2E Test: Author Change Request $\rightarrow$ Run Blast Radius preview $\rightarrow$ Sync ITSM approval state $\rightarrow$ Execute scheduled deployment.
  - [ ] E2E Test: Select Blueprint template $\rightarrow$ Parameterize variables $\rightarrow$ Run Pre-Flight Dry Run $\rightarrow$ Execute Takeover & Align deployment $\rightarrow$ Audit event in Security Ledger.
