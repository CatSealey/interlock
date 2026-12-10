# TODO: Integrations

> Status key: `[✓]` complete in the React/FastAPI version · `[➔]` partially done · `[ ]` not started

> Last updated: 10/08/2026

## Phase 1: Basic Features (MVP)

### 1. Database Schema, Data Models & Core APIs (FastAPI)
- [ ] **Data Models & Schemas (Pydantic / SQLAlchemy)**
  - [ ] Define Pydantic request/response models for all 10 sub-tabs: Audit Log, Custom Webhooks, Data Tools, Configuration, Identity Providers, Keys & Certificates, Network Rules, Testing, Credentials, and Notifications.
  - [ ] Create database models for local governance state (`GOV_INTEGRATIONS`, `GOV_NETWORK_RULES`, `GOV_SECRETS`, `GOV_KEYS_CERTS`, `GOV_IDP_CONFIG`, `GOV_WEBHOOKS`, `GOV_NOTIFICATION_ROUTING`, `GOV_AUDIT_LOGS`).
- [ ] **Core Governance Engine & Base Functions**
  - [ ] Build basic Secret Object & Reference generator (`CREATE SECRET ...`, setting encrypted string/OAuth).
  - [ ] Build basic Network Rule DDL generator (`CREATE NETWORK RULE ...`, setting allowed/blocked DNS and CIDRs).
  - [ ] Build basic External Access Integration DDL generator (`CREATE EXTERNAL ACCESS INTEGRATION ...`).
  - [ ] Build Credential Age & Key Fingerprint reader (`RSA_PUBLIC_KEY`, `RSA_PUBLIC_KEY_2`).
  - [ ] Build Outbound Call Executor & Diagnostic Ping runner.
- [ ] **Core API Endpoints (`/api/v1/integrations/...`)**
  - [ ] **Audit Log (`/audit`):** Query forensic telemetry, user/role egress calls, and latency metrics.
  - [ ] **Custom Webhooks (`/webhooks`):** CRUD operations for custom endpoints, HMAC keys, and event mappings.
  - [ ] **Data Tools (`/data-tools`):** Onboard service principals, warehouse resource caps, and credit usage.
  - [ ] **Configuration (`/configuration`):** Manage global timeouts, retry multipliers, and emergency kill-switches.
  - [ ] **Identity Providers (`/identity-providers`):** CRUD operations for SAML/OAuth endpoints and SCIM sync tokens.
  - [ ] **Keys & Certificates (`/keys-certs`):** Key pair generator, fingerprint registry, and certificate expiration trackers.
  - [ ] **Network Rules (`/network-rules`):** CRUD operations for network rules, scope bindings, and egress validators.
  - [ ] **Testing (`/testing`):** Trigger pre-flight handshakes, dry-run simulations, and health probes.
  - [ ] **Credentials (`/credentials`):** CRUD operations for secret bindings, rotation schedules, and usage access logs.
  - [ ] **Notifications (`/notifications`):** Manage channel routing, alert templates, and dead-letter queues.

### 2. Tab Shells & Core UI Components (React)
- [ ] **Tab Navigation Shell**
  - [ ] Construct primary sub-navigation bar to switch between Audit Log, Custom Webhooks, Data Tools, Configuration, Identity Providers, Keys & Certificates, Network Rules, Testing, Credentials, and Notifications.
- [ ] **Sub-Tab 1: Audit Log UI**
  - [ ] Quick Summary Metrics Bar & Configuration Grid table.
  - [ ] Forensic Telemetry Explorer & Contextual Inspection Drawer.
- [ ] **Sub-Tab 2: Custom Webhooks UI**
  - [ ] Webhook Endpoint Management grid & Creation Workbench modal.
  - [ ] Header & HMAC Security Configurator panel.
- [ ] **Sub-Tab 3: Data Tools UI**
  - [ ] Managed Tool Onboarding Wizard & Tool Inventory grid.
  - [ ] Warehouse Throttling & Credit Attribution dashboard.
- [ ] **Sub-Tab 4: Configuration UI**
  - [ ] Global Timeout & Retry Configurator form.
  - [ ] Global Emergency Kill-Switch panel.
- [ ] **Sub-Tab 5: Identity Providers UI**
  - [ ] Federation Config Workbench & SCIM Status grid.
  - [ ] Zombie Account Scanner panel.
