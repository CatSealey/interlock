# TODO: User Management

> Status key: `[✓]` complete in the React/FastAPI version · `[➔]` partially done · `[ ]` not started

> Last updated: 10/08/2026

## Phase 1: Basic Features (MVP)

### 1. Database Schema, Data Models & Core APIs (FastAPI)
- [✓] **Data Models & Schemas (Pydantic / SQLAlchemy)**
  - [✓] Define Pydantic request/response models for all 6 sub-tabs: User Provisioning, Role & SoD Assignment, User Offboarding, Credentials & Tokens, Partner Access, and Service Accounts.
  - [✓] Create database models for local identity governance metadata (`GOV_USERS`, `GOV_SOD_RULES`, `GOV_CREDENTIALS`, `GOV_PARTNER_SPONSORS`, `GOV_SERVICE_PRINCIPALS`, `GOV_USER_AUDIT_LOG`).
- [✓] **Core User Engine & Base Functions**
  - [✓] Build basic User Provisioning DDL generator (`CREATE USER ... TYPE = PERSON`, setting defaults for warehouse/role).
  - [✓] Build basic Role Assignment evaluator checking direct user-role grants.
  - [✓] Build 1-stage Offboarding Disablement generator (`ALTER USER ... SET DISABLED = TRUE`).
  - [✓] Build basic Credential Inventory reader for tracking key age and PAT lifespan.
- [✓] **Core API Endpoints (`/api/v1/users/...`)**
  - [✓] **Provisioning (`/provisioning`):** List queue, configure attributes, and execute basic dry-run DDL.
  - [✓] **Role & SoD (`/sod`):** List assigned user roles, run basic pre-screener checks, and process role grants.
  - [✓] **Offboarding (`/offboarding`):** Fetch offboarding queue, trigger soft-locks, and reassign basic object ownership.
  - [✓] **Credentials (`/credentials`):** List active credentials, PAT tokens, and RSA keys.
  - [✓] **Partner Access (`/partners`):** Fetch partner roster, map internal sponsors, and set contract end dates.
  - [✓] **Service Accounts (`/service-accounts`):** List non-human identities and application owners.

### 2. Tab Shells & Core UI Components (React)
- [✓] **Tab Navigation Shell**
  - [✓] Construct primary navigation bar to switch between User Provisioning, Role & SoD Assignment, User Offboarding, Credentials & Tokens, Partner Access, and Service Accounts.
- [✓] **Sub-Tab 1: User Provisioning UI**
  - [✓] Provisioning Queue & Identity Type Selector (Human SSO, Service Principal, Break-Glass).
  - [✓] Attribute & Metadata Configurator form (Warehouse, Default Role, Email).
- [✓] **Sub-Tab 2: Role & SoD Assignment UI**
  - [✓] User Role Inventory list and Real-Time SoD Conflict Pre-Screener alert banner.
  - [✓] Time-Bound Expiration picker for temporary access grants.
- [✓] **Sub-Tab 3: User Offboarding UI**
  - [✓] Offboarding Queue grid and Object Dependency Transfer Inspector table.
  - [✓] Staged Offboarding Execution Workbench controls.
- [✓] **Sub-Tab 4: Credentials & Tokens UI**
  - [✓] Credential Health Summary cards and Credential & Token Roster grid.
- [✓] **Sub-Tab 5: Partner Access UI**
  - [✓] Partner User Roster table and Internal Sponsor Assignment view.
- [✓] **Sub-Tab 6: Service Accounts UI**
  - [✓] Service Account Inventory listing integration tools, owners, and auth modes.

### 3. Native Engine Driver (Single Engine - Snowflake)
- [✓] Implement Snowflake Native Identity Adapter:
  - [✓] Execute User Creation DDL (`CREATE USER <name> TYPE = PERSON ...`).
  - [✓] Execute Role Grant/Revoke DDL (`GRANT ROLE <role> TO USER <usr>`, `REVOKE ROLE ...`).
  - [✓] Execute User Disable & Session Abort DDL (`ALTER USER ... SET DISABLED = TRUE`, `SYSTEM$ABORT_SESSION`).
  - [✓] Execute Ownership Transfer DDL (`GRANT OWNERSHIP ON <object> TO ROLE <target_role>`).

---

## Phase 2: Advanced Features, Guardrails & Integration

