# TODO: RBAC Orchestration

> Status key: `[✓]` complete in the React/FastAPI version · `[➔]` partially done · `[ ]` not started

> Last updated: 17/08/2026

> Integration setup: the RBAC Governance Setup tab provides a backend-driven capability inventory, configuration prerequisites, and activation steps for OIDC/MFA, approvals, scheduling, telemetry, and provider adapters. Protected actions remain blocked until backend verification; the UI never treats a placeholder as an active security control.

## Phase 1: Basic Features (MVP)

### 1. Database Schema, Data Models & Core APIs (FastAPI)
- [✓] **Data Models & Schemas (Pydantic / SQLAlchemy)**
  - [✓] Define Pydantic request/response models for all 7 tabs: Account Roles, Quick Start Templates, Database Roles, Lifecycle, Mutation Studio, Drift, and Guardrails.
  - [✓] Create database models for local governance metadata tracking (`ACCESS_PRIVILEGES`, `ACCESS_HIERARCHY`, `MANAGED_DATABASES`, `MANAGED_DATABASES_FROM_SHARES`, `RBAC_AUDIT_LOG`).
- [✓] **Core Graph & Hierarchy Engine**
  - [✓] Implement recursive utility functions to construct parent-child account role DAG structures.
  - [✓] Build a **Circular Inheritance Validator** to inspect DAG modifications and reject circular loops (e.g., $A \rightarrow B \rightarrow A$).
- [➔] **Core API Endpoints (`/api/v1/...`)**
  - [✓] **Account Roles (`/roles`):** Fetch hierarchy graph, retrieve role detail, create basic role, and archive role.
  - [✓] **Templates (`/templates`):** Fetch available blueprints (Medallion, HIPAA, Finance SoD) and execute basic template application.
  - [✓] **Database Roles (`/database-roles`):** Fetch access matrix grid data and onboard managed databases.
  - [✓] **Lifecycle (`/lifecycle`):** Aggregate managed-role lifecycle and bespoke review-cycle status for the provisioning workbench. *(User Offboarding is correctly owned by User Management.)*
  - [➔] **Mutation (`/mutation`):** Submit staged grant/revoke modifications and retrieve delta preview. *(live provider-backed preview and durable `PENDING_APPROVAL` staging complete; approval execution awaits OIDC setup)*
  - [✓] **Drift (`/drift`):** Return compliance alignment score and detected Type A / Type B drift exceptions.
  - [✓] **Guardrails (`/guardrails`):** Return daemon status, whitelist config, and active SoD policy rules.

### 2. Tab Layouts & UI Shells (React)
- [✓] **Tab Shell & Global Navigation**
  - [✓] Build high-level navigation header for switching across all 7 operational tabs.
- [➔] **Tab 1: Account Roles Visualizer**
  - [✓] Integrate graph library (React Flow or Cytoscape.js) to render account role DAG nodes and edges.
  - [✓] Render Contextual Action Inspector showing ancestry, downstream inherited roles, and active user counts.
- [➔] **Tab 2: Templates Gallery**
  - [✓] Build blueprint selection cards and basic Conflict Strategy selection interface. *(Merge & Append and Dry-Run / Audit are available; destructive strategies remain approval-gated)*
- [✓] **Tab 3: Database Roles Matrix**
  - [✓] Build interactive Access Control Matrix Grid mapping Account Roles to DB/Schema access levels (`DB__<DB>__<LEVEL>`, `SC__<SCHEMA>__<LEVEL>`).
- [➔] **Tab 4: Lifecycle Workbench**
  - [➔] Form for role creation with basic naming rule inputs (`[PREFIX]__[FUNCTION/DATABASE]__[SUFFIX]`). *(React form now generates and creates `PREFIX__ACCESS_LEVEL` roles with scope, parent, and bespoke owner; recertification cycles remain incomplete)*