- [ ] **Sub-Tab 6: Keys & Certificates UI**
  - [ ] Key Pair Generator form & Public Key Fingerprint Registry grid.
  - [ ] Certificate Expiration Monitor drawer.
- [ ] **Sub-Tab 7: Network Rules UI**
  - [ ] Ingress/Egress Rule Builder form & Network Rule Roster grid.
  - [ ] Real-Time Egress Connectivity Tester drawer.
- [ ] **Sub-Tab 8: Testing UI**
  - [ ] Pre-Flight Handshake Suite grid & Diagnostic Logs panel.
  - [ ] Mock Payload Simulator & Dry-Run Workbench form.
- [ ] **Sub-Tab 9: Credentials UI**
  - [ ] Encrypted Secret Store grid & Secret Registration Workbench.
  - [ ] Secret Access Audit Trail panel.
- [ ] **Sub-Tab 10: Notifications UI**
  - [ ] Channel Routing & Escalation Matrix table.
  - [ ] Template Engine & Dead-Letter Queue (DLQ) manager panel.

### 3. Native Engine Driver (Single Engine - Snowflake)
- [ ] Implement Snowflake Native Security & External Access Adapter:
  - [ ] Execute Secret DDL (`CREATE / ALTER SECRET`, `GRANT USAGE ON SECRET`).
  - [ ] Execute Network Rule DDL (`CREATE / ALTER NETWORK RULE`).
  - [ ] Execute External Access DDL (`CREATE / ALTER EXTERNAL ACCESS INTEGRATION`).
  - [ ] Execute Security Integration DDL (`CREATE / ALTER SECURITY INTEGRATION` for SAML/OAuth/SCIM).
  - [ ] Read Telemetry & Log Views (`ACCOUNT_USAGE.EXTERNAL_ACCESS_HISTORY`, `LOGIN_HISTORY`, `SESSIONS`, `SHOW SECRETS`, `SHOW NETWORK RULES`).

---

## Phase 2: Advanced Features, Guardrails & Integration

### 1. Multi-Database Abstraction Layer (FastAPI Engine Adapters)
- [ ] Abstract network rules, credentials, webhooks, and audit telemetry behind a unified engine adapter interface.
- [ ] **Databricks Unity Catalog Adapter:**
  - [ ] Implement System Webhooks, Secret Scopes (`databricks secrets`), and IP Access Lists API.
  - [ ] Implement Service Principals, Unity Catalog Privileges, and Audit Logs (`system.access`).
- [ ] **AWS Redshift / PostgreSQL Adapter:**
  - [ ] Implement AWS Secrets Manager / Vault integration, VPC Security Groups, and `pgaudit` / Lambda triggers.
  - [ ] Implement `pg_background`, `custom_variable_classes`, and IAM role bindings.

### 2. Sub-Tab 1: Audit Log Advanced Enhancements
- [ ] **Egress Anomaly Detection Engine:**
  - [ ] Statistical baselining engine alerting on sudden spikes in outbound API request volume or massive data exfiltration MBs.
- [ ] **SIEM & External Logging Streamer:**
  - [ ] Configure scheduled exports (S3/GCS/Blob) and real-time log streaming pipelines to Splunk and Datadog.

### 3. Sub-Tab 2: Custom Webhooks Advanced Enhancements
- [ ] **Payload JSON Transformer & Field Mapper:**
  - [ ] Dynamic JSON layout editor allowing mapping of system telemetry fields to arbitrary recipient API payload schemas.
- [ ] **HMAC SHA-256 & mTLS Signature Enforcement:**
  - [ ] Automatic cryptographic payload signing and mutual TLS certificate validation for target webhooks.

### 4. Sub-Tab 3: Data Tools Advanced Enhancements
- [ ] **Resource Guardrails & Query Throttling:**
  - [ ] Automatically apply hard credit limits, statement execution timeouts, and concurrency caps to isolated tool warehouses.
- [ ] **Tool Credit & Lineage Attribution Dashboard:**
  - [ ] Trace DDL/DML execution and credit burn rates back to specific third-party tools (dbt, Fivetran, Tableau).

### 5. Sub-Tab 4: Configuration Advanced Enhancements
- [ ] **Environment Contamination Safeguard:**
  - [ ] Tag-based redirection engine forcing non-production environments (DEV/STAGE) to hit mock sandbox endpoints.
