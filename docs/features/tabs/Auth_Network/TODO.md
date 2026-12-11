# TODO: Auth & Network

> Status key: `[✓]` complete in the React/FastAPI version · `[➔]` partially done · `[ ]` not started

> Last updated: 10/08/2026

## Phase 1: Basic Features (MVP)

### 1. Database Schema, Data Models & Core APIs (FastAPI)
- [ ] **Data Models & Schemas (Pydantic / SQLAlchemy)**
  - [ ] Define Pydantic request/response models for all 7 sub-tabs: Network Explorer, Authentication, Auth Policies, Network Policies, Compliance & Audit, Audit Logs, and Service Principals / Session & Tokens.
  - [ ] Create database models for local governance state (`GOV_AUTH_POLICIES`, `GOV_NETWORK_POLICIES`, `GOV_IDENTITY_ROSTER`, `GOV_SERVICE_PRINCIPALS`, `GOV_AUDIT_EVENTS`, `GOV_ACTIVE_SESSIONS`, `GOV_SYSTEM_LOGS`).
- [ ] **Core Governance Engine & Base Functions**
  - [ ] Build basic Auth Policy DDL generator (`CREATE AUTHENTICATION POLICY ...`, setting allowed auth methods/client types).
  - [ ] Build basic Network Policy DDL generator (`CREATE NETWORK POLICY ...`, setting allowed/blocked CIDR lists).
  - [ ] Build basic Session Abort executor (`SYSTEM$ABORT_SESSION(session_id)`).
  - [ ] Build Credential Age & RSA Key Fingerprint reader (`RSA_PUBLIC_KEY`, `RSA_PUBLIC_KEY_2`).
  - [ ] Build Audit Telemetry Log Ingestion engine for database access and session events.
- [ ] **Core API Endpoints (`/api/v1/auth-network/...`)**
  - [ ] **Network Explorer (`/topology`):** Fetch connection telemetry, active subnet mappings, and stale CIDR flags.
  - [ ] **Authentication (`/identities`):** Fetch identity classification roster, SSO adoption rate, and local password usage.
  - [ ] **Auth Policies (`/auth-policies`):** CRUD operations for policy definitions, tier assignments, and mode configuration.
  - [ ] **Network Policies (`/network-policies`):** CRUD operations for network policies, scope bindings, and auto-expiration schedules.
  - [ ] **Compliance (`/compliance`):** List real-time drift alerts, regulatory compliance states, and log events.
  - [ ] **Audit Logs (`/audit`):** Query filtered audit event streams, severity levels, and event deep-dives.
  - [ ] **Service Principals & Key-Pairs (`/service-principals`):** List non-human identities, key ages, and owner contacts.
  - [ ] **Session & Tokens (`/sessions`):** List active live sessions, OAuth/PAT tokens, and trigger basic session termination.

### 2. Tab Shells & Core UI Components (React)
- [ ] **Tab Navigation Shell**
  - [ ] Construct primary sub-navigation bar to switch between Network Explorer, Authentication, Auth Policies, Network Policies, Compliance, Audit Logs, Service Principals, and Session & Tokens.
- [ ] **Sub-Tab 1: Network Explorer UI**
  - [ ] Dynamic Network Topology & Concurrency Map component.
  - [ ] Subnet Analysis Grid & Selected Subnet Forensics drawer.
- [ ] **Sub-Tab 2: Authentication Management UI**
  - [ ] Identity State Summary Cards & User Identity Roster table.
  - [ ] Identity Drift & Remediation Workbench drawer.
- [ ] **Sub-Tab 3: Auth Policies UI**
  - [ ] Policy Summary Metrics & Policy Definition Catalog table.
  - [ ] Policy Editor & Rule Configurator form.
- [ ] **Sub-Tab 4: Network Policies UI**
  - [ ] Network Policy Roster table & CIDR Configurator form.
  - [ ] Temporary Access Expiration Scheduler controls.
- [ ] **Sub-Tab 5: Compliance UI**
  - [ ] Compliance Posture Summary cards & Governance Drift Event stream.
  - [ ] Forensic Investigator Workbench panel.
- [ ] **Sub-Tab 6: Audit Logs UI**
  - [ ] Audit Stream & Event Metrics summary bar.
  - [ ] Real-Time Unified Audit Event Stream table & Event Inspector drawer.
