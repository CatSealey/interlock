# Specification: Future Grants & Default Access Management Tab (Governance Health)

## 1. Executive Overview & Management Pain Points
Snowflake's **Future Grants** feature (`GRANT <privilege> ON FUTURE TABLES IN SCHEMA ... TO ROLE ...`) automates access management for new database objects. However, unmonitored future grants introduce severe security vulnerabilities:
- **Silent Over-Granting / Access Leakage:** An overly permissive future grant on a schema (e.g., `GRANT ALL ON FUTURE TABLES TO ROLE_ANALYST`) means sensitive tables created in that schema instantly expose PII or confidential financial records upon creation.
- **Future Grant Drift:** Mismatches between expected security policies defined in governance software and raw Snowflake future grant statements added manually by engineers.
- **Orphaned & Conflicting Future Grants:** Overlapping future grants assigned to multiple conflicting roles, creating ambiguous ownership or implicit SoD violations when objects are materialized.

This specification details the **Future Grants Tab**, auditing future access rules across schemas and databases, detecting policy drift, and enforcing baseline default permission patterns.

---

## 2. Tab Architecture & UI Layout

The Future Grants Tab consists of 4 primary operational zones:
1. **Schema Future Grant Inventory**: Tree-view of managed databases, schemas, and active future grant definitions.
2. **Drift & Over-Granting Alert Queue**: Mismatches between expected governance baselines and Snowflake engine states.
3. **Default Access Policy Matrix**: Standardized templates defining what future access should be granted upon table creation.
4. **Automated Schema Re-alignment Workbench**: 1-click execution of corrective DDLs to clean rogue future grants.

```
+---------------------------------------------------------------------------------------------------+
| [Dormancy Sweeper] [Privilege Footprint] [Future Grants] [Network Perimeter] [Resource Auditor] [Health Dashboard] |
+---------------------------------------------------------------------------------------------------+
| FUTURE GRANTS INVENTORY & DRIFT STATUS                                                           |
| Total Managed Schemas: 42   Future Grant Drift Detected: 3 Schemas ⚠  Unsafe Wildcards: 1        |
| Filter Database: [ FIN_PROD_DB v ]   Filter Schema: [ ALL v ]                                    |
+---------------------------------------------------------------------------------------------------+
| SCHEMA FUTURE GRANT DRIFT QUEUE                                                                   |
| Schema Path       | Target Object | Expected Role / Grant   | Actual Snowflake State   | Risk   |
| ------------------+---------------+-------------------------+--------------------------+------- |
| FIN_PROD.PAYOUTS  | TABLES        | ROLE_FIN_READ (SELECT)  | ROLE_ANALYST (ALL PRIVS) | CRITICAL|
| HR_DB.EMPLOYEES   | TABLES        | ROLE_HR_MGR (SELECT)    | PUBLIC (SELECT)          | HIGH   |
+---------------------------------------------------------------------------------------------------+
| FUTURE GRANT INSPECTOR & RE-ALIGNMENT (Selected: FIN_PROD.PAYOUTS)                                |
| Object Type: TABLES | Created By: MANUAL_SQL_SCRIPT                                               |
| Violation Details: Rogue `GRANT ALL ON FUTURE TABLES` detected for non-finance role ROLE_ANALYST.  |
|                                                                                                   |
| Corrective DDL Script:                                                                            |
| REVOKE ALL ON FUTURE TABLES IN SCHEMA FIN_PROD.PAYOUTS FROM ROLE ROLE_ANALYST;                    |
| GRANT SELECT ON FUTURE TABLES IN SCHEMA FIN_PROD.PAYOUTS TO ROLE ROLE_FIN_READ;                  |
|                                                                                                   |
| [ 1-CLICK RE-ALIGN FUTURE GRANTS ] [ EXPORT SQL ] [ APPROVE DRIFT AS EXCEPTION ]                  |
+---------------------------------------------------------------------------------------------------+
```

---

## 3. Core Features & Functional Requirements

### 3.1 Continuous Future Grant Auditing
- Queries Snowflake `SHOW FUTURE GRANTS IN SCHEMA <schema_name>` across all managed environments.
- Maps actual grants against InterLock's **Desired RBAC Governance Model**.

### 3.2 Unsafe Wildcard & Role Leakage Detection
- Flags dangerous future grants:
  - `GRANT ALL PRIVILEGES ON FUTURE ...`
  - Future grants assigned to the `PUBLIC` role.
  - Future write/delete grants (`INSERT`, `UPDATE`, `DELETE`) given to read-only roles.

### 3.3 Automated Future Access Re-alignment
- Automatically constructs DDL scripts to `REVOKE` rogue future grants and re-apply configured baseline grants whenever new schemas are provisioned.

---

## 4. Multi-Database Abstraction Layer

| Concept | Snowflake Native | Databricks Unity Catalog | PostgreSQL / Redshift |
| :--- | :--- | :--- | :--- |
| **Future Grants** | `SHOW FUTURE GRANTS IN SCHEMA` | Unity Catalog Default Schema Permissions | `ALTER DEFAULT PRIVILEGES IN SCHEMA` |

---

## 5. REST API & Data Schema

```json
{
  "database_name": "FIN_PROD",
  "schema_name": "PAYOUTS",
  "object_type": "TABLES",
  "drift_detected": true,
  "actual_grants": [
    {"role": "ROLE_ANALYST", "privilege": "ALL PRIVILEGES"}
  ],
  "expected_grants": [
    {"role": "ROLE_FIN_READ", "privilege": "SELECT"}
  ],
  "remediation_ddl": "REVOKE ALL ON FUTURE TABLES IN SCHEMA FIN_PROD.PAYOUTS FROM ROLE ROLE_ANALYST; GRANT SELECT ON FUTURE TABLES IN SCHEMA FIN_PROD.PAYOUTS TO ROLE ROLE_FIN_READ;"
}
```

---

## 6. Edge Cases & Exception Handling
- **Managed Access Schemas (MAS):** Automatically validates whether Snowflake `MANAGED ACCESS` schemas are enabled to prevent table owners from issuing custom grants that override future grant rules.