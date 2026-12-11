# TODO: Health

> Status key: `[✓]` complete in the React/FastAPI version · `[➔]` partially done · `[ ]` not started

> Last updated: 10/08/2026

## Phase 1: Basic Features (MVP)

### 1. Database Schema, Data Models & Core APIs (FastAPI)
- [ ] **Data Models & Schemas (Pydantic / SQLAlchemy)**
  - [ ] Define Pydantic request/response models for all 6 sub-tabs: Dormancy Sweeper, Privilege Footprint, Future Grants, Network Perimeter, Resource Auditor, and Executive Health Dashboard.
  - [ ] Create database models for local governance health state (`GOV_HEALTH_SCORES`, `GOV_DORMANCY_POLICIES`, `GOV_PRIVILEGE_UTILIZATION`, `GOV_FUTURE_GRANT_DRIFT`, `GOV_NETWORK_PERIMETER_LOGS`, `GOV_RESOURCE_METERING`).
- [ ] **Core Governance Engine & Base Functions**
  - [ ] Build basic Health Score Composite Index calculator ($\text{Health Score} = \sum w_i \times S_i$).
  - [ ] Build basic Dormancy Discovery engine (querying login/query history for inactive threshold).
  - [ ] Build Privilege Utilization calculator ($\frac{\text{Exercised Privileges}}{\text{Granted Privileges}} \times 100$).
  - [ ] Build Future Grant Drift analyzer (`SHOW FUTURE GRANTS IN SCHEMA`).
  - [ ] Build Network Perimeter Auditor (`SHOW NETWORK POLICIES` and coverage checker).
  - [ ] Build Resource Auditor Parameter Inspector (`AUTO_SUSPEND`, `STATEMENT_TIMEOUT_IN_SECONDS`).
- [ ] **Core API Endpoints (`/api/v1/health/...`)**
  - [ ] **Health Dashboard (`/summary`):** Fetch composite health score, category breakdown scores, and top prioritized action queue.
  - [ ] **Dormancy Sweeper (`/dormancy`):** List inactive human users, stale service accounts, and orphaned roles.
  - [ ] **Privilege Footprint (`/privileges`):** Fetch least-privilege utilization rates and over-privileged user rosters.
  - [ ] **Future Grants (`/future-grants`):** Fetch schema future grant inventory and policy drift alerts.
  - [ ] **Network Perimeter (`/network-perimeter`):** List account/role network policy coverage and broad CIDR alerts.
  - [ ] **Resource Auditor (`/resources`):** Fetch virtual warehouse configuration audits and compute credit metering.

### 2. Tab Shells & Core UI Components (React)
- [ ] **Tab Navigation Shell**
  - [ ] Construct primary sub-navigation bar to switch between Dormancy Sweeper, Privilege Footprint, Future Grants, Network Perimeter, Resource Auditor, and Health Dashboard.
- [ ] **Sub-Tab 1: Dormancy Sweeper UI**
  - [ ] Inactive Users & Stale Service Accounts Queue table.
  - [ ] Automated Deprecation & Soft-Lock Workbench drawer.
- [ ] **Sub-Tab 2: Privilege Footprint UI**
  - [ ] Privilege Utilization & Admin Account Proliferation summary.
  - [ ] Over-Privileged User List & Least-Privilege Right-Sizing Workbench.
- [ ] **Sub-Tab 3: Future Grants UI**
  - [ ] Schema Future Grant Inventory tree-view & Drift Queue.
  - [ ] Automated Schema Re-alignment Workbench drawer.
- [ ] **Sub-Tab 4: Network Perimeter UI**
  - [ ] Network Security Summary cards & Policy Roster table.
  - [ ] Unprotected Identity Inspector & 1-Click Policy Apply workbench.
- [ ] **Sub-Tab 5: Resource Auditor UI**
  - [ ] Compute Credit Burn summary & Warehouse Audit Queue table.
  - [ ] Resource Optimization Workbench drawer.
- [ ] **Sub-Tab 6: Health Dashboard UI**
  - [ ] Overall Governance Health Scorecard (0-100) & Category breakdown bars.
  - [ ] Highest Priority Remediation Action Queue table & Sub-System Health Grid.

### 3. Native Engine Driver (Single Engine - Snowflake)
- [ ] Implement Snowflake Native Health Adapter:
  - [ ] Read System Views (`ACCOUNT_USAGE.LOGIN_HISTORY`, `QUERY_HISTORY`, `WAREHOUSE_METERING_HISTORY`, `ACCESS_HISTORY`).
  - [ ] Execute Remediation DDLs (`ALTER USER ... SET DISABLED = TRUE`, `ALTER WAREHOUSE ... SET AUTO_SUSPEND = 300`, `REVOKE ROLE ...`, `ALTER USER ... SET NETWORK_POLICY = ...`).

---

## Phase 2: Advanced Features, Guardrails & Integration

