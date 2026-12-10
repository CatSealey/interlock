# Specification: Credentials & Tokens Security Tab (User Management)

## 1. Executive Overview & Management Pain Points

Managing authentication credentials, personal access tokens (PATs), and RSA key-pairs across human and service users introduces critical security vulnerabilities:

* **Stale & Unrotated Key-Pairs:** Public key-pairs generated for ETL tools (e.g., dbt, Airflow) linger for years without rotation, creating permanent backdoor access.
* **Unmonitored Personal Access Tokens (PATs):** Developers generating long-lived PATs with full admin privileges and storing them in local code scripts.
* **Weak Local Passwords:** Users bypassing corporate SSO with weak local database passwords that lack mandatory expiration rules.
* **Zero-Downtime Rotation Friction:** Engineers avoiding key rotation due to fear of breaking live production data pipelines during credential updates.

This specification details the **Credentials & Tokens Tab**, offering automated key-pair rotation, PAT lifespan enforcement, weak password auditing, and dual-key staging.

---

## 2. Tab Architecture & UI Layout

The Credentials & Tokens Tab consists of 4 primary operational zones:

1. **Credential Health Summary**: Overview of active key-pairs, PATs, password ages, and rotation compliance rates.
2. **Key-Pair Dual-Staging & Rotation Workbench**: Interface to stage secondary RSA keys for zero-downtime rotation.
3. **PAT Lifespan & Ceiling Enforcer**: Catalog of active personal access tokens and expiration enforcement controls.
4. **Password Exposure & MFA Audit Queue**: Highlighting local password users lacking MFA.

```text
+---------------------------------------------------------------------------------------------------+
| [User Provisioning] [Role & SoD Assignment] [User Offboarding] [Credentials & Tokens] [Partner Access] |
+---------------------------------------------------------------------------------------------------+
| CREDENTIAL & TOKEN HEALTH OVERVIEW                                                                |
| Active Key-Pairs: 38   Overdue Key Rotations (>90d): 4 ⚠   Active PATs: 18   Password Users: 6 |
| [ ENFORCE KEY ROTATION SCHEDULE ] [ REVOKE ALL EXPIRED PATS ]                                     |
+---------------------------------------------------------------------------------------------------+
| CREDENTIAL & TOKEN ROSTER                                                                         |
| Identifier      | User Type | Credential Type | Age / Lifespan | Rotation Status | Risk Severity |
| ----------------+-----------+-----------------+----------------+-----------------+---------------|
| SERVICE_DBT     | Service   | RSA Key-Pair    | 180 days       | OVERDUE ⚠       | HIGH          |
| J_SMITH_ANALYST | Human     | PAT Token       | 365 days       | EXPIRING (14d)  | MEDIUM        |
| LOCAL_DBA_USER  | Human     | Local Password  | 120 days       | NO_MFA ✗        | CRITICAL      |
+---------------------------------------------------------------------------------------------------+
| ZERO-DOWNTIME KEY ROTATION WORKBENCH (Selected: SERVICE_DBT)                                      |
| RSA Public Key 1 (Active)   : `SHA256:4a8f...92e1` (Set 180 days ago)                             |
| RSA Public Key 2 (Staging)  : `SHA256:88bc...11f2` (Staged 2 mins ago)                              |
|                                                                                                   |
| Step 1: Stage New RSA Key as `RSA_PUBLIC_KEY_2`                        [ COMPLETED ✓ ]           |
| Step 2: Update Application Credentials in Client (dbt Cloud)           [ AWAITING VERIFICATION ] |
| Step 3: Promote Key 2 & Revoke Primary Key 1                           [ EXECUTE REVOCATION ]    |
|                                                                                                   |
| [ TEST SECONDARY KEY CONNECTION ] [ COMPLETE KEY ROTATION ]                                       |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Zero-Downtime Dual Key-Pair Rotation

* Leverages Snowflake's dual-key parameters (`RSA_PUBLIC_KEY` and `RSA_PUBLIC_KEY_2`):

1. Generates and sets a new public key as `RSA_PUBLIC_KEY_2`.
2. Allows client application to switch to the new private key.
3. Verifies successful query execution using Key 2.
4. Clears `RSA_PUBLIC_KEY`, promoting Key 2 to primary without pipeline downtime.

### 3.2 PAT Maximum Lifespan Enforcement

* Enforces corporate maximum lifetimes on Personal Access Tokens (e.g., Max 30 days for contractors, Max 90 days for employees).
* Automatically revokes non-compliant PATs upon expiration.

### 3.3 Password Security & SCIM SSO Alignment Audit

* Identifies accounts using local database passwords and verifies whether mandatory MFA is active (`HAS_MFA = TRUE`).
* Flags SCIM-provisioned SSO accounts that have local password authentication enabled (`HAS_PASSWORD = TRUE`) as security anomalies and generates remediation DDL (`ALTER USER ... UNSET PASSWORD`).

---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native | Databricks Unity Catalog | PostgreSQL / Redshift |
| --- | --- | --- | --- |
| **Key-Pair Auth** | `RSA_PUBLIC_KEY` & `RSA_PUBLIC_KEY_2` | Databricks Secrets / PAT | SSL Client Certificates |
| **PAT Token Control** | Security Integrations / OAuth | Workspace Tokens API | User Password Expiry (`VALID UNTIL`) |
| **Force Password Change** | `ALTER USER ... SET MUST_CHANGE_PASSWORD = TRUE` | IdP Password Reset Flow | `ALTER ROLE ... PASSWORD '...' VALID UNTIL ...` |

---

## 5. REST API & Data Schema

```json
{
  "username": "SERVICE_DBT",
  "credential_type": "RSA_KEY_PAIR",
  "key_age_days": 180,
  "rotation_status": "OVERDUE",
  "has_secondary_key_staged": true,
  "primary_fingerprint": "SHA256:4a8f...92e1",
  "secondary_fingerprint": "SHA256:88bc...11f2"
}

```

---

## 6. Edge Cases & Exception Handling

* **Automated Expiration Warnings:** Sends automated Slack/Email alerts to registered credential owners 30 days, 14 days, and 1 day prior to key-pair or PAT expiration.
