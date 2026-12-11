# TODO: Settings

> Status key: `[✓]` complete in the React/FastAPI version · `[➔]` partially done · `[ ]` not started

> Last updated: 10/08/2026

## Phase 1: Basic Features (MVP)

### 1. Database Schema, Data Models & Core APIs (FastAPI)
- [ ] **Data Models & Schemas (Pydantic / SQLAlchemy)**
  - [ ] Define Pydantic request/response models for all 5 sub-tabs: Navigation Visibility, SCIM Simulation, Engine Connections, Governance Defaults, and Platform RBAC.
  - [ ] Create database models for local governance state (`NAV_VISIBILITY_RULES`, `SCIM_MOCK_DIRECTORY`, `ENGINE_CONNECTIONS`, `COMPLIANCE_DEFAULTS`, `PLATFORM_RBAC_ROSTER`).
- [ ] **Core Governance Engine & Base Functions**
  - [ ] Build basic Role-Based Tab & Sub-Panel Suppression Engine.
  - [ ] Build basic Isolated SCIM v2.0 Mock Server & Event Generator.
  - [ ] Build basic Credential Vault Integrator & Least-Privilege Connection Evaluator.
  - [ ] Build basic Hard Ceiling Expiration Engine & Inactivity Soft-Lock Controller.
  - [ ] Build basic Internal Platform RBAC Evaluator & Delegated Domain Scoper.
- [ ] **Core API Endpoints (`/api/v1/settings/...`)**
  - [ ] **Navigation Visibility (`/nav-visibility`):** Fetch nav presets, evaluate user page visibility rules, and toggle environment locks.
  - [ ] **SCIM Simulation (`/scim-simulator`):** Manage mock SCIM users/groups, fire simulated SCIM payloads, and trigger sandbox resets.
  - [ ] **Engine Connections (`/engine-connections`):** Register target database connections, rotate RSA keys, and execute least-privilege audits.
  - [ ] **Governance Defaults (`/governance-defaults`):** Manage dormancy thresholds, enforce exception ceilings, and set cron schedules.
  - [ ] **Platform RBAC (`/platform-rbac`):** Assign internal platform roles, define domain delegation scopes, and manage break-glass triggers.

### 2. Tab Shells & Core UI Components (React)
- [ ] **Tab Navigation Shell**
  - [ ] Construct primary sub-navigation bar to switch between Navigation Visibility, SCIM Simulation, Engine Connections, Governance Defaults, and Platform RBAC.
- [ ] **Sub-Tab 1: Navigation Visibility UI**
  - [ ] Page & Tab Visibility Matrix tree view & Global Navigation Preset selector.
  - [ ] Visibility Rule Inspector & Auditor View Toggle preview.
- [ ] **Sub-Tab 2: SCIM Simulation UI**
  - [ ] Production Safety Lock banner & Mock Identity Directory Workbench.
  - [ ] SCIM v2.0 Payload Generator & Real-Time Simulation Impact Preview.
- [ ] **Sub-Tab 3: Engine Connections UI**
  - [ ] Registered Database Connections roster & Connection Configuration workbench.
  - [ ] Least-Privilege Connection Audit Results card.
- [ ] **Sub-Tab 4: Governance Defaults UI**
  - [ ] Global Inactivity Thresholds form & SoD Default Policy controls.
  - [ ] Scheduled Health Check Cron manager & Active Webhook Destinations table.
- [ ] **Sub-Tab 5: Platform RBAC UI**
  - [ ] Platform Users Roster table & Delegated Domain Scoping matrix.
  - [ ] Emergency Break-Glass Access Workbench.

### 3. Native Engine Driver (Single Engine - Snowflake)
- [ ] Implement Snowflake Settings & Connection Adapter:
  - [ ] Validate connection parameters via RSA Key-Pair authentication.
  - [ ] Audit governance user privileges (`SHOW GRANTS TO USER`, `ACCOUNT_USAGE` read access).
  - [ ] Execute simulated SCIM user/role DDLs in development clusters (`ALTER USER`, `REVOKE ROLE`).
  - [ ] Apply default dormancy soft-locks (`ALTER USER ... SET DISABLED = TRUE`).

---

## Phase 2: Advanced Features, Guardrails & Integration

