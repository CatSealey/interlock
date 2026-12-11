# Specification: Privilege Footprint & Over-Privileging Tab (Governance Health)

## 1. Executive Overview & Management Pain Points
Over-privileging is one of the most common cloud database security vulnerabilities. Users accumulate broad permissions over time—known as **"Privilege Creep"**—granting far more power than required for daily tasks:
- **Unused High-Risk Privileges:** Users holding `CREATE TABLE`, `DROP`, or `MODIFY` permissions on production schemas despite only executing basic `SELECT` queries.
- **Admin Privilege Proliferation:** Unchecked growth of users holding `ACCOUNTADMIN`, `SECURITYADMIN`, or `SYSADMIN` roles in Snowflake.
- **Global Wildcard Grants:** Excessive use of wildcard grants (`GRANT ALL ON ALL TABLES IN SCHEMA...`), granting blanket access across sensitive domain data.
- **Lack of Usage-Based Least Privilege Enforcement:** Difficulty mapping actual executed queries against granted permissions to calculate true privilege utilization rates.

This specification details the **Privilege Footprint Tab**, quantifying privilege utilization rates, identifying over-privileged identities, and automating Least-Privilege recommendations.

---

## 2. Tab Architecture & UI Layout

The Privilege Footprint Tab consists of 4 main operational modules:
1. **Privilege Utilization & Least-Privilege Score**: Overall organizational and user-level efficiency metrics.
2. **Admin Account Proliferation Guard**: Tracking and bounding `ACCOUNTADMIN` and high-privilege assignments.
3. **Unused Privilege Heatmap & Over-Privileged User List**: Highlighting identities with high granted privileges vs low used privileges.
4. **Least-Privilege Right-Sizing Engine**: 1-click generation of scoped role DDLs matching actual query behavior.

```
+---------------------------------------------------------------------------------------------------+
| [Dormancy Sweeper] [Privilege Footprint] [Future Grants] [Network Perimeter] [Resource Auditor] [Health Dashboard] |
+---------------------------------------------------------------------------------------------------+
| PRIVILEGE FOOTPRINT METRICS                                                                        |
| Least-Privilege Health Score: [ 74 / 100 ⚠ ]   Global Over-Privileging Rate: 28%                    |
| Active ACCOUNTADMINs: 5 (Target: <=3)          Wildcard Schema Grants: 14                          |
+---------------------------------------------------------------------------------------------------+
| OVER-PRIVILEGED USERS & ROLES                                                                     |
| Identifier      | Role Assigned | Granted Privs | Used Privs (90d) | Utilization | Risk Level   |
| ----------------+---------------+---------------+------------------+-------------+------------- |
| DANIEL_ANALYST  | ROLE_DATA_DEV | 142 Table Ops | 4 SELECTs only   | 2.8%        | HIGH         |
| SERVICE_REPORT  | ROLE_REPORTER | 85 Schema Ops | 2 SELECTs        | 2.3%        | MEDIUM       |
| SARAH_BI       | ROLE_BI_LEAD  | ACCOUNTADMIN  | 1 SYSADMIN Query | 5.0%        | CRITICAL     |
+---------------------------------------------------------------------------------------------------+
| LEAST-PRIVILEGE RIGHT-SIZING WORKBENCH (Selected: DANIEL_ANALYST)                                 |
| Analysis Period: Past 90 Days (4,210 Queries Executed)                                            |
| Current Role: ROLE_DATA_DEV (Has: INSERT, UPDATE, DELETE, CREATE TABLE, DROP TABLE, SELECT)       |
| Actual Usage: Executes SELECT on `FINANCE.PUBLIC.DAILY_SALES` only.                                |
|                                                                                                   |
| Recommended Action: Revoke ROLE_DATA_DEV and assign SCOPED_ROLE_SALES_READER                      |
| Recommended DDL:                                                                                  |
| REVOKE ROLE ROLE_DATA_DEV FROM USER DANIEL_ANALYST;                                               |
| GRANT ROLE SCOPED_ROLE_SALES_READER TO USER DANIEL_ANALYST;                                       |
|                                                                                                   |
| [ 1-CLICK RIGHT-SIZE PRIVILEGES ] [ EXPORT DDL ] [ MARK INTENTIONAL OVER-PRIVILEGE ]              |
+---------------------------------------------------------------------------------------------------+
```

---

## 3. Core Features & Functional Requirements

### 3.1 Least-Privilege Score & Utilization Analysis
- Computes **Privilege Utilization Percentage**:
  $$\text{Utilization} = \frac{\text{Distinct Privileges Exercised in } N \text{ Days}}{\text{Total Privileges Granted via Role Tree}} \times 100$$
- Flags any user or role with < 10% privilege utilization over a 90-day window as **Over-Privileged**.

### 3.2 High-Privilege Account Proliferation Guard
- Monitors `ACCOUNTADMIN`, `SECURITYADMIN`, and `ORGADMIN` role counts against configured thresholds.
- Alerts on users holding administrative roles who have not performed administrative operations (e.g., user creation, network policy changes) in > 30 days.

### 3.3 Automated Right-Sizing DDL Generator
- Analyzes Snowflake `ACCESS_HISTORY` and `QUERY_HISTORY` to reconstruct exact minimal required privileges for a user.
- Generates DDL to downgrade broad roles or create tight, custom roles matching empirical user behavior.

---

## 4. Multi-Database Abstraction Layer

| Concept | Snowflake Native | Databricks Unity Catalog | PostgreSQL / Redshift |
| :--- | :--- | :--- | :--- |
| **Privilege Audit** | `ACCOUNT_USAGE.ACCESS_HISTORY` | Unity Catalog System Table Lineage | Audit Logs / `pg_catalog` |
| **Admin Tracking** | `SHOW GRANTS OF ROLE ACCOUNTADMIN` | Workspace/Account Admin Roster | Superuser / `pg_roles` |

---

## 5. REST API & Data Schema

```json
{
  "user_id": "DANIEL_ANALYST",
  "current_role": "ROLE_DATA_DEV",
  "privilege_utilization_percent": 2.8,
  "total_granted_privileges": 142,
  "total_used_privileges": 4,
  "recommended_role": "SCOPED_ROLE_SALES_READER",
  "remediation_ddl": "REVOKE ROLE ROLE_DATA_DEV FROM USER DANIEL_ANALYST; GRANT ROLE SCOPED_ROLE_SALES_READER TO USER DANIEL_ANALYST;"
}
```

---

## 6. Edge Cases & Exception Handling
- **Ad-Hoc Emergency DBAs:** DBAs who only use administrative powers during outages are protected from auto-downgrading by assigning "Break-Glass Admin Status".