- [ ] **Sub-Tab 7: Service Principals & Key-Pairs UI**
  - [ ] Service Account Inventory grid & Key-Pair Rotation Workbench.
- [ ] **Sub-Tab 8: Session & Token Security UI**
  - [ ] Active Session & Token Monitor grid & Session Forensics panel.

### 3. Native Engine Driver (Single Engine - Snowflake)
- [ ] Implement Snowflake Native Security Adapter:
  - [ ] Execute Auth Policy DDL (`CREATE / ALTER AUTHENTICATION POLICY`, `ALTER USER SET AUTHENTICATION POLICY`).
  - [ ] Execute Network Policy DDL (`CREATE / ALTER NETWORK POLICY`, `ALTER ACCOUNT / USER SET NETWORK_POLICY`).
  - [ ] Execute Session Termination DDL (`SYSTEM$ABORT_SESSION(session_id)`).
  - [ ] Read Telemetry & Log Views (`ACCOUNT_USAGE.LOGIN_HISTORY`, `QUERY_HISTORY`, `SESSIONS`, `SHOW USERS`, `SHOW NETWORK POLICIES`).

---

## Phase 2: Advanced Features, Guardrails & Integration

### 1. Multi-Database Abstraction Layer (FastAPI Engine Adapters)
- [ ] Abstract auth policies, network perimeter, audit telemetry, and session management behind a unified engine adapter interface.
- [ ] **Databricks Unity Catalog Adapter:**
  - [ ] Implement Workspace Security Configuration and IP Access Lists API (`/api/2.0/ip-access-lists`).
  - [ ] Implement Service Principals API, Token/API Restrictions, and System Tables (`system.access.audit`).
- [ ] **AWS Redshift / PostgreSQL Adapter:**
  - [ ] Implement Client Auth Config (`pg_hba.conf`), VPC Security Groups, and IAM Condition Keys.
  - [ ] Implement `pg_stat_activity`, `sys_connection_log`, and `pg_terminate_backend(pid)`.

### 2. Sub-Tab 1: Network Explorer Advanced Enhancements
- [ ] **Stale IP Allowlist Purge Engine:**
  - [ ] Compare active login telemetry (`CLIENT_IP`) against network policies to identify subnets with 0 logins over 30/60/90 days.
  - [ ] Dynamic Cloud NAT Gateway Exception Guardrail to prevent auto-purging tagged batch pipeline NAT IPs.
- [ ] **Subnet Breadth & CIDR Risk Scanner:**
  - [ ] Flag broad subnets (`/16` or broader) that risk exposing the warehouse to untrusted multi-tenant cloud spaces.

### 3. Sub-Tab 2: Authentication Management Advanced Enhancements
- [ ] **SSO Bypass & Password Exposure Detector:**
  - [ ] Real-time queue flagging human accounts logging in via local passwords; auto-calculate organizational SSO Adoption Rate (%).
  - [ ] 1-Click SSO Conversion and Password Disable workbench.
- [ ] **MFA Enrollment & Break-Glass Safeguard:**
  - [ ] Audit MFA registration (`HAS_MFA`) across privileged accounts (`ACCOUNTADMIN`, `SECURITYADMIN`).
  - [ ] Break-Glass Admin Exemption Engine: Exempt designated emergency accounts from mandatory SSO, but enforce hardware MFA and strict password expiration.

### 4. Sub-Tab 3: Auth Policies Advanced Enhancements
- [ ] **Phased Rollout & Grace Period Engine:**
  - [ ] Multi-mode enforcement parser: `Audit Only` (log violations), `Grace Period` (30-day countdown notification), and `Strict Enforcement`.
- [ ] **Admin Self-Lockout & Account Loss Prevention Check:**
  - [ ] Safety pre-screener validating that modifying an admin policy or client binding (`SNOWSIGHT`) will not lock out 100% of available `ACCOUNTADMIN` accounts.

### 5. Sub-Tab 4: Network Policies Advanced Enhancements
- [ ] **Interactive IP Sandbox Simulator:**
  - [ ] Pre-execution testing engine allowing admins to test whether a given client IP address will be `ALLOWED` or `BLOCKED` for a target user/policy.
