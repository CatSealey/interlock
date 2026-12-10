# TODO: Segregation of Duties (SoD)

> Status key: `[✓]` complete in the React/FastAPI version · `[➔]` partially done · `[ ]` not started

> Last updated: 10/08/2026

## Phase 1: Basic Features (MVP)

### 1. Database Schema, Data Models & Core APIs (FastAPI)
- [ ] **Data Models & Schemas (Pydantic / SQLAlchemy)**
  - [ ] Define Pydantic request/response models for all 4 sub-tabs: Conflict Matrix, Violation Scanner, Break-Glass Exceptions, and Exception Audit.
  - [ ] Create database models for local governance state (`SOD_RULES`, `SOD_VIOLATIONS`, `SOD_EXCEPTIONS`, `SOD_AUDIT_RECORDS`).
- [ ] **Core Governance Engine & Base Functions**
  - [ ] Build basic N x N Conflict Matrix Engine & Pre-built Regulatory Rule Catalog Reader (SOX, HIPAA, PCI-DSS).
  - [ ] Build basic Static & Dynamic Role Hierarchy Scanner (`ACCOUNT_USAGE.GRANTS_TO_USERS`).
  - [ ] Build basic Dual-Approval Exception Request Workflow Engine.
  - [ ] Build basic Query Telemetry Ingestion Engine (`ACCOUNT_USAGE.QUERY_HISTORY`).
  - [ ] Build basic DDL Revocation Generator (`REVOKE ROLE`).
- [ ] **Core API Endpoints (`/api/v1/sod/...`)**
  - [ ] **Conflict Matrix (`/rules`):** CRUD operations for conflict rules, regulatory framework template assignment, and severity tiering.
  - [ ] **Violation Scanner (`/scan`):** Trigger on-demand violation scans, fetch active violation lists, and execute 1-click auto-remediation DDLs.
  - [ ] **Break-Glass Exceptions (`/exceptions`):** Submit emergency access requests, process multi-signature approvals, and manage live exception countdowns.
  - [ ] **Exception Audit (`/audit`):** Fetch query activity streams during active exceptions, flag toxic execution findings, and perform post-mortem attestations.

### 2. Tab Shells & Core UI Components (React)
- [ ] **Tab Navigation Shell**
  - [ ] Construct primary sub-navigation bar to switch between Conflict Matrix, Violation Scanner, Break-Glass Exceptions, and Exception Audit.
- [ ] **Sub-Tab 1: Conflict Matrix UI**
  - [ ] Interactive N x N Conflict Grid / Matrix view & Rule Editor modal.
  - [ ] Pre-Built Regulatory Rule Catalog Library panel.
- [ ] **Sub-Tab 2: Violation Scanner UI**
  - [ ] Scan Engine Control Panel & Detected Violations table.
  - [ ] Toxic Path Graph Inspector & Auto-Revoke Workbench modal.
- [ ] **Sub-Tab 3: Break-Glass Exceptions UI**
  - [ ] Active Temporary Grants ticker & Standardized Request Form.
  - [ ] Dual-Approval Queue drawer & Manual Kill-Switch control.
- [ ] **Sub-Tab 4: Exception Audit UI**
  - [ ] Completed Exceptions Awaiting Attestation table & Activity Telemetry Stream.
  - [ ] Toxic Execution Findings panel & Post-Mortem Attestation workbench.

### 3. Native Engine Driver (Single Engine - Snowflake)
- [ ] Implement Snowflake Native SoD Adapter:
  - [ ] Query Role Inheritance & Grants (`SHOW GRANTS TO ROLE`, `ACCOUNT_USAGE.GRANTS_TO_USERS`).
  - [ ] Execute Remediation DDL (`REVOKE ROLE <toxic_role> FROM USER <username>`).
  - [ ] Execute Temporary Grants (`GRANT ROLE <role> TO USER <username>`).
  - [ ] Query Target User Query History (`ACCOUNT_USAGE.QUERY_HISTORY`, `ACCOUNT_USAGE.ACCESS_HISTORY`).

---

## Phase 2: Advanced Features, Guardrails & Integration

### 1. Multi-Database Abstraction Layer (FastAPI Engine Adapters)
- [ ] Abstract rule definitions, grant inspection, remediation execution, and activity telemetry behind a unified SoD adapter interface.
- [ ] **Databricks Unity Catalog Adapter:**
  - [ ] Implement Unity Catalog Group/Privilege Inspector (`system.information_schema.table_privileges`).
  - [ ] Implement Account API Group Entitlements & Unity Catalog Audit Log ingestion.
