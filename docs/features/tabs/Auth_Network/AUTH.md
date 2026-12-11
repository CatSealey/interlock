# Specification: Authentication Management Tab (Auth & Network Security)

## 1. Executive Overview & Management Pain Points

Authentication is the primary gateway into data platforms. Organizations face severe risks when managing user authentication:

* **Identity Drift & Password Proliferation:** Users bypass corporate Single Sign-On (SSO) by falling back to legacy local database passwords.
* **Unenforced Multi-Factor Authentication (MFA):** Lack of visibility into which users have MFA enrolled versus those logging in with weak authentication methods.
* **Service Account / Human Account Mixing:** Human employees using service account credentials or non-human apps connecting via human credentials.
* **SCIM & IdP Mismatches:** Users offboarded from Identity Providers (e.g., Okta, Azure AD) remaining enabled directly within the database engine.

This specification details the **Authentication Tab**, managing user identity types, tracking SSO bypass events, auditing MFA enrollment, and enforcing identity provider synchronization.

---

## 2. Tab Architecture & UI Layout

The Authentication Tab consists of 4 primary operational zones:

1. **Authentication State & Identity Roster**: Summary breakdown of human vs non-human accounts and auth methods.
2. **SSO Bypass & Password Exposure Detector**: Real-time queue flagging human accounts using local passwords.
3. **MFA Enforcement & Rollout Tracker**: Auditing MFA registration for privileged and standard users.
4. **Identity Drift & Remediation Workbench**: Quick actions to convert accounts to SSO or force password resets.

```
+---------------------------------------------------------------------------------------------------+
| [Network Explorer] [Authentication] [Auth Policies] [Network Policies] [Compliance] [Service Principals] |
+---------------------------------------------------------------------------------------------------+
| AUTHENTICATION STATE & IDENTITY ROSTER                                                            |
| Total Identities: 1,240   SSO Enforcement: 94%   MFA Enrolled: 88%   Password Users: 12 (ALERT ⚠)  |
| Identity Filter: [ All Types v ]   Status: [ Active v ]   Auth Mode: [ Local Password v ]         |
+---------------------------------------------------------------------------------------------------+
| USER IDENTITY ROSTER                                                                              |
| User Name       | User Type | Primary Auth Method | MFA Status   | SSO Provider | Security Drift |
| ----------------+-----------+---------------------+--------------+--------------+---------------+
| J_SMITH         | Human     | SAML SSO (Okta)     | Enforced     | OKTA_PROD    | Clean         |
| A_DAVIS         | Human     | Local Password ⚠    | Not Enrolled | None         | NON_SSO_USER  |
| ETL_PIPELINE    | Service   | RSA Key-Pair        | N/A (Key)    | None         | Clean         |
+---------------------------------------------------------------------------------------------------+
| IDENTITY DRIFT WORKBENCH (Selected: A_DAVIS)                                                      |
| Risk: Human user bypasses SSO using legacy local password. Password expires in 12 days.          |
| Last Login: 2026-08-03 09:12 UTC via Password from 192.168.1.45                                    |
|                                                                                                   |
| Actions:                                                                                          |
| [ FORCE SSO CONVERSION ] [ DISABLE PASSWORD AUTH ] [ SEND MFA ENROLLMENT PROMPT ]                 |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Identity Classification & Roster

* Categorizes every identity in the system into `Human Standard`, `Human Admin`, `Service Principal`, or `External Vendor`.
* Tracks primary authentication mechanisms: `SAML SSO`, `OAuth`, `Password`, `Key-Pair`, `PAT`.

### 3.2 SSO Bypass Detection

* Flags human accounts that authenticate using local database passwords instead of SAML/OAuth SSO.
* Measures organizational **SSO Adoption Rate (%)**.

### 3.3 MFA Enrollment Tracking

* Audits MFA registration across all active accounts (`SHOW USERS` -> `HAS_MFA`).
* Highlights administrative accounts (`ACCOUNTADMIN`, `SECURITYADMIN`, `SYSADMIN`) lacking active MFA.

---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native Implementation | Databricks Unity Catalog | AWS Redshift / Postgres |
| --- | --- | --- | --- |
| **Auth Method Audit** | `ACCOUNT_USAGE.LOGIN_HISTORY` (`AUTHENTICATION_METHOD`) | Account Console Identity Audit | `pg_authid` / IAM Auth Logs |
| **SSO Integration** | Security Integrations (`TYPE = SAML2`) | Account-level Single Sign-On | AWS IAM Identity Center |
| **MFA Status** | `SHOW USERS` (`HAS_MFA`) | IdP Enforced MFA State | IdP Enforced MFA State |

---

## 5. REST API & Data Schema

```json
{
  "user_name": "A_DAVIS",
  "user_type": "HUMAN",
  "auth_method": "PASSWORD",
  "sso_enforced": false,
  "mfa_enrolled": false,
  "has_admin_privileges": false,
  "drift_flag": "NON_SSO_HUMAN_USER"
}

```

---

## 6. Edge Cases & Exception Handling

* **Break-Glass Emergency Admins:** Local password accounts designated for break-glass scenarios are exempted from mandatory SSO conversion, but strictly bound to mandatory MFA and short passwords expiration rules.