- [ ] **Partner Isolation & Auto-Expiration Scheduler:**
  - [ ] Enforce partner network isolation and schedule background daemon auto-teardown for temporary contractor IP rules.
- [ ] **Admin Self-Lockout Safeguard:**
  - [ ] Intercept network policy applications to verify that the active admin's current IP address is explicitly included in the allowed list.

### 6. Sub-Tab 5: Compliance Advanced Enhancements
- [ ] **Automated Security Drift Engine:**
  - [ ] Poll engine state and compare active network/auth policies against InterLock's **Desired Baseline Model**.
  - [ ] Auto-remediation workflow generating and staging fix DDL for unauthorized changes (e.g., `0.0.0.0/0` additions).
- [ ] **1-Click Compliance Audit Evidence Pack Generator:**
  - [ ] Export auditor-ready compliance packages (PDF/CSV/JSON) mapped directly to SOC2 (CC6.1, CC6.6), PCI-DSS v4.0 (1.3, 8.3), and HIPAA (§ 164.312).
- [ ] **Log Ingestion Latency Compensation Indicator:**
  - [ ] Render latency status alerts when engine audit log delays (e.g., Snowflake `ACCOUNT_USAGE` up to 45 mins) affect real-time view windows.

### 7. Sub-Tab 6: Audit Logs Advanced Enhancements
- [ ] **Real-Time SIEM Streaming Engine:**
  - [ ] Configure outbound Webhook, S3, and GCS streaming pipelines for real-time delivery of audit logs to Splunk, Datadog, and Sentinel.
- [ ] **Audit Burst Aggregation & Noise Suppression:**
  - [ ] Implement event deduplication and burst suppression algorithms to collapse repeated login failure bursts from single IP sources into single alert summaries.

### 8. Sub-Tab 7: Service Principals & Key-Pairs Advanced Enhancements
- [ ] **Zero-Downtime RSA Key-Pair Rotation Workbench:**
  - [ ] Interactive staging pipeline leveraging dual keys (`RSA_PUBLIC_KEY` and `RSA_PUBLIC_KEY_2`) with secondary key connection testing and key promotion.
- [ ] **Interactive Browser Login Detector & Expiration Alerts:**
  - [ ] Alert on service accounts (`TYPE = SERVICE`) logging into browser UIs (`SNOWSIGHT`) or using local passwords.
  - [ ] Automated Slack/Email alert dispatchers at 30, 14, and 1-day thresholds prior to key expiration.

### 9. Sub-Tab 8: Session & Token Security Advanced Enhancements
- [ ] **Geographic IP Hopping & Anomaly Inspector:**
  - [ ] Detect active session tokens changing geographical locations (e.g., USA to Europe) without re-authentication, accounting for corporate VPN allowlists.
- [ ] **Emergency Session Kill-Switch Workbench:**
  - [ ] 1-click execution to kill live anomalous sessions (`SYSTEM$ABORT_SESSION`), cancel running queries, and revoke active PAT/OAuth tokens.

---

## Phase 3: Testing & Quality Assurance

- [ ] **Backend Unit & Integration Tests (pytest)**
  - [ ] Test IP Simulator resolution logic against complex CIDR allow/block overlaps.
  - [ ] Test admin lockout prevention pre-screeners for network and auth policy alterations.
  - [ ] Test dual key-pair rotation staging state transitions.
  - [ ] Test audit event filtering and SIEM outbound streaming payload formatting.
- [ ] **Frontend Component & Integration Tests (Jest / React Testing Library)**
  - [ ] Test Network Policy Editor CIDR validation and Auto-Expiration date picker rendering.
  - [ ] Test Emergency Session Kill-Switch action triggers and confirmation state rendering.
  - [ ] Test Audit Stream table filtering and Event Inspector metadata drawer.
- [ ] **End-to-End Tests (Playwright / Cypress)**
  - [ ] E2E Test: Simulate out-of-band network policy drift $\rightarrow$ Drift Detection alert $\rightarrow$ 1-Click Auto-Remediation execution.
  - [ ] E2E Test: Zero-downtime RSA key rotation flow $\rightarrow$ Stage key $\rightarrow$ Verify connection $\rightarrow$ Revoke primary key.
  - [ ] E2E Test: Audit Event Stream log query $\rightarrow$ Filter high-risk event $\rightarrow$ Trigger SIEM export.