### 1. SCIM 2.0 Ingestion & Synchronization Engine
- [ ] **Inbound SCIM 2.0 Webhook Endpoints (`/v2`)** *(only read-only SCIM monitoring exists — activity, status, health, summary; no ingestion surface)*
  - [ ] Implement standard SCIM user routes (`POST /v2/Users`, `GET /v2/Users/{id}`, `PUT`, `PATCH`).
  - [ ] Implement custom SCIM schema extension parser (`urn:ietf:params:scim:schemas:extension:interlock:2.0:User`) for database-specific default roles, warehouses, and tags.
  - [ ] Intercept SCIM group updates (`PATCH /v2/Groups/{id}`) for pre-grant SoD checks; synchronously return SCIM HTTP 409 errors on conflicts. *(the screening logic exists, but nothing calls it from a SCIM route)*
  - [ ] Map SCIM deactivation (`PATCH /v2/Users/{id}` with `"active": false`) directly to Stage 1 offboarding soft-lock.
- [ ] **Outbound SCIM Sync & SCIM Loop Protection**
  - [ ] Send outbound SCIM patches (`PATCH /v2/Groups/{id}`) to IdP when time-bound roles expire or partner contracts terminate.
  - [ ] Build SCIM Re-Grant Loop Prevention daemon to permanently block re-grants of revoked SoD roles until exception tickets are approved.
  - [➔] Defer physical SCIM `DELETE /v2/Users/{id}` processing until Stage 2 object reassignment completes and grace period expires. *(step ordering + grace-period blockers enforced locally; no SCIM DELETE handler to defer)*

### 2. Multi-Database Abstraction Layer (FastAPI Engine Adapters)
- [✓] Abstract user lifecycle, role grants, network policies, and credentials behind a unified engine adapter interface. *(`UserGovernanceGateway` + factory, with a read-only fallback for unimplemented providers)*
- [ ] **Databricks Unity Catalog Adapter:** *(falls through to the unsupported/read-only gateway)*
  - [ ] Implement Databricks SCIM Users & Groups API integrations.
  - [ ] Implement Service Principal creation, Group grants, and Account Group inheritance checks.
  - [ ] Implement IP Access Lists per Principal for partner network isolation.
- [ ] **PostgreSQL / Redshift Adapter:**
  - [ ] Implement Postgres Role DDL (`CREATE ROLE <name> WITH LOGIN`, `ALTER ROLE ... NOLOGIN`).
  - [ ] Implement `pg_has_role()` recursive queries for indirect inheritance checking.
  - [ ] Implement `REASSIGN OWNED BY <usr> TO <role>` and `pg_terminate_backend(pid)`.

### 3. Sub-Tab 1: User Provisioning Advanced Enhancements
- [✓] **Identity Archetype Provisioning Templates:**
  - [✓] Human Standard (SSO) Template: Disables local password, binds corporate SAML, assigns default warehouse and `HUMAN_STANDARD` auth policy.
  - [✓] Service Principal Template: Enforces application owner email, business justification, and RSA key-pair/PAT auth.
  - [✓] Break-Glass Admin Template: Enforces local password + hardware MFA with short password expiration.
- [✓] **Attribute-Based Access Control (ABAC) Tag Ingestion:**
  - [✓] Map SCIM attributes (`department`, `region`, `cost_center`) directly into Snowflake User Comments or User Tags to fuel RLS policies.
  - [➔] Duplicate username collision detection engine with 1-click account aliasing. *(detection + plan warnings via `/collisions`; no 1-click aliasing action)*

### 4. Sub-Tab 2: Role & SoD Assignment Advanced Enhancements
- [✓] **Indirect Inheritance SoD Evaluator:**
  - [✓] Recursive graph traversal engine to evaluate indirect inheritance conflicts (`GRANT ROLE A TO ROLE B TO USER`). *(effective-role expansion with inheritance paths on each conflict)*
  - [✓] SoD Rule Engine mapping critical risk rules (e.g., `ROLE_TRADER` vs `ROLE_TRADE_APPROVER`).
- [➔] **Time-Bound Expiration & Auto-Revocation Daemon:**
  - [➔] Background daemon executing `REVOKE ROLE` DDL automatically when access expiration timestamp is reached. *(`/assignments/revoke-expired` does the work, but must be triggered manually — no scheduler)*
  - [✓] Circular Role Dependency detector blocking loops (`Role A -> Role B -> Role A`). *(shared RBAC hierarchy validator)*
- [✓] **Break-Glass SoD Exception Workbench:**
  - [✓] Dual-approval workflow (Department Head + Compliance Officer) with justification tracking before executing override DDL. *(also rejects same-person dual sign-off)*