- [ ] **Emergency Outbound Kill-Switch Workbench:**
  - [ ] 1-click global execution to alter network rules, suspend access integrations, and block all egress connections instantly.

### 6. Sub-Tab 5: Identity Providers Advanced Enhancements
- [ ] **SCIM Sync & Zombie Account Scanner:**
  - [ ] Automate user sync verification and flag orphaned/zombie users active in the platform but removed from the IdP.
- [ ] **Zero-Downtime SCIM Token & Cert Rotation:**
  - [ ] Dual-token rotation manager enforcing a 120-day refresh cycle with overlapping grace periods.

### 7. Sub-Tab 6: Keys & Certificates Advanced Enhancements
- [ ] **Zero-Downtime RSA Key-Pair Rotation Workbench:**
  - [ ] Interactive staging pipeline leveraging dual key slots (`RSA_PUBLIC_KEY` and `RSA_PUBLIC_KEY_2`) with connection testing and key promotion.
- [ ] **TLS/X.509 Certificate Expiration Scanner:**
  - [ ] Continuous outbound domain handshake scanner sending proactive alerts prior to third-party SSL cert expiry.

### 8. Sub-Tab 7: Network Rules Advanced Enhancements
- [ ] **Perimeter Drift & Over-Permissive CIDR Scanner:**
  - [ ] Detect and block overly permissive egress rules (`0.0.0.0/0` or `/8`) and unapproved domain wildcards.
- [ ] **Dynamic DNS Resolution Guardrail:**
  - [ ] Real-time guardrail checking whether target domain DNS resolutions map strictly to whitelisted IP blocks.

### 9. Sub-Tab 8: Testing Advanced Enhancements
- [ ] **Pre-Flight Handshake Suite:**
  - [ ] Sequential connectivity diagnostic testing DNS resolution, TCP handshakes, TLS certificates, and API authentication.
- [ ] **Scheduled Synthetic Health Probes:**
  - [ ] Automated background daemon executing hourly heartbeat calls to verify endpoint reachability.

### 10. Sub-Tab 9: Credentials Advanced Enhancements
- [ ] **Dual-Token Grace Period Sync Engine:**
  - [ ] Maintain dual active secret versions during credential updates to prevent downstream pipeline disruption.
- [ ] **Secret Exposure & Usage Audit Logger:**
  - [ ] Correlate secret decryption events directly to stored procedures, UDFs, and executing user roles with emergency revocation controls.

### 11. Sub-Tab 10: Notifications Advanced Enhancements
- [ ] **Dead-Letter Queue (DLQ) & Manual Re-Drive Workbench:**
  - [ ] Capture failed notification payloads with exponential backoff retries and manual execution re-drive tools.
- [ ] **Anti-Flapping & PII Redaction Engine:**
  - [ ] Throttle repetitive alert storms and automatically redact sensitive tokens, IP addresses, and PII from outgoing cards.

---

## Phase 3: Testing & Quality Assurance

- [ ] **Backend Unit & Integration Tests (pytest)**
  - [ ] Test secret DDL and network rule generation across Snowflake, Databricks, and Redshift adapters.
  - [ ] Test HMAC SHA-256 signature generation and JSON payload transformation logic.
  - [ ] Test dual-key pair and dual-credential grace period rotation state transitions.
  - [ ] Test pre-flight handshake diagnostics and error remediation hint generators.
- [ ] **Frontend Component & Integration Tests (Jest / React Testing Library)**
  - [ ] Test Network Rule Editor CIDR/DNS validation and Scope Binding drawer rendering.
  - [ ] Test Emergency Kill-Switch action triggers and confirmation state rendering.
  - [ ] Test Audit Stream table filtering, Search bar, and Inspector drawer metadata.
  - [ ] Test Custom Webhook Payload Mapper drag-and-drop / field assignment interface.
- [ ] **End-to-End Tests (Playwright / Cypress)**
  - [ ] E2E Test: Create new outbound network rule $\rightarrow$ Bind to encrypted secret $\rightarrow$ Run pre-flight diagnostic test $\rightarrow$ Verify active status.
  - [ ] E2E Test: Simulate zero-downtime RSA key rotation flow $\rightarrow$ Stage key $\rightarrow$ Verify connection $\rightarrow$ Revoke primary key.
  - [ ] E2E Test: Trigger emergency egress kill-switch $\rightarrow$ Verify all outbound connections blocked $\rightarrow$ Re-enable via admin approval.
