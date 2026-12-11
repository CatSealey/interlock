# Specification: Resource Auditor & Cost-Governance Tab (Governance Health)

## 1. Executive Overview & Management Pain Points
In cloud data platforms, governance extends beyond access security to **Cost Governance** and resource optimization. Misconfigured compute or runaway queries create massive financial loss:
- **Runaway Warehouse Spends:** Virtual warehouses left running indefinitely without auto-suspend settings configured.
- **Unbounded Query Timeouts:** Long-running, un-optimized or looping queries consuming thousands of credits due to missing `STATEMENT_TIMEOUT_IN_SECONDS` limits.
- **Over-Sized Compute Allocation:** Allocating Large (L) or Extra-Large (XL) virtual warehouses for basic low-complexity reporting workloads.
- **Lack of Cost Attribution:** Inability to map credit consumption back to specific business units, roles, or users.

This specification details the **Resource Auditor Tab**, auditing compute configurations, enforcing auto-suspend/timeout baselines, and attributing resource consumption to business roles.

---

## 2. Tab Architecture & UI Layout

The Resource Auditor Tab consists of 4 primary operational modules:
1. **Compute Efficiency & Credit Burn Summary**: Total credit consumption, warehouse health score, and cost anomalies.
2. **Virtual Warehouse Configuration Auditor**: Real-time audit of auto-suspend, auto-resume, and scaling policies.
3. **Runaway Query & Timeout Enforcement Queue**: Identifies schemas and warehouses lacking query timeout caps.
4. **Cost Attribution & Role Burn Leaderboard**: Top credit-consuming roles and users across the platform.

```
+---------------------------------------------------------------------------------------------------+
| [Dormancy Sweeper] [Privilege Footprint] [Future Grants] [Network Perimeter] [Resource Auditor] [Health Dashboard] |
+---------------------------------------------------------------------------------------------------+
| COMPUTE HEALTH & CREDIT BURN METRICS                                                              |
| Monthly Burn Rate: 4,210 Credits (Est. $12,630)   Uncapped Warehouses: 2 ⚠                        |
| Warehouses without Auto-Suspend: 1 ✗             Missing Statement Timeouts: 4 Schemas            |
+---------------------------------------------------------------------------------------------------+
| VIRTUAL WAREHOUSE AUDIT QUEUE                                                                     |
| Warehouse Name   | Size  | Auto-Suspend | Auto-Resume | Max Clusters | Monthly Credits | Status   |
| -----------------+-------+--------------+-------------+--------------+-----------------+--------- |
| DEV_WAREHOUSE    | LARGE | DISABLED ✗   | TRUE        | 5            | 1,840 CR        | CRITICAL |
| ANALYTICS_WH     | XLARGE| 600 seconds  | TRUE        | 3            | 1,920 CR        | WARNING  |
| COMPLIANCE_WH    | SMALL | 60 seconds   | TRUE        | 1            | 450 CR          | PASS     |
+---------------------------------------------------------------------------------------------------+
| RESOURCE OPTIMIZATION WORKBENCH (Selected: DEV_WAREHOUSE)                                         |
| Misconfiguration: Auto-suspend is DISABLED. Warehouse burns credits even when idle.               |
|                                                                                                   |
| Recommended Baseline Config:                                                                      |
| Set Auto-Suspend = 300 seconds (5 mins) | Set STATEMENT_TIMEOUT_IN_SECONDS = 3600 (1 hour)        |
|                                                                                                   |
| Remediation DDL:                                                                                  |
| ALTER WAREHOUSE DEV_WAREHOUSE SET AUTO_SUSPEND = 300 AUTO_RESUME = TRUE;                          |
| ALTER WAREHOUSE DEV_WAREHOUSE SET STATEMENT_TIMEOUT_IN_SECONDS = 3600;                            |
|                                                                                                   |
| [ 1-CLICK APPLY OPTIMIZATION ] [ EXPORT DDL ] [ MARK INTENTIONAL OVERRIDE ]                       |
+---------------------------------------------------------------------------------------------------+
```

---

## 3. Core Features & Functional Requirements

### 3.1 Warehouse Configuration Auditing
- Continuously inspects Snowflake warehouse parameters (`SHOW WAREHOUSES`):
  - **Auto-Suspend:** Flags any warehouse where `AUTO_SUSPEND IS NULL` or $>600$ seconds.
  - **Auto-Resume:** Ensures `AUTO_RESUME = TRUE` to prevent manual intervention locks.
  - **Statement Timeout:** Enforces global/warehouse-level `STATEMENT_TIMEOUT_IN_SECONDS` limits to kill runaway queries automatically.

### 3.2 Cost Attribution by Role & User
- Integrates with `ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY` and `QUERY_HISTORY` to attribute dollar spend directly to specific governance roles (e.g., `ROLE_DATA_SCIENCE` burned 45% of credits).

### 3.3 Resource Monitor Enforcement
- Audits whether Snowflake **Resource Monitors** with credit quotas and automated notification/suspend triggers are assigned to all active warehouses.

---

## 4. Multi-Database Abstraction Layer

| Concept | Snowflake Native | Databricks Unity Catalog | PostgreSQL / Redshift |
| :--- | :--- | :--- | :--- |
| **Compute Object** | Virtual Warehouse | SQL Warehouse / Clusters | Redshift Clusters / Postgres Nodes |
| **Auto-Suspend** | `AUTO_SUSPEND` (seconds) | Auto-Stop (minutes) | Pause/Resume Schedule |
| **Query Timeout** | `STATEMENT_TIMEOUT_IN_SECONDS` | `max_execution_time` | `statement_timeout` |

---

## 5. REST API & Data Schema

```json
{
  "warehouse_name": "DEV_WAREHOUSE",
  "warehouse_size": "LARGE",
  "auto_suspend_seconds": null,
  "auto_resume": true,
  "monthly_credits_consumed": 1840.5,
  "has_resource_monitor": false,
  "remediation_ddl": "ALTER WAREHOUSE DEV_WAREHOUSE SET AUTO_SUSPEND = 300 AUTO_RESUME = TRUE;"
}
```

---

## 6. Edge Cases & Exception Handling
- **24/7 Production Ingestion Warehouses:** Snowpipe or streaming warehouses requiring zero auto-suspend are registered as "Continuous Compute Exceptions" to bypass alerts.
