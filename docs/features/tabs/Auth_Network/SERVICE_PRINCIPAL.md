# Specification: Service Principal & Key-Pair Governance Tab (Auth & Network Security)

## 1. Executive Overview & Management Pain Points

Automated integration tools, ETL pipelines (dbt, Matillion), and BI tools (Tableau, PowerBI) connect via non-human Service Accounts. Managing non-human access introduces unique security vulnerabilities:

* **Unrotated API Keys & RSA Key-Pairs:** Key pairs generated for pipelines are rarely rotated, remaining valid for years.
* **Lack of Ownership:** Service accounts created without registered application owners or team contacts, creating confusion during pipeline failures.
* **Over-Privileged Service Accounts:** Assigning broad administrative roles to ETL jobs instead of tight, scoped service roles.
* **Interactive Login Misuse:** Service accounts being used interactively by human developers via browser UI.

This specification details the **Service Principals Tab**, enforcing owner registration, automated RSA key rotation, and non-human credential lifecycle management.

---

## 2. Tab Architecture & UI Layout

The Service Principals Tab features 4 operational zones:

1. **Service Principal Registry**: Inventory of non-human accounts, application owners, and key ages.
2. **Key-Pair Rotation Workbench**: Zero-downtime dual-key staging interface.
3. **Unrotated Key Alert Queue**: Highlighting credentials exceeding rotation thresholds (>90 days).
4. **Interactive Login Misuse Detector**: Flagging service accounts logging in via web browser interfaces.

```
+---------------------------------------------------------------------------------------------------+
| [Network Explorer] [Authentication] [Auth Policies] [Network Policies] [Compliance] [Service Principals] |
+---------------------------------------------------------------------------------------------------+
| SERVICE PRINCIPAL & KEY-PAIR GOVERNANCE                                                           |
| Service Accounts: 42   Key-Pairs Active: 38   Expiring Keys (<15d): 4   Unrotated (>180d): 6 ⚠    |
| [ + PROVISION SERVICE PRINCIPAL ] [ ENFORCE KEY ROTATION SCHEDULE ]                               |
+---------------------------------------------------------------------------------------------------+
| SERVICE ACCOUNT INVENTORY                                                                         |
| Account Name     | App Owner       | Auth Mechanism | Key Age  | Rotation Policy | Risk Level |
| -----------------+-----------------+----------------+----------+-----------------+------------|
| ETL_SNOWPIPE     | Data Platform   | RSA Public Key | 210 days | 90 Days (Overdue| HIGH ⚠     |
| BI_POWERBI_PROD  | Analytics Team  | OAuth Client   | 45 days  | 180 Days        | LOW        |
| CI_CD_DEPLOYER   | DevOps Team     | RSA Public Key | 12 days  | 60 Days         | LOW        |
+---------------------------------------------------------------------------------------------------+
| KEY-PAIR ROTATION WORKBENCH (Selected: ETL_SNOWPIPE)                                              |
| Owner Contact: data-eng-alerts@company.com                                                        |
| Primary Key Fingerprint: SHA256:4a8f...92e1 (Set 210 days ago)                                    |
| Secondary Key Fingerprint: Empty (Ready for rotation)                                            |
|                                                                                                   |
| [ GENERATE NEW RSA KEY-PAIR ] [ STAGE SECONDARY KEY ] [ REVOKE PRIMARY KEY ]                      |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Mandatory Service Principal Registration

* Requires registering an application owner email, business justification, and target tool name (e.g., `dbt Cloud`, `Tableau`) for every non-human user created in Snowflake.

### 3.2 Zero-Downtime RSA Key-Pair Rotation

* Leverages Snowflake's dual-key support (`RSA_PUBLIC_KEY` and `RSA_PUBLIC_KEY_2`):
1. Generates new RSA 2048/4096 key pair.
2. Sets new key as `RSA_PUBLIC_KEY_2` on Snowflake user.
3. Prompts engineer to update client application credentials.
4. Confirms successful query execution using `RSA_PUBLIC_KEY_2`.
5. Clears `RSA_PUBLIC_KEY`, completing zero-downtime rotation.



### 3.3 Interactive Browser Login Detector

* Alerts if an account classified as a Service Principal logs in via `SNOWSIGHT` web UI or uses password authentication instead of driver API interfaces.

---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native Implementation | Databricks Unity Catalog | AWS Redshift / Postgres |
| --- | --- | --- | --- |
| **Service Account** | `USER` (`TYPE = SERVICE`) | Service Principals API | IAM Service Roles / DB Users |
| **Key Management** | `RSA_PUBLIC_KEY` & `RSA_PUBLIC_KEY_2` | OAuth Tokens / Service Secrets | IAM Key Pairs & Secrets Manager |

---

## 5. REST API & Data Schema

```json
{
  "service_account_id": "ETL_SNOWPIPE",
  "owner_email": "data-eng-alerts@company.com",
  "auth_type": "KEY_PAIR",
  "key_age_days": 210,
  "rotation_status": "OVERDUE",
  "has_secondary_key": false
}

