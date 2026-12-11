# Specification: Auth Policies Tab (Auth & Network Security)

## 1. Executive Overview & Management Pain Points

Authentication policies define rules governing how users authenticate to the database platform. Governing these policies presents several difficulties:

* **Policy Complexity & Drift:** Managing conflicting rules across different user tiers (Admins vs Standard Employees vs Service Accounts).
* **Unattached Policies:** Creating authentication policies in Snowflake but failing to assign them to users or roles.
* **Break-Glass Outages:** Over-restricting authentication methods without leaving secure recovery paths for database administrators.
* **Migration Friction:** Enforcing strict authentication requirements instantly causes massive user lockout if not rolled out with grace periods.

This specification details the **Auth Policies Tab**, providing lifecycle policy management, tier-based assignment matrices, client type restrictions, and phased grace-period rollouts.

---

## 2. Tab Architecture & UI Layout

The Auth Policies Tab features 4 primary functional zones:

1. **Policy Summary & Coverage Metrics**: Overview of active policies and assigned population counts.
2. **Policy Definition Catalog**: Central repository of pre-built and custom authentication policies.
3. **Policy Rule Configurator**: Granular editor for allowed auth methods, MFA rules, and session parameters.
4. **Phased Rollout & Assignment Workbench**: Grace-period tracker and assignment engine.

```
+---------------------------------------------------------------------------------------------------+
| [Network Explorer] [Authentication] [Auth Policies] [Network Policies] [Compliance] [Service Principals] |
+---------------------------------------------------------------------------------------------------+
| AUTHENTICATION POLICY MANAGEMENT & ENFORCEMENT                                                    |
| Active Policies: 4   Unassigned Users: 0   In Grace Period: 18 Users                              |
| [ + CREATE NEW AUTH POLICY ] [ ASSIGN POLICY MATRIX ]                                             |
+---------------------------------------------------------------------------------------------------+
| POLICY DEFINITION CATALOG                                                                        |
| Policy Name          | Target Identity Tier | Allowed Auth Methods   | Client Types | Coverage |
| ---------------------+----------------------+------------------------+--------------+----------+
| HUMAN_STANDARD_POL   | Standard Employees   | SAML, OAuth, PAT       | All Clients  | 1,120 Usr|
| HUMAN_ADMIN_POL      | Admin Roles          | SAML + Mandatory MFA   | Snowsight    | 8 Users  |
| SERVICE_PRINCIPAL_POL| App/ETL Accounts     | KEYPAIR, OAUTH_CLIENT  | Drivers Only | 112 Accts|
+---------------------------------------------------------------------------------------------------+
| POLICY EDITOR & RULE CONFIGURATOR (Editing: HUMAN_ADMIN_POL)                                      |
| Allowed Authentication Methods:                                                                   |
| [ ] Password   [x] SAML SSO   [x] OAuth 2.0   [x] Key-Pair   [ ] Personal Access Token            |
|                                                                                                   |
| Security Enforce Options:                                                                         |
| [x] Enforce Mandatory MFA   [x] Block Direct Local Password Login                                |
| Client Binding: Limit connections to [ Snowsight UI, Web Browser v ]                              |
| Policy Enforcement Mode: [ FULL ENFORCEMENT v ] (Options: Audit Only / Grace Period / Enforce)     |
|                                                                                                   |
| [ SAVE POLICY ] [ APPLY TO ALL ADMIN ROLES ] [ PREVIEW IMPACT ]                                   |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Policy Lifecycle Management & Pre-Built Tiers

Supports creating and binding policies tailored for core identity types:

* **Human Standard Policy:** SSO/OAuth allowed, optional MFA, 4-hour session timeouts.
* **Human Admin Policy:** Password + mandatory hardware token MFA, short 15-minute session timeouts, single active session limit.
* **Service Principals Policy:** Key-pair (RSA 2048+) / PAT only, passwords explicitly blocked, 90-day key rotation enforcement.
* **Service Principals Legacy Policy:** Temporary policy allowing passwords with forced sunset countdown timers.

### 3.2 Phased Rollout & Grace Period Engine

* Supports policy enforcement modes: `Audit Only` (logs violations without blocking), `Grace Period` (notifies users with countdown timer, e.g., 30 days), and `Strict Enforcement` (blocks non-compliant logins instantly).

### 3.3 Client Type Binding

* Restricts connection client drivers (e.g., forcing human admins to log in via `SNOWSIGHT` web interface while preventing ODBC/JDBC driver logins).

---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native Implementation | Databricks Unity Catalog | AWS Redshift / Postgres |
| --- | --- | --- | --- |
| **Policy Creation** | `CREATE AUTHENTICATION POLICY` | Workspace Security Configurations | Client Authentication Configuration (`pg_hba.conf`) |
| **Policy Binding** | `ALTER USER ... SET AUTHENTICATION POLICY` | Group/User Level Auth Controls | IAM Policies & Role Attachment |
| **Client Control** | `CLIENT_TYPES` restriction | Token / API Restrictions | IAM Condition Keys |

---

## 5. REST API & Data Schema

```json
{
  "policy_name": "HUMAN_ADMIN_POL",
  "allowed_auth_methods": ["SAML", "OAUTH"],
  "mfa_required": true,
  "client_types_allowed": ["SNOWSIGHT"],
  "enforcement_mode": "STRICT",
  "attached_user_count": 8
}

```

---

## 6. Edge Cases & Exception Handling

* **Lockout Prevention Check:** InterLock validates that modifying an admin policy will not lock out 100% of available `ACCOUNTADMIN` accounts before executing DDL.