### 1. Multi-Database Abstraction Layer (FastAPI Engine Adapters)
- [ ] Abstract connection testing, SCIM simulation execution, and engine-specific capability filtering behind a unified settings adapter interface.
- [ ] **Databricks Unity Catalog Adapter:**
  - [ ] Implement Unity Catalog PAT / Service Principal connection tester.
  - [ ] Implement Workspace Account SCIM API simulation driver.
- [ ] **Google Cloud BigQuery / PostgreSQL Adapter:**
  - [ ] Implement Vault secret retrieving drivers and `pg_catalog` privilege validator.
  - [ ] Implement BigQuery IAM / Postgres role provisioning SCIM event simulator.

### 2. Sub-Tab 1: Navigation Visibility Advanced Enhancements
- [ ] **Target Engine Dynamic Capability Filter:**
  - [ ] Auto-hide engine-specific tabs (e.g., Snowflake Virtual Warehouse Auditor) when switching to incompatible target engines.
- [ ] **Strict Production Lockout Guardrail:**
  - [ ] Hard-lock and hide development/simulation tools whenever `ENVIRONMENT_TIER = PRODUCTION`.

### 3. Sub-Tab 2: SCIM Simulation Advanced Enhancements
- [ ] **Production Guardrail Safety Check:**
  - [ ] Pre-execution host analyzer refusing to execute simulated SCIM DDLs if target matches production parameters.
- [ ] **Automated Governance Impact Evaluator:**
  - [ ] Predict resulting SoD conflict resolutions and RLS policy adjustments prior to firing simulated SCIM payloads.

### 4. Sub-Tab 3: Engine Connections Advanced Enhancements
- [ ] **Enterprise Vault Auto-Rotation:**
  - [ ] Direct integration with HashiCorp Vault / AWS Secrets Manager for zero-downtime key rotation.
- [ ] **Automated Least-Privilege Security Auditor:**
  - [ ] Real-time checker flagging over-privileged connection accounts (e.g., warning if `ACCOUNTADMIN` or superuser is used).

### 5. Sub-Tab 4: Governance Defaults Advanced Enhancements
- [ ] **Multi-Channel Notification Router:**
  - [ ] Severity-based alert dispatching (CRITICAL $\rightarrow$ PagerDuty/Slack, WARNING $\rightarrow$ Daily Teams Digest).
- [ ] **Hard Ceiling Exception Expiration Daemon:**
  - [ ] Background daemon enforcing maximum un-bypassable exception lease ceilings.

### 6. Sub-Tab 5: Platform RBAC Advanced Enhancements
- [ ] **Time-Bound Break-Glass System with CISO Alerting:**
  - [ ] Multi-signature approval for temporary `PLATFORM_ADMIN` elevation with automatic session revocation.
- [ ] **Immutable InterLock Internal Ledger:**
  - [ ] Append-only logging capturing every internal platform settings modification.

---

## Phase 3: Testing & Quality Assurance

- [ ] **Backend Unit & Integration Tests (pytest)**
  - [ ] Test Backend API 403 authorization block when attempting direct URL access to hidden tabs.
  - [ ] Test Production Safety Lock refusal when target database host points to production cluster.
  - [ ] Test Least-Privilege Auditor detection of over-privileged service roles.
  - [ ] Test Hard Ceiling Exception Expiration scheduler.
- [ ] **Frontend Component & Integration Tests (Jest / React Testing Library)**
  - [ ] Test Navigation Matrix role-based UI suppression and DOM element removal.
  - [ ] Test Auditor View Toggle preview state switching.
  - [ ] Test SCIM Event Generator payload builder and impact preview rendering.
  - [ ] Test Connection Test & Key Rotation button workflows.
- [ ] **End-to-End Tests (Playwright / Cypress)**
  - [ ] E2E Test: Register Database Connection $\rightarrow$ Fetch credentials from Vault $\rightarrow$ Execute Least-Privilege Audit $\rightarrow$ Save Connection.
  - [ ] E2E Test: Select Mock SCIM User $\rightarrow$ Fire Deprovision Event $\rightarrow$ Verify simulated DDL generated $\rightarrow$ Confirm SoD resolution.
  - [ ] E2E Test: Request Emergency Break-Glass Elevation $\rightarrow$ Verify elevated access $\rightarrow$ Expire duration $\rightarrow$ Audit action in Platform Ledger.