- [ ] **Google Cloud BigQuery Adapter:**
  - [ ] Implement IAM Policy Analyzer API crawler and `INFORMATION_SCHEMA.JOBS` log parser.
  - [ ] Implement Google Cloud IAM Binding Revoke drivers.

### 2. Sub-Tab 1: Conflict Matrix Advanced Enhancements
- [ ] **DAG Hierarchy Graph Traversal Engine:**
  - [ ] Implement directed acyclic graph (DAG) algorithms to handle deep role inheritance trees and detect circular role loops.
- [ ] **Fine-Grained SQL Privilege Correlation:**
  - [ ] Evaluate conflicts down to object-level SQL permissions (e.g., `INSERT` vs `UPDATE` on specific payment tables).
- [ ] **Secondary Role Session Awareness:**
  - [ ] Evaluate toxic combinations active during `USE SECONDARY ROLES ALL` session states.

### 3. Sub-Tab 2: Violation Scanner Advanced Enhancements
- [ ] **Event-Driven Micro-Scan Engine:**
  - [ ] Real-time `QUERY_HISTORY` stream parsing for `GRANT%` statements to trigger instant micro-scans.
- [ ] **Git CI/CD Remediation PR Generator:**
  - [ ] Support committing auto-generated `REVOKE` DDL scripts to Git repositories instead of direct execution.
- [ ] **Minimal-Impact Revocation Target Solver:**
  - [ ] Calculate the single bridging role in an inheritance chain to revoke that resolves the conflict with minimal privilege disruption.

### 4. Sub-Tab 3: Break-Glass Exceptions Advanced Enhancements
- [ ] **Asynchronous Auto-Destruct Timer Scheduler:**
  - [ ] Precise background timer executing auto-revocation commands when countdown hits `00:00:00`.
- [ ] **Emergency Session Invalidation (Kill-Switch):**
  - [ ] Abort active queries and invalidate session tokens via `ALTER USER ... ABORT ALL QUERIES` on emergency kill or database failure.
- [ ] **ITS Integration Guardrail:**
  - [ ] Validate live Jira/ServiceNow ticket numbers prior to exception submission.

### 5. Sub-Tab 4: Exception Audit Advanced Enhancements
- [ ] **Automated Toxic Pattern Correlation Engine:**
  - [ ] Correlate cross-role activity to flag self-approval events (e.g., invoice created under Role A and approved under Role B within minutes).
- [ ] **Cryptographic Auditor Compliance Package Generator:**
  - [ ] Export 1-click tamper-proof SOX/SOC2 audit bundles containing request forms, approval signatures, query logs, and attestation notes.

---

## Phase 3: Testing & Quality Assurance

- [ ] **Backend Unit & Integration Tests (pytest)**
  - [ ] Test recursive DAG role inheritance expansion and circular grant loop handling.
  - [ ] Test toxic execution pattern detector algorithms for self-approval cross-role queries.
  - [ ] Test auto-revocation timer scheduling and exception expiration triggers.
  - [ ] Test minimal-impact bridging role calculation logic.
- [ ] **Frontend Component & Integration Tests (Jest / React Testing Library)**
  - [ ] Test N x N Conflict Matrix grid interaction and cell click workflow triggers.
  - [ ] Test Toxic Path Graph Inspector node-and-edge visual rendering.
  - [ ] Test Break-Glass Request form validation, ticket input requirement, and dual sign-off workflow UI.
  - [ ] Test Activity Telemetry stream filter and Post-Mortem Attestation sign-off modal.
- [ ] **End-to-End Tests (Playwright / Cypress)**
  - [ ] E2E Test: Define toxic rule $\rightarrow$ Detect violation $\rightarrow$ Inspect toxic path $\rightarrow$ Execute 1-click remediation DDL.
  - [ ] E2E Test: Submit Break-Glass request $\rightarrow$ Pass Dual-Approval workflow $\rightarrow$ Verify temporary access granted $\rightarrow$ Trigger emergency kill-switch.
  - [ ] E2E Test: Expire active exception $\rightarrow$ Ingest query history telemetry $\rightarrow$ Flag toxic self-approval finding $\rightarrow$ Complete auditor attestation $\rightarrow$ Export compliance package.
