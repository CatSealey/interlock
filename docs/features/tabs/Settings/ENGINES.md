# Specification: Engine Connections & Multi-Database Targets Settings Tab

## 1. Executive Overview & Management Pain Points
Managing target database connections across enterprise platforms (Snowflake, Databricks Unity Catalog, PostgreSQL, Redshift, BigQuery) presents critical administrative and security hurdles:
- **Credential Sprawl & Secret Leakage:** Hardcoding service account passwords or private keys in application config files creates security risks.
- **Over-Privileged Governance Connections:** Connecting InterLock using superuser accounts (`ACCOUNTADMIN` or `postgres` superuser) violates least privilege, exposing target databases if InterLock is compromised.
- **Connection Latency & Session Instability:** Database driver timeouts, network policy blocks, or invalid key-pair configurations breaking background health checks or monitoring pipelines.
- **Lack of Multi-Engine Abstraction:** Governance software failing to account for target engine differences (e.g., Snowflake account locator vs Databricks workspace host vs Postgres port/database).

This specification details the **Engine Connections Tab**, managing database connections, credential vaulting, key-pair authentication, driver parameters, and connection health diagnostics.

---

## 2. Tab Architecture & UI Layout

The Engine Connections Tab features 4 operational zones:
1. **Target Engine Roster & Active Status**: Multi-database target inventory with real-time connectivity status.
2. **Connection Credentials & Key Vault Manager**: Key-pair, OAuth 2.0, or Secret Manager integration setup.
3. **Least-Privilege Connection Validator**: Verifying InterLock's connection account holds necessary governance privileges without excess admin power.
4. **Network & Driver Parameter Tuner**: Managing connection timeouts, retry limits, and private link endpoints.


```

+---------------------------------------------------------------------------------------------------+
| [Nav Visibility] [SCIM Simulation] [Engine Connections] [Governance Defaults] [Platform RBAC]     |
+---------------------------------------------------------------------------------------------------+
| REGISTERED DATABASE CONNECTIONS                                                                   |
| Connection Name    | Engine Type    | Host / Account Locator  | Auth Method | Status  | Action    |
| -------------------+----------------+-------------------------+-------------+---------+---------- |
| SNOWFLAKE_PROD_US  | Snowflake      | xy12345.us-east-1       | Key-Pair    | ONLINE  | [TEST][ED]|
| DATABRICKS_UC_PROD | Databricks UC  | adb-98123.azuredatabricks| OAuth Token | ONLINE  | [TEST][ED]|
| PG_FINANCE_STAGING | PostgreSQL     | pg-fin.corp.internal:5432| Vault Secret| ONLINE  | [TEST][ED]|
+---------------------------------------------------------------------------------------------------+
| CONNECTION CONFIGURATION WORKBENCH (Selected: SNOWFLAKE_PROD_US)                                  |
| Target Engine: Snowflake   Environment Tier: PRODUCTION                                     |
| Account Identifier: `xy12345.us-east-1`   Warehouse: `GOVERNANCE_WH`                            |
| Service User: `INTERLOCK_SERVICE_USER`   Role: `INTERLOCK_GOVERNANCE_ROLE`                        |
| Authentication Method: [ Key-Pair Authentication (RSA 2048) v ]                                 |
| Secret Provider: [ HashiCorp Vault (Secret Path: secret/data/snowflake) v ]                      |
|                                                                                                   |
| [ TEST CONNECTION & PRIVILEGES ] [ ROTATE KEY-PAIR ] [ SAVE CONNECTION CONFIG ]                  |
+---------------------------------------------------------------------------------------------------+
| CONNECTION HEALTH & LEAST-PRIVILEGE AUDIT RESULTS                                                 |
| - Connection Status: SUCCESS (Latency: 142ms)                                                     |
| - Key-Pair Validity: VALID (Expires in 84 Days)                                                 |
| - Privilege Check: PASS (Has `SHOW GRANTS`, `ACCOUNT_USAGE` Read)                                |
| - Security Warning: `INTERLOCK_SERVICE_USER` holds `SECURITYADMIN` (Over-privileged! Target: Scoped Role)|
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Enterprise Credential Vault Integration
- Direct integration with HashiCorp Vault, AWS Secrets Manager, Azure Key Vault, and CyberArk.
- Rotates service keys and private keys directly from the UI without downtime or application restarts.

### 3.2 Automated Least-Privilege Connection Auditing
- When testing a connection, InterLock verifies:
  1. Can connect successfully.
  2. Possesses required read/write permissions for governance tasks (e.g., reading `ACCOUNT_USAGE` views in Snowflake).
  3. **Does NOT hold excessive administrative roles** (e.g., flagging if `ACCOUNTADMIN` is used instead of a dedicated service role).

### 3.3 Connection Pooling & Failover
- Manages connection pool sizes, query timeouts, and retry logic to avoid overwhelming target database warehouses during intensive health check scans.

---

## 4. Multi-Database Connection Matrix

| Engine | Required Parameters | Auth Methods Supported | Governance Privilege Scope |
| :--- | :--- | :--- | :--- |
| **Snowflake** | Account Identifier, Warehouse, Database, Schema, User, Role | RSA Key-Pair, OAuth 2.0, PAT | Read `ACCOUNT_USAGE`, execute DDL for managed roles |
| **Databricks** | Hostname, HTTP Path, Catalog, Personal Access Token | OAuth Service Principal, PAT | Unity Catalog System Table Read, Metastore Grants |
| **PostgreSQL** | Host, Port, Database Name, SSL Mode | TLS Certs, Vault Passwords, IAM Auth | Read `pg_catalog`, `pg_stat_activity` |

---

## 5. REST API & Data Schema

```json
{
  "connection_id": "conn_sf_prod_01",
  "engine_type": "SNOWFLAKE",
  "environment_tier": "PRODUCTION",
  "account_identifier": "xy12345.us-east-1",
  "service_user": "INTERLOCK_SERVICE_USER",
  "governance_role": "INTERLOCK_GOVERNANCE_ROLE",
  "auth_type": "KEY_PAIR",
  "vault_integration": {
    "provider": "HASHICORP_VAULT",
    "secret_path": "secret/data/snowflake_prod"
  },
  "health_status": {
    "is_online": true,
    "latency_ms": 142,
    "least_privilege_compliant": false
  }
}