### 5. Sub-Tab 3: User Offboarding Advanced Enhancements
- [✓] **Complete 3-Stage Offboarding Pipeline:**
  - [✓] **Stage 1:** Immediate soft-lock (`DISABLED = TRUE`) + instant session termination (`SYSTEM$ABORT_SESSION`).
  - [✓] **Stage 2:** Automated dependency scanning, object ownership reassignment (`GRANT OWNERSHIP`), and role/key revocation.
  - [✓] **Stage 3:** Deferred physical drop (`DROP USER`) following a 30-day grace period.
- [✓] **Offboarding Audit Certificate & Safeguards:**
  - [✓] Generate 1-click auditor-ready proof certificate with exact timestamps of disablement, role revokes, and key terminations.
  - [✓] Offboarding guardrail blocking hard-deletion of shared service accounts and alerting application owners. *(shared-account blocker on the drop step)*

### 6. Sub-Tab 4: Credentials & Tokens Advanced Enhancements
- [✓] **Zero-Downtime Dual Key-Pair Rotation Workbench:**
  - [✓] Staging pipeline for secondary keys using `RSA_PUBLIC_KEY_2`.
  - [✓] Secondary key connection verifier, primary key clearing, and key promotion workflow.
- [➔] **PAT Lifespan & SSO Alignment Auditor:**
  - [➔] Automated PAT lifespan enforcement daemon revoking non-compliant tokens. *(`/revoke-expired-pats` + `/enforce-rotation-schedule` endpoints; manual trigger only)*
  - [✓] Local password security auditor flagging non-MFA accounts and generating remediation DDL (`ALTER USER ... UNSET PASSWORD`).
  - [ ] Automated expiration alerts via Slack/Email at 30, 14, and 1-day intervals. *(days-to-expiry computed and surfaced; the notification service has no Slack/email transport)*

### 7. Sub-Tab 5: Partner Access Advanced Enhancements
- [✓] **Internal Sponsor Accountability System:**
  - [✓] Enforce mandatory internal business sponsor assignment and monthly sponsor re-attestation workflows.
  - [➔] Sponsor offboarding escalation reassigning partner accounts to the departing sponsor's manager. *(orphaned-sponsorship detection + manual reassign; no automatic escalation to a manager)*
- [✓] **Network Perimeter & Masking Verification:**
  - [✓] Partner Network Policy configurator binding users strictly to vendor corporate CIDR blocks.
  - [✓] Verification engine ensuring partner roles are bound strictly to masked views or RLS policies.

### 8. Sub-Tab 6: Service Accounts Advanced Enhancements
- [➔] **Interactive UI Login Guard:**
  - [✓] Authentication Policy enforcement engine blocking service accounts (`TYPE = SERVICE`) from interactive web browser UI (`SNOWSIGHT`) logins.
  - [ ] Automatic exclusion of `TYPE = SERVICE` accounts from standard SCIM human sync rules. *(no SCIM sync path to exclude them from)*
- [✓] **Compute Burn & Cost Attribution Summary:**
  - [✓] Warehouse credit consumption parser tracking credit spend per service account and mapping costs to business units.
  - [✓] Service account lockout safeguard preventing auto-disablement of quarterly/annual batch pipeline accounts during inactivity sweeps.

---

## Phase 3: Testing & Quality Assurance

- [➔] **Backend Unit & Integration Tests (pytest)** *(user model + provider auth expiry tests only; none of the governance services below are covered)*
  - [ ] Test recursive graph traversal for indirect SoD role inheritance conflict detection.
  - [ ] Test SCIM endpoint response handling (HTTP 409 on SoD conflict, HTTP 200 on Stage 1 soft-lock).
  - [ ] Test dual key-pair rotation staging logic (`RSA_PUBLIC_KEY` and `RSA_PUBLIC_KEY_2`).
- [ ] **Frontend Component & Integration Tests (Jest / React Testing Library)** *(no frontend test setup in the repo)*
  - [ ] Test Real-Time SoD Pre-Screener alert banners rendering upon selecting conflicting roles.
  - [ ] Test Offboarding Execution Workbench stage progress controls.
- [ ] **End-to-End Tests (Playwright / Cypress)**
  - [ ] E2E Test: Full User Offboarding flow from SCIM deactivation signal $\rightarrow$ Stage 1 Soft-Lock $\rightarrow$ Dependency Reassignment $\rightarrow$ Offboarding Certificate Export.
  - [ ] E2E Test: Provisioning partner account $\rightarrow$ Network Policy binding $\rightarrow$ Expiration auto-teardown trigger.
