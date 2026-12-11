# Specification: Dormancy Sweeper Tab (Governance Health)

## 1. Executive Overview & Management Pain Points
In enterprise database environments like Snowflake, inactive users, abandoned service accounts, and stale roles pose major security risks:
- **Identity Bloat & Unmonitored Attack Vectors:** Terminated employees, offboarded contractors, or legacy application service accounts retain active database logins for months or years.
- **Role Staleness:** Roles created for temporary projects or departed employees linger indefinitely, cluttering access control matrices and increasing attack surfaces.
- **Manual Offboarding Overhead:** Identity Providers (IdP) like Okta/Azure AD offboard users from single-sign-on, but direct database accounts, API keys, or OAuth refresh tokens remain valid in Snowflake.
- **Lack of Usage-Based Invalidation:** Rules based on "days since last login" often fail to account for background service accounts or key-pair authentication.

This specification details the **Dormancy Sweeper Tab**, providing continuous discovery, automated deprecation workflows, soft-lock grace periods, and hard cleanup for inactive users, service accounts, and unused roles.

---

## 2. Tab Architecture & UI Layout

The Dormancy Sweeper Tab features 4 primary operational zones:
1. **Dormancy Threshold & Lifecycle Policy Controls**: Setting inactivity rules (30/60/90 days) by identity type.
2. **Inactive Users & Stale Service Accounts Queue**: Detailed list of identified dormant credentials.
3. **Orphaned & Stale Role Catalog**: Detection of roles with no assigned users or zero privilege usage.
4. **Automated Deprecation & Soft-Lock Workbench**: Staged lifecycle management (Warn -> Disable -> Revoke/Drop).

```
+---------------------------------------------------------------------------------------------------+
| [Dormancy Sweeper] [Privilege Footprint] [Future Grants] [Network Perimeter] [Resource Auditor] [Health Dashboard] |
+---------------------------------------------------------------------------------------------------+
| DORMANCY POLICY & LIFECYCLE SETTINGS                                                               |
| Target Engine: [ Snowflake (v1) ]   Inactivity Threshold: [ 90 Days v ] Identity Filter: [ All ]  |
| Lifecycle Rules: Human Users: 60d Disable / 90d Revoke | Service Accounts: 90d Alert / 120d Soft Lock|
+---------------------------------------------------------------------------------------------------+
| IDENTIFIED DORMANT IDENTITIES & STALE ROLES                                                      |
| Identifier      | Type    | Last Active  | Inactivity | Current Status | Lifecycle Stage | Action  |
| ----------------+---------+--------------+------------+----------------+-----------------+-------- |
| ALEX_CONTRACTOR | User    | 72 days ago  | High       | Active         | WARN SENT (d60) | [DISABLE]|
| ETL_OLD_SERVICE | Service | 110 days ago | Critical   | Soft-Locked    | PENDING DROP    | [DROP]  |
| ROLE_ANALYTICS_V1| Role   | 180 days ago | High       | Orphaned (0 us)| DEPRECATED      | [PURGE] |
+---------------------------------------------------------------------------------------------------+
| LIFECYCLE ACTION WORKBENCH (Selected: ALEX_CONTRACTOR)                                            |
| Email: alex_contractor@partner.com | Last Executed Query: 2026-05-20 11:22 UTC                      |
| Assigned Roles: ANALYST, REGIONAL_FINANCE | Auth Method: SAML SSO                                 |
|                                                                                                   |
| Lifecycle History:                                                                                |
| - 2026-07-20: Automated warning email sent to manager (mgr@company.com)                           |
| - 2026-08-01: Soft-Lock applied (ALTER USER ... SET DISABLED = TRUE)                             |
|                                                                                                   |
| [ IMMEDATELY DISABLE USER ] [ EXTEND GRACE PERIOD (+30D) ] [ HARD PURGE IDENTITY ]               |
+---------------------------------------------------------------------------------------------------+
```

---

## 3. Core Features & Functional Requirements

### 3.1 Identity & Role Inactivity Discovery
- Ingests authentication and query activity logs (e.g., Snowflake `ACCOUNT_USAGE.LOGIN_HISTORY` and `QUERY_HISTORY`).
- Categorizes stale assets into:
  - **Dormant Human Accounts:** SSO/Password users inactive > threshold.
  - **Stale Service Accounts / Key Pairs:** Non-human keys/service users with zero executed queries > threshold.
  - **Orphaned Roles:** Roles with 0 assigned users.
  - **Unused Roles:** Roles assigned to users, but whose privileges have not been exercised in queries over the monitoring window.

### 3.2 Staged Lifecycle Management (Soft-Lock & Auto-Purge)
To prevent operational breakage of hidden batch jobs, the sweeper executes a multi-stage lifecycle:
1. **Stage 1 (Warning):** Triggers email/Slack alert to manager or service account owner at Day 60.
2. **Stage 2 (Soft-Lock / Disable):** Disables user login (`ALTER USER ... SET DISABLED = TRUE`) at Day 90 without destroying role assignments or history.
3. **Stage 3 (Hard Purge):** Revokes all granted roles and drops the user/role object after a 30-day soft-lock grace period.

### 3.3 Manager Exception & Grace Extension Workflow
- Allows department heads to click "Extend Grace Period" with mandatory business justification, resetting dormancy timers for legitimate seasonal roles (e.g., tax auditors).

---

## 4. Multi-Database Abstraction Layer

| Concept | Snowflake Native | Databricks Unity Catalog | PostgreSQL / Redshift |
| :--- | :--- | :--- | :--- |
| **Activity Tracking** | `ACCOUNT_USAGE.LOGIN_HISTORY` | System Access Tables / SCIM sync | `pg_stat_activity` / Audit logs |
| **Disable Identity** | `ALTER USER ... SET DISABLED = TRUE` | Databricks SCIM Deactivate API | `ALTER USER ... NOLOGIN` |
| **Purge Identity** | `DROP USER ...` | Delete SCIM User / Group Service | `DROP USER ...` |

---

## 5. REST API & Data Schema

```json
{
  "entity_id": "ALEX_CONTRACTOR",
  "entity_type": "USER",
  "days_inactive": 72,
  "last_login_timestamp": "2026-05-20T11:22:00Z",
  "lifecycle_stage": "SOFT_LOCKED",
  "assigned_roles_count": 2,
  "owner_email": "mgr@company.com",
  "grace_period_expiration": "2026-08-15T00:00:00Z"
}
```

---

## 6. Edge Cases & Exception Handling
- **Service Accounts with Infrequent Execution:** Annual/Quarterly financial job service accounts are protected by applying "Seasonal Exception Tags" in InterLock.
- **AccountAdmin Safeguards:** `ACCOUNTADMIN` accounts are excluded from automated hard-purges to prevent accidental lockouts; issues are escalated to CISO alerts instead.