- [➔] **Tab 5: Mutation Studio**
  - [➔] Tree browser mapping database objects to permissions (`USAGE`, `SELECT`, `INSERT`, `UPDATE`, `OWNERSHIP`) with a staged delta preview box. *(live object-scoped matrix, provider delta, durable staging, and pending queue complete; no object tree or approval execution)*
- [✓] **Tab 6: Reconciliation & Drift Center**
  - [✓] Render Compliance Scorecard widget and dual categorization grid for Type A (Missing) vs Type B (Rogue) drifts.
- [➔] **Tab 7: Guardrails & Auto-Revoke**
  - [➔] Self-Healing Daemon status toggle and SoD conflict policy list UI. *(config/rules/expired-grants tabs done; SoD policy list is on its own page)*

### 3. Native Engine Driver (Single Engine - Snowflake)
- [✓] Implement Snowflake Native Adapter:
  - [✓] Generate standard SQL DDL (`CREATE ROLE`, `GRANT ROLE <child> TO ROLE <parent>`, `GRANT <priv> ON <obj> TO ROLE`).
  - [✓] Parse live metadata via `SHOW GRANTS` queries and `SHOW DATABASES` scans.

---

## Phase 2: Advanced Features, Guardrails & Integration

### 1. Multi-Database Abstraction Layer (FastAPI Engine Adapters)
- [✓] Abstract role, hierarchy, and grant operations behind a unified Engine Adapter interface.
- [➔] **Databricks Unity Catalog Adapter:**
  - [➔] Implement group creation, nested group membership via SCIM/UC REST APIs, and Unity Catalog Information Schema scanning. *(client, dialect and execution gateway exist; SCIM nesting/UC scanning incomplete)*
- [ ] **PostgreSQL / Redshift Adapter:**
  - [ ] Implement DDL generation (`CREATE ROLE <name> NOLOGIN`, `GRANT <child> TO <parent>`).
  - [ ] Query recursive role structures using `pg_has_role()` CTEs and `information_schema` views.

### 2. Tab 1: Account Roles Advanced Enhancements
- [➔] **Multi-Overlay DAG Engine:**
  - [✓] *Drift Overlay:* Highlight drifted nodes in red and time-bound grants in amber via explicit overlay toggles.
  - [✓] *Activity Heatmap:* Calculate node shading using query execution staleness ($0$ executions over 90 days = gray; high volume = deep blue). *(implemented via `last_query_execution` timestamps and activity overlay color scaling in the hierarchy renderer)*
  - [✓] *Temporary Grants Overlay:* Highlight time-bound expiring grants in 🟡 Yellow.
- [➔] **Search & Lineage Isolation Filters:**
  - [✓] Ancestry/Descendant Isolation filter to focus exclusively on upstream/downstream paths of a selected role.
  - [✓] Object Access Search (e.g., `PROD_DB.RAW_SCH`) to highlight all roles holding direct/inherited rights.
- [✓] **Scaling & Virtualization:** Auto-collapse DAG branches deeper than 2 levels when environment exceeds 500 total roles, with a show-all override.

### 3. Tab 2: Migration & Conflict Resolution Engine
- [➔] **Resolution Mode Selector Backend Logic:**
  - [✓] *Merge & Append:* Preserve existing grants, append missing template nodes.
  - [ ] *Takeover & Align:* Overwrite hierarchy links to force strict alignment.
  - [ ] *Clean Slate:* Multi-party authorization flow requiring user to type `CONFIRM DESTRUCTIVE OVERWRITE` and complete MFA before dropping unmanaged roles.
  - [✓] *Dry-Run / Audit:* Run read-only delta simulation plans.
- [✓] **Large Scale Auto-Routing:** Recommend and link to Migration Studio from a template dry-run if $>50$ unmanaged roles are detected.

### 4. Tab 3: Access Matrix & Discovery Automation
- [➔] **Automated Discovery Engine:**
  - [➔] Periodically scan targets (`SHOW DATABASES`, schema catalog metadata) to discover unmanaged databases or new schemas and flag them for onboarding. *(on-demand `/databases/unmanaged` + Discovery tab; no periodic scheduler)*
