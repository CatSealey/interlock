# InterLock Module Specification: Advanced Functional RBAC Engine (Enterprise Edition)

## 🎯 Objective
To provide an absolute, state-driven control plane for Role-Based Access Control (RBAC) within the target data platform (Snowflake is the reference implementation). This module bridges the gap between intended security design (Control Table) and live system reality (Data Plane), enforcing architectural naming conventions, automating user-lifecycle adjustments, and strictly maintaining the principle of least privilege.

---

## 💎 Core Features & Functional Depth

### 1. Unified Lifecycle Provisioning & Hierarchy Management
* **Structured Suffix Enforcement Wizard:** The UI blocks free-form text role creation. Users select a bounded database scope and a mandatory functional profile suffix (`_DB_OWN`, `_SCH_OWN`, `_DATA_ENG`, `_DATA_ANALYST`, `_APP_PROD`, `_SEC_AUDIT`).
* **Bespoke Flagging Lifecycle:** If a non-standard business exception role must be built, it requires an explicit toggle check marking `IS_BESPOKE = TRUE`, an assigned corporate `BUSINESS_OWNER`, and a mandatory `REVIEW_FREQUENCY_DAYS`.
* **Inheritance Graph Generator:** Captures parent-to-child relationships. Submitting an architecture modification runs automated cyclical dependency checks to ensure a child role cannot accidentally become the parent of its own ancestor.

### 2. User-to-Role Assignment & Offboarding Portal
* **Identity Mapping Wizard:** Allows administrators to assign users to functional roles. Every user assignment must include an expiration date (for contractors/temporary access) or a mandate for permanent tracking.
* **One-Click De-provisioning Engine:** When an employee leaves or changes departments, this portal calculates every role assignment tied to that identity and creates an atomic `REVOKE` chain to completely clean their security footprint instantly.

### 3. Intrepid Role Mutation Studio (Editing & Grant Re-Mapping)
* **Live Privilege Re-Shaper:** A visual interface that displays currently assigned privileges (`USAGE`, `SELECT`, `OWNERSHIP`) mapped to objects (`DATABASE`, `SCHEMA`, `TABLE`, `WAREHOUSE`).
* **Atomic Delta Executions:** When a role is edited, the app calculates the delta, staging a strict transaction script that revokes deprecated privileges and applies new grants simultaneously to eliminate permission lag.

### 4. Out-of-Band Outlier Monitoring & Latency Protection
* **Shadow Privilege Discovery Scans:** Executes continuous queries against `SNOWFLAKE.ACCOUNT_USAGE.GRANTS` to isolate active permissions that exist in the database environment but have no matching entry inside `GOVERNANCE_DB.CONTROL_LAYER.RBAC_CONTROL_MATRIX`.
* **Real-Time Hybrid Verification:** To counter Snowflake's metadata lag, the app cross-references `INFORMATION_SCHEMA` data for immediate, real-time alerts alongside historical data.
* **Actor Accountability Audit Trail:** Cross-references query execution history to pinpoint exactly *which* API key or human user ran the out-of-process command line DDL statement, flagging their identity on the UI dashboard.

### 5. Continuous Baseline Reconciliation & Smart-Whitelisting
* **Compliance Drift Indexing:** Scores the system's alignment metric (0% to 100%) by matching real-world state to policy documentation data frameworks.
* **Protected System Guardrails:** Includes an un-editable system whitelist covering fundamental system roles (`ACCOUNTADMIN`, `SECURITYADMIN`, `USERADMIN`, `SYSADMIN`, `PUBLIC`). The app is programmatically blocked from altering these profiles.
* **Discrepancy Resolution Wizard:** Highlights mismatches side-by-side:
    * *Type A Drift:* Authorized in Matrix, missing in Snowflake (Stops broken access).
    * *Type B Drift:* Missing in Matrix, active in Snowflake (Stops privilege creeping).

### 6. Autonomous Auto-Revoke Engine (Self-Healing Mode)
* **Active Hardening Daemon Loop:** If the "Active Self-Healing Policy" is toggled on, the application transitions from warning mode to automated mitigation. It loops through Type B Drift exceptions and programmatically triggers rollback `REVOKE` strings through the secure execution pipeline, logging every correction automatically.

---

## 🛠️ Elite Additions (To Outperform Competitors)

### 1. Dual-Authorization Handshake (Four-Eyes Principle)
Critical role modifications, security deletions, or assignments of high-tier roles (like `_DB_OWN`) do not deploy instantly. They enter a `PENDING_APPROVAL` state. A separate authorized administrator must log into InterLock to review and approve the staged transaction before live DDL strings are issued.

### 2. Just-In-Time (JIT) Escalation & Access Windows
Allows users to request elevated access directly inside the app (e.g., a Data Analyst needing 2 hours of `_DATA_ENG` access for a production patch). Upon manager approval, the app runs the grant, kicks off a background countdown timer, and automatically strips the permission when the window closes.

### 3. Least Privilege Usage Optimizer
The module scans `SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY` and cross-references it with active grants. If a role or user has went 90 days without utilizing an assigned permission (e.g., never executing a `SELECT` on a specific database table they have access to), the app generates a optimization card recommending safe revocation to shrink the corporate attack surface.