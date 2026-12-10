# Executive Breakdown of Auth & Network Features by Tab

## 1. Network Explorer Tab
* **Management Difficulties Addressed:** Visualizing cloud network topology across public endpoints vs cloud private links (e.g., AWS PrivateLink, Azure Private Link); detecting static IP allowlist decay; catching overly broad CIDR subnets (`/16` or `/8`).
* **Core Governance Controls:**
  * **Interactive Topology Map:** Renders visual routing diagrams mapping incoming client connections to database instances.
  * **CIDR Breadth Scanner:** Tags CIDR blocks by size (`/32` pinpoint, `/24` office subnet, `/16` broad risk alert).
  * **Stale IP Purge Engine:** Cross-references active network policies against `ACCOUNT_USAGE.LOGIN_HISTORY` to purge CIDRs with zero traffic over 30/60/90 days.

## 2. Authentication Management Tab
* **Management Difficulties Addressed:** Human users bypassing corporate SAML/OAuth SSO with legacy local passwords; unenforced MFA on privileged accounts (`ACCOUNTADMIN`); identity provider SCIM offboarding mismatches.
* **Core Governance Controls:**
  * **Identity Classification Roster:** Categorizes identities into `Human Standard`, `Human Admin`, `Service Principal`, and `External Vendor`.
  * **SSO Bypass Detector:** Real-time flagging of human users logging in with local database passwords.
  * **MFA Enrollment Tracker:** Audits active MFA registration across all accounts (`SHOW USERS` -> `HAS_MFA`).

## 3. Auth Policies Tab
* **Management Difficulties Addressed:** Policy complexity across identity tiers; unattached authentication policies; lockout risks when updating administrative policies; user lockout during strict policy enforcement.
* **Core Governance Controls:**
  * **Pre-Built Identity Policy Tiers:** Out-of-the-box configurations for Human Standard, Human Admin (MFA required, 15-min timeout), and Service Principals (Key-Pair/PAT only).
  * **Phased Rollout Engine:** Supports `Audit Only`, `Grace Period` (with daily countdown notifications), and `Strict Enforcement`.
  * **Client Type Binding:** Restricts client drivers (e.g., forcing human admins to log in via `SNOWSIGHT` web interface while blocking ODBC drivers).

## 4. Network Policies Tab
* **Management Difficulties Addressed:** Conflicts between account-level allowlists and user-level overrides; high-privilege logins from home networks; vendor IP allowlists remaining active past contract end dates.
* **Core Governance Controls:**
  * **Multi-Scope Policy Binding:** Manages policy attachments at Account, User, and Integration scopes.
  * **Interactive IP Simulator:** Sandbox tool allowing admins to test an arbitrary IP address against active policies before applying DDL.
  * **Time-Bound Partner Isolation:** Enforces partner access from partner-owned networks with auto-expiration dates.

## 5. Compliance and Audit Tab
* **Management Difficulties Addressed:** Weeks spent manually pulling login logs for SOC2, ISO 27001, PCI-DSS, or HIPAA audits; undetected security configuration drift executed directly in SQL.
* **Core Governance Controls:**
  * **Real-Time Security Drift Detector:** Compares actual database engine state against InterLock's desired baseline.
  * **1-Click Audit Evidence Pack Generator:** Exports compliance evidence packages mapped to specific regulatory controls (SOC2 CC6.1, PCI-DSS 1.3/8.3, HIPAA).
  * **Unified Forensic Workbench:** Joins login history, network policy blocks, and query history into a single timeline.

## 6. Service Principal & Key-Pair Governance Tab *(Recommended)*
* **Management Difficulties Addressed:** Unrotated RSA key-pairs and API keys used by ETL tools (dbt, Matillion); lack of registered application owners for service accounts; interactive browser logins on non-human accounts.
* **Core Governance Controls:**
  * **Mandatory Application Owner Registry:** Enforces registering a human contact for every non-human user.
  * **Zero-Downtime RSA Key-Pair Rotation:** Leverages Snowflake dual-key staging (`RSA_PUBLIC_KEY` and `RSA_PUBLIC_KEY_2`) for seamless rotation.
  * **Browser Login Detector:** Alerts if a non-human account logs in via web UI instead of driver APIs.

## 7. Session & Token Security Tab *(Recommended)*
* **Management Difficulties Addressed:** Orphaned live client sessions remaining connected after user access revocation; unmonitored Personal Access Tokens (PATs) with excessive lifetimes; session hijacking / geographic IP hopping.
* **Core Governance Controls:**
  * **Live Session Kill-Switch:** Real-time visibility into active sessions with 1-click query cancellation and session termination (`SYSTEM$ABORT_SESSION`).
  * **Geographic IP Hopping Detector:** Flags sessions executing queries from new, unexpected geographic locations mid-session.
  * **Token Lifespan Ceiling:** Enforces maximum expiration caps on Personal Access Tokens.

## Implementation Alignment Notes
The current Streamlit implementation already exposes several of these operational workflows in a more focused form:
- Authentication policy creation and preview flows.
- Network policy creation with CIDR, rate-limit, geofencing, and time-based options.
- Security context creation that combines auth and network policy choices.
- Compliance, MFA, and policy testing workflows.
- User-level assignment of authentication and network policies.
These are practical implementation steps that align with the broader governance model described above, even though the app does not yet implement the full topology-map and provider-native enforcement experience in the original design.

```