- [ ] **Data Share Guardrail:** Detect imported shares (`IS_IMPORTED_SHARE = TRUE`) and constrain generated grants strictly to read-only (`USAGE`, `SELECT`).
- [✓] **Control Schema Auto-Provisioner:** Execute bootstrap scripts to create `INTERLOCK_DB.INTERLOCK_CONTROLS` if missing upon first setup.

### 5. Tab 4: Advanced Lifecycle & Offboarding Engine
- [➔] **Bespoke Exception Registry:**
  - [➔] Enforce business owner email, justification, and $30/90/365$-day recertification cycles for bespoke roles (`IS_BESPOKE = TRUE`). *(metadata, allowed-cycle validation, and next-review data are captured; scheduled reminders await worker configuration)*
- [➔] **JIT Elevation & Expiration Scheduler:**
  - [➔] Build background worker to automatically revoke temporary elevated roles upon countdown timer completion. *(JIT modal + expiration/auto-revoke services; triggered manually, no resident worker)*
- [➔] **Atomic Offboarding Pipeline:**
  - [➔] Compute direct/indirect role trees for an offboarded user and execute atomic session termination (`SYSTEM$ABORT_SESSION`, `pg_terminate_backend`) and grant revocations. *(Snowflake session abort + revocations; not transactionally atomic, no PG path)*

### 6. Tab 5: Mutation Studio & Guarded Workflows
- [ ] **Four-Eyes Approval Handshake:**
  - [ ] Route high-risk role changes (`OWNER`, `ACCOUNTADMIN`, core schemas) into a `PENDING_APPROVAL` staging queue.
  - [ ] Prevent self-approval (block initiator from approving own request) and lock roles from concurrent mutations while pending.
- [ ] **Atomic Delta Script Generator:** Generate unified SQL scripts grouping `GRANT` and `REVOKE` steps into single transactions.

### 7. Tab 6: Reconciliation & Rogue Actor Attribution
- [➔] **Dual-Engine Drift Scanner:** Run background routines parsing cached access models vs live engine queries (`SHOW GRANTS`, Information Schema). *(cached-vs-live comparison implemented, but on request only)*
- [ ] **Rogue Actor Attribution:** Parse engine audit logs (`QUERY_HISTORY`, Databricks audit logs) to attribute out-of-band DDL changes to specific usernames or API keys.
- [ ] **Latency Fallback:** Execute real-time fallback queries when log tables lag before auto-remediating.

### 8. Tab 7: Self-Healing Daemon & Guardrails
- [➔] **Self-Healing Auto-Revoke Daemon:** Background worker executing every $N$ minutes (e.g., 15 mins) to automatically revoke unapproved Type B rogue grants. *(config + manual trigger endpoint; no scheduled loop)*
- [✓] **Protected Whitelist Hard-Lock:** Hardcoded guardrail blocking the engine from modifying core system roles (`ACCOUNTADMIN`, `SECURITYADMIN`, `USERADMIN`, `SYSADMIN`, `PUBLIC`).
- [ ] **Least Privilege Optimizer Cards:** Scan query history for grants inactive for $>90$ days and generate dismissal/apply optimization cards.
- [✓] **Emergency Circuit Breaker:** Pause auto-revoke and record an alert if a run exceeds the configurable 20-revocation default threshold.

### 9. Cross-Tab Navigation & Interoperability
- [➔] **Contextual Shortcuts:**
  - [➔] Node Inspection Drawer links deep-link to Tab 4 (Lifecycle), Tab 5 (Mutation Studio), and Tab 6 (Drift) passing state keys. *(selected role now carries into Mutation Studio, Lifecycle parent selection, and focused Drift; clone plans and URL params remain incomplete)*
- [ ] **Unsaved State Guard:** Global UI route listener showing warning modal when navigating away with unsaved form state.