### 1. Multi-Database Abstraction Layer (FastAPI Engine Adapters)
- [ ] Abstract health metrics, dormancy tracking, privilege utilization, future grant auditing, and resource limits behind a unified engine adapter interface.
- [ ] **Databricks Unity Catalog Adapter:**
  - [ ] Implement SCIM API for dormancy tracking, System Access Tables for privilege utilization, and IP Access Lists API.
  - [ ] Implement Default Schema Permissions and SQL Warehouse Auto-Stop auditing.
- [ ] **AWS Redshift / PostgreSQL Adapter:**
  - [ ] Implement `pg_stat_activity` / Audit logs for dormancy, `pg_catalog` for privilege auditing, and `ALTER DEFAULT PRIVILEGES` tracking.
  - [ ] Implement `pg_hba.conf` network auditing and `statement_timeout` configuration checks.

### 2. Sub-Tab 1: Dormancy Sweeper Advanced Enhancements
- [ ] **Staged Multi-Stage Lifecycle Engine:**
  - [ ] Implement automated pipeline: Stage 1 (Warning at Day 60) $\rightarrow$ Stage 2 (Soft-Lock `DISABLED=TRUE` at Day 90) $\rightarrow$ Stage 3 (Hard Purge after 30-day grace).
- [ ] **Manager Exception & Grace Extension Workflow:**
  - [ ] Workflow interface allowing department leads to extend inactivity grace periods (+30D) with business justification logging.

### 3. Sub-Tab 2: Privilege Footprint Advanced Enhancements
- [ ] **Automated Right-Sizing DDL Generator:**
  - [ ] Parse empirical query execution history from `ACCESS_HISTORY` to reconstruct minimal scoped roles and generate 1-click downgrade DDLs.
- [ ] **Admin Proliferation & Break-Glass Guard:**
  - [ ] Enforce max thresholds for `ACCOUNTADMIN`/`SYSADMIN` roles and alert on unused admin powers >30 days with Break-Glass exemption tags.

### 4. Sub-Tab 3: Future Grants Advanced Enhancements
- [ ] **Unsafe Wildcard & Role Leakage Scanner:**
  - [ ] Flag dangerous statements (`GRANT ALL ON FUTURE TABLES...` or grants assigned to `PUBLIC`) and managed access schema (MAS) violations.
- [ ] **1-Click Baseline Re-alignment:**
  - [ ] Automated generation of `REVOKE` and `GRANT` corrective DDL batches to align schemas back to InterLock's baseline model.

### 5. Sub-Tab 4: Network Perimeter Advanced Enhancements
- [ ] **Broad CIDR & Stale Allowlist Purge Engine:**
  - [ ] Flag broad subnets ($\le /16$) and auto-detect allowlisted IP addresses with 0 connections over 90 days.
- [ ] **PrivateLink Traffic Isolator:**
  - [ ] Distinguish public internet IPs from internal AWS/Azure PrivateLink traffic to eliminate false-positive broad range alerts.

### 6. Sub-Tab 5: Resource Auditor Advanced Enhancements
- [ ] **Cost Attribution by Role & User:**
  - [ ] Correlate `WAREHOUSE_METERING_HISTORY` with query execution histories to map monthly credit spend directly to business units and roles.
- [ ] **Runaway Query & Timeout Auto-Enforcer:**
  - [ ] Audit and automatically apply baseline `STATEMENT_TIMEOUT_IN_SECONDS` and Resource Monitor suspend quotas to uncapped warehouses.

### 7. Sub-Tab 6: Health Dashboard Advanced Enhancements
- [ ] **Weighted Score Customization Engine:**
  - [ ] Allow CISOs to customize category weightings ($w_i$) based on enterprise compliance priorities.
- [ ] **Historical Trend & Drift Graphing:**
  - [ ] Store daily health scores and render 30/90/365-day historical trend charts correlating score drops with DDL events.

---

## Phase 3: Testing & Quality Assurance

- [ ] **Backend Unit & Integration Tests (pytest)**
  - [ ] Test composite health score calculation formulas across varying sub-system weight configurations.
  - [ ] Test dormancy threshold categorization logic and soft-lock transition timers.
  - [ ] Test least-privilege utilization percentage formulas and DDL generation accuracy.
- [ ] **Frontend Component & Integration Tests (Jest / React Testing Library)**
  - [ ] Test Overall Governance Health Scorecard gauge and priority queue action triggers.
  - [ ] Test Resource Auditor warehouse configuration form and 1-click optimization button actions.
- [ ] **End-to-End Tests (Playwright / Cypress)**
  - [ ] E2E Test: Flag dormant user $\rightarrow$ Trigger Soft-Lock DDL $\rightarrow$ Verify user status updated to disabled.
  - [ ] E2E Test: Detect future grant drift on schema $\rightarrow$ Click 1-Click Re-align $\rightarrow$ Verify corrective SQL execution.
