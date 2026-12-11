# Executive Breakdown of Health Checks Features by Tab

## 1. Dormancy Sweeper Tab
* **Management Difficulties Addressed:** Terminated users or contractor accounts retaining active database logins after Identity Provider (IdP) offboarding; stale non-human service accounts; orphaned roles with zero users.
* **Core Governance Controls:**
  * **Configurable Threshold Inactivity Engine:** Monitors authentication and query activity (`ACCOUNT_USAGE.LOGIN_HISTORY` / `QUERY_HISTORY`) across human and non-human identities.
  * **Staged Deprecation Lifecycle:** Warning alert (e.g., at Day 60) $\rightarrow$ Soft-Lock disable (`ALTER USER ... SET DISABLED = TRUE`) at Day 90 $\rightarrow$ Hard Purge / Role Revocation at Day 120.
  * **Manager Exception Workflow:** Allows business unit leads to extend grace periods with required justification for seasonal or annual roles.

## 2. Privilege Footprint & Over-Privileging Tab
* **Management Difficulties Addressed:** "Privilege Creep" where users accumulate broad DDL/write privileges over time; proliferation of `ACCOUNTADMIN` and `SECURITYADMIN` roles; wildcard grant misuse (`GRANT ALL ON ALL TABLES`).
* **Core Governance Controls:**
  * **Privilege Utilization Index:** Calculates $\frac{\text{Exercised Privileges}}{\text{Granted Privileges}} \times 100$ using query history.
  * **Admin Proliferation Guard:** Alerts when high-privilege accounts exceed target caps or remain dormant for $>30$ days.
  * **Automated Right-Sizing DDL Engine:** Analyzes Snowflake `ACCESS_HISTORY` to generate 1-click scoped replacement roles matching actual user query patterns.

## 3. Future Grants & Default Access Management Tab
* **Management Difficulties Addressed:** Snowflake `GRANT ... ON FUTURE TABLES` silently exposing sensitive data (PII, financial records) to non-authorized roles as soon as new database objects are created; future grant drift.
* **Core Governance Controls:**
  * **Schema Future Grant Inventory:** Audits Snowflake `SHOW FUTURE GRANTS IN SCHEMA` against InterLock's desired RBAC baseline.
  * **Unsafe Wildcard Alerts:** Flags `GRANT ALL ON FUTURE TABLES` or grants assigned to the `PUBLIC` role.
  * **Automated Re-alignment Workbench:** Generates corrective DDLs to `REVOKE` rogue future grants and apply baseline access rules.

## 4. Network Perimeter & IP Access Control Tab
* **Management Difficulties Addressed:** Unrestricted database access from the open internet; unassigned network policies on service accounts or DBAs; overly broad CIDR allowlists (`/16` or `/8`); stale vendor IP addresses.
* **Core Governance Controls:**
  * **Network Policy Coverage Matrix:** Audits account-level policies and ensures high-privilege roles have attached user/role network restrictions.
  * **CIDR Subnet Analyzer:** Identifies unsafe or overly broad IP ranges.
  * **Blocked Connection Telemetry:** Ingests Snowflake error code `390144` (Network Policy Blocked) to visualize origin IPs and location data.

## 5. Resource Auditor & Cost-Governance Tab
* **Management Difficulties Addressed:** Runaway warehouse costs due to missing auto-suspend timeouts; unbounded queries burning credits; lack of credit burn attribution by business role.
* **Core Governance Controls:**
  * **Warehouse Parameter Auditor:** Continuously flags warehouses where `AUTO_SUSPEND` is null/disabled or statement timeouts are omitted.
  * **Role-Based Credit Attribution:** Maps credit spend (`METERING_HISTORY`) directly to operational roles (e.g., `ROLE_DATA_SCIENCE` consumed 40% of compute credits).
  * **1-Click Optimization Workbench:** Applies standard baseline configurations (`AUTO_SUSPEND = 300`, `STATEMENT_TIMEOUT_IN_SECONDS = 3600`) directly via SQL DDL.

## 6. Executive Governance Health Dashboard Tab
* **Management Difficulties Addressed:** Lack of a single, executive-level metric (0–100 score) for C-suite and auditors; difficulty prioritizing remediation tasks across multiple governance areas.
* **Core Governance Controls:**
  * **Composite Health Score Algorithm:** Weighted index combining RBAC Drift, Dormancy, Privilege Utilization, Future Grants, Network Security, and Resource Auditor status.
  * **Prioritized Action Queue:** Ranked list of high-impact, high-urgency remediation tasks.
  * **Historical Trend Graphing:** Tracks health score trajectory over time to demonstrate compliance improvements during audit cycles.