---

## Phase 3: Testing & Quality Assurance

- [➔] **Backend Unit & Integration Tests (pytest)** *(suites exist for RBAC service, auto-revoke, guardrails, remediation, role grants)*
  - [✓] Test recursive graph cycle detection algorithm.
  - [ ] Test transactional rollback during partial DDL failure in template applications.
  - [ ] Test self-approval blocking logic in Four-Eyes approval workflow.
- [ ] **Frontend Component & Integration Tests (Jest / React Testing Library)**
  - [ ] Test matrix grid state updates correctly recalculate deterministic DDL preview.
  - [ ] Test cross-tab navigation preserves state parameters in URL query strings.
- [ ] **End-to-End Tests (Playwright / Cypress)**
  - [ ] E2E Test: Attempting to create a circular role link displays an error modal and halts DDL execution.
  - [ ] E2E Test: Clean Slate template execution requires MFA and exact text confirmation entry.

---

## Phase 4: OIDC, MFA & Approval Activation

> Prerequisite: configure a trusted OIDC issuer and audience. Until verification is active, RBAC mutation approvals and destructive migration actions remain fail-closed.

### 1. Identity Foundation
- [ ] Add backend configuration for `OIDC_ISSUER`, `OIDC_AUDIENCE`, JWKS discovery, permitted signing algorithms, and clock-skew tolerance.
- [ ] Implement JWT bearer-token validation against the issuer's JWKS, including issuer, audience, expiry, and subject validation.
- [ ] Introduce a provider-independent authenticated-actor dependency exposing subject, email, groups/roles, and authentication methods (`amr`).
- [ ] Add frontend OIDC client configuration and attach access tokens to API requests. Do not store tokens in local storage.
- [ ] Add an API readiness endpoint that reports OIDC configuration state without exposing secrets.

### 2. MFA Enforcement
- [ ] Define the accepted MFA `amr` values with the identity provider owner.
- [ ] Require a verified MFA claim for `OWNER`, protected-role, Clean Slate, and high-risk mutation actions.
- [ ] Return a structured `MFA_REQUIRED` response that the frontend can use to initiate the identity provider's step-up flow.
- [ ] Record actor identity, MFA state, token subject, and request correlation ID in the RBAC audit trail.

### 3. Four-Eyes Approval Workflow
- [ ] Extend `RBAC_MUTATION_REQUESTS` with requester identity, approver identities, required approval count, approval timestamps, rejection reason, and execution evidence.
- [ ] Derive high-risk status from privilege, target role, object classification, and protected-role policy.
- [ ] Prevent self-approval using the verified OIDC subject, not an editable client value.
- [ ] Lock a role/object mutation scope while a pending request exists; define explicit expiry and cancellation rules.
- [ ] Add list, detail, approve, reject, cancel, and execute endpoints with authorization checks at every transition.
- [ ] Execute approved mutations through the provider gateway only after approval quorum and MFA requirements are satisfied.

### 4. Destructive Migration Controls
- [ ] Require verified MFA, a `CONFIRM DESTRUCTIVE OVERWRITE` confirmation, and approval quorum before enabling Clean Slate.
- [ ] Persist a pre-execution migration plan, impacted objects, backup/export reference, and execution audit evidence.
- [ ] Keep Takeover & Align and Clean Slate disabled unless the approval workflow reports ready.

### 5. Validation & Operations
- [ ] Unit test token validation failures: unknown key, invalid issuer, wrong audience, expired token, and missing subject.
- [ ] Unit test self-approval prevention, scope locking, quorum, rejection, expiry, and MFA-required transitions.
- [ ] Integration test an approved mutation executes exactly once and records audit evidence.
- [ ] E2E test OIDC sign-in, MFA step-up, staged mutation approval, and Clean Slate confirmation.
- [ ] Document identity-provider setup, required claims, redirect URLs, key rotation, incident response, and break-glass operating procedure.
