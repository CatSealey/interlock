# Executive Breakdown of User Management Features by Tab

## 1. User Provisioning Tab
* **Management Difficulties Addressed:** Mismatches between SCIM IdP attributes and database settings; non-human accounts created without registered owners; missing default warehouses (`DEFAULT_WAREHOUSE`) or default roles leading to broken queries.
* **Core Governance Controls:**
  * **Provisioning Archetypes:** Pre-configured templates for Human SSO, Non-Human Service Principals, and Break-Glass Emergency Admins.
  * **SCIM ABAC Tagging:** Synchronizes IdP attributes (`Department`, `Region`, `Cost Center`) into database metadata and user tags for Row-Level Security (RLS) policies.
  * **Dry-Run DDL Workbench:** Previews exact SQL DDL before execution on target engines.

## 2. Role & SoD Assignment Tab
* **Management Difficulties Addressed:** Incompatible roles enabling fraud (e.g., holding both `TRADER` and `TRADE_APPROVER`); privilege creep when users change teams; implicit SoD conflicts occurring through deep role inheritance trees.
* **Core Governance Controls:**
  * **Pre-Assignment SoD Screening:** Evaluates direct and inherited role assignments against corporate SoD rules before execution.
  * **Time-Bound Role Expiration:** Enforces mandatory expiration dates (30/60/90 days) for temporary access.
  * **Dual-Approval Exception Workbench:** Requires sign-off from both a Department Head and Compliance Officer before granting conflicting roles.

## 3. User Offboarding Tab
* **Management Difficulties Addressed:** Users deactivated in Okta/Azure AD retaining active direct database logins or API keys; orphaned database objects (tables, tasks, pipes) owned by terminated users blocking cleanup DDLs.
* **Core Governance Controls:**
  * **3-Stage Offboarding Lifecycle:** Soft-Lock (`DISABLED = TRUE`) $\rightarrow$ Object Ownership Reassignment $\rightarrow$ Hard Purge.
  * **Automated Dependency Transfer:** Scans and transfers object ownership (`GRANT OWNERSHIP ON ... TO ROLE <team_role>`) before dropping identities.
  * **Instant Session Abort:** Immediately terminates active sessions (`SYSTEM$ABORT_SESSION`) and revokes OAuth tokens.

## 4. Credentials & Tokens Tab
* **Management Difficulties Addressed:** Stale RSA key-pairs on ETL accounts lingering for years; unmonitored Personal Access Tokens (PATs) stored in local scripts; pipeline downtime during credential rotation.
* **Core Governance Controls:**
  * **Zero-Downtime Dual Key-Pair Rotation:** Leverages Snowflake dual-key parameters (`RSA_PUBLIC_KEY` & `RSA_PUBLIC_KEY_2`) for seamless staging and rotation.
  * **PAT Lifespan Ceiling:** Enforces maximum token lifetimes (e.g., 30-day cap for contractors) with auto-revocation upon expiry.
  * **Local Password & MFA Audit:** Identifies accounts bypassing SSO with weak local passwords lacking MFA.

## 5. Partner Access Tab
* **Management Difficulties Addressed:** External vendors retaining database access after contract completion; contractors connecting from untrusted networks; partner roles exposing confidential customer PII.
* **Core Governance Controls:**
  * **Mandatory Internal Business Sponsor:** Binds third-party users to an active internal employee sponsor for monthly access re-attestation.
  * **Time-Bound Contract Teardown:** Auto-disables partner access when the contract expiration date is reached.
  * **Partner Network Perimeter Isolation:** Binds partner accounts to dedicated network policies restricting connections to vendor corporate IP subnets.

## 6. Service Accounts & Non-Human Identities Tab *(Recommended Addition)*
* **Management Difficulties Addressed:** Non-human service accounts logging in interactively via web browser consoles (`SNOWSIGHT`); over-privileged service roles (`SYSADMIN`); unattributed compute warehouse spend.
* **Core Governance Controls:**
  * **Non-Human Classification:** Explicitly provisions non-human identities with `TYPE = SERVICE` and blocks web browser logins.
  * **Application Owner Mapping:** Requires registering an active team email and business unit for every automated account.
  * **Compute Cost Attribution:** Maps virtual warehouse credit consumption back to specific service accounts and software integration tools.