```

---

## 6. Edge Cases & Exception Handling

* **Automated Expiration Alerts:** Sends automated Slack/Email alerts to registered owner 30 days, 14 days, and 1 day prior to key pair or PAT expiration.
""",
"Session_Tokens_Tab_Specification.md": """# Specification: Session & Token Security Tab (Auth & Network Security)

## 1. Executive Overview & Management Pain Points

Once authentication and network policy checks succeed, active sessions and security tokens govern ongoing interaction with the database. Key pain points include:

* **Orphaned Live Sessions:** Long-running Python scripts or Jupyter notebooks remaining connected indefinitely even after a user's role or access has been revoked.
* **Unmonitored Personal Access Tokens (PATs):** Users generating personal access tokens or OAuth refresh tokens with excessive lifespans.
* **Session Hijacking / Geographic Hopping:** Session tokens being stolen and re-used across radically different geographic locations or untrusted IP addresses.

This specification details the **Session & Token Security Tab**, tracking active sessions in real time, providing 1-click session kill-switches, and enforcing token lifespan ceilings.

---

## 2. Tab Architecture & UI Layout

The Session & Token Security Tab consists of 4 operational sub-panels:

1. **Live Session & Token Inventory**: Real-time summary of active database sessions and active OAuth/PAT tokens.
2. **Session Hijacking & IP Hopping Inspector**: Anomaly detector highlighting sessions changing IP locations.
3. **Token Lifespan & Ceiling Enforcer**: Auditing active PATs against corporate maximum age limits.
4. **Emergency Session Kill-Switch Workbench**: 1-click termination interface for suspicious active connections.

```
+---------------------------------------------------------------------------------------------------+
| [Network Explorer] [Authentication] [Auth Policies] [Network Policies] [Compliance] [Session & Tokens] |
+---------------------------------------------------------------------------------------------------+
| SESSION & ACCESS TOKEN LIFECYCLE MANAGEMENT                                                        |
| Active Live Sessions: 142   Active OAuth Tokens: 88   Active PATs: 24   Anomalous Sessions: 1 ⚠    |
| [ TERMINATE ALL ANOMALOUS SESSIONS ] [ CONFIGURE MAXIMUM SESSION TIMEOUTS ]                        |
+---------------------------------------------------------------------------------------------------+
| ACTIVE SESSION & TOKEN MONITOR                                                                    |
| Session / Token ID | User Name   | Client Application  | Login IP      | Session Age | Risk Status|
| -------------------+-------------+---------------------+---------------+-------------+------------|
| SESS-994102        | D_ANALYST   | Python Connector    | 192.168.1.100 | 18 hours    | NORMAL     |
| TOKEN-OAUTH-882    | M_EXECUTIVE | Snowsight Mobile    | 172.56.12.4   | 4 days      | NORMAL     |
| SESS-881204        | J_CONTRACTOR| DBeaver Universal   | 45.12.8.99    | 32 hours    | ANOMALY ⚠  |
+---------------------------------------------------------------------------------------------------+
| SESSION FORENSICS & TERMINATION WORKBENCH (Selected: SESS-881204)                                 |
| Anomaly: Session created in USA (192.168.1.5) but subsequent query executed from Europe (45.12.8.99).|
| Target User: J_CONTRACTOR (Contractor role)                                                       |
|                                                                                                   |
| [ KILL LIVE SESSION IMMEDIATELY ] [ REVOKE USER TOKENS ] [ LOCK USER ACCOUNT ]                    |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Live Session Kill-Switch

* Queries active session metadata in real-time (`ACCOUNT_USAGE.SESSIONS`).
* Provides 1-click execution to terminate live sessions (`SYSTEM$ABORT_SESSION(session_id)`) and cancel active running queries.

### 3.2 Geographic IP Hopping Detection

* Detects if an active session token issued to an IP in Location A (e.g., New York, USA) suddenly executes queries from Location B (e.g., Frankfurt, Germany) without re-authentication.

### 3.3 Token Lifespan Cap

* Enforces corporate maximum lifetimes for Personal Access Tokens (e.g., Max 30 days for contractors, Max 1 year for service accounts) and flags non-compliant tokens for revocation.

---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native Implementation | Databricks Unity Catalog | AWS Redshift / Postgres |
| --- | --- | --- | --- |
| **Session Control** | `SYSTEM$ABORT_SESSION(session_id)` | Active Clusters / Workspace Sessions | `pg_terminate_backend(pid)` / Cancel Query |
| **Session Telemetry** | `ACCOUNT_USAGE.SESSIONS` | Workspace Audit Session Events | `pg_stat_activity` |

---

## 5. REST API & Data Schema

```json
{
  "session_id": "SESS-881204",
  "user_name": "J_CONTRACTOR",
  "initial_ip": "192.168.1.5",
  "current_ip": "45.12.8.99",
  "session_age_hours": 32,
  "anomaly_flag": "GEOGRAPHIC_IP_HOPPING"
}

```

---

## 6. Edge Cases & Exception Handling

* **VPN Failover False Positives:** Distinguishes between legitimate VPN endpoint changes and suspicious cross-country geographic jumps by incorporating corporate VPN subnet allowlists.
