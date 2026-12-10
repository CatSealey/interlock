# Specification: Auto-Revoke Engine & Guardrails Tab (RBAC Orchestration)

## 1. Executive Overview & Management Pain Points

Manual governance monitoring leaves critical security delays between detecting unauthorized access and revoking it:
* **Delayed Revocation Reaction Time:** Rogue grants or SoD violations remaining active for days before security administrators manually intervene[cite: 47, 49].
* **Accidental Administrative Lockouts:** Automated remediation scripts accidentally modifying system roles (`ACCOUNTADMIN`) or breaking production pipelines[cite: 49].
* **Privilege Accumulation from Inactivity:** Roles retaining permissions on databases they haven't accessed in months or years[cite: 47, 49].

This specification details the **Auto-Revoke Engine & Guardrails Tab**, providing an active self-healing daemon, protected system whitelists, automated SoD enforcement, and a least-privilege optimizer[cite: 47, 48, 49].

---

## 2. Tab Architecture & UI Layout

The Auto-Revoke Engine & Guardrails Tab consists of 4 primary operational zones:
1. **Self-Healing Daemon Control Center**: Master toggle for active self-healing modes and execution frequency settings[cite: 47, 49].
2. **Protected System Whitelist Configuration**: Management panel locking core infrastructure roles from automated alteration[cite: 49].
3. **SoD Conflict Policy Enforcer**: Rule configuration blocking incompatible role combinations[cite: 47, 48].
4. **Least Privilege Usage Optimizer**: Analytics feed highlighting inactive, unused role permissions recommended for safe revocation[cite: 49].

```text
+---------------------------------------------------------------------------------------------------+
| [Account Roles] [Quick Start Templates] [Database Roles] [Lifecycle] [Mutation] [Drift] [Guardrails]|
+---------------------------------------------------------------------------------------------------+
| SELF-HEALING ENGINE & GUARDRAILS CONFIGURATION                                                    |
| Daemon Status: [ ACTIVE (Self-Healing Enforced) v ]   Execution Interval: [ Every 15 Mins v ]    |
| Security Level: STRICT   System Whitelist Protection: [ ENGAGED 🔒 ]                              |
+---------------------------------------------------------------------------------------------------+
| SOD CONFLICT & GUARDRAIL POLICIES                                                                 |
| Rule ID    | Policy Name            | Conflicting Roles                | Action Strategy     |
| -----------+------------------------+----------------------------------+-------------------- |
| `SOD_01`   | Financial Separation   | `ROLE_TRADER` + `TRADE_APPROVER` | BLOCK_AND_REVOKE    |
| `SYS_LOCK` | Core System Protection | `ACCOUNTADMIN`, `SECURITYADMIN`  | IMMUTABLE_WHITELIST |
+---------------------------------------------------------------------------------------------------+
| LEAST PRIVILEGE OPTIMIZER CARDS (Inactivity Window: >90 Days)                                     |
| Card #104: Role `BI_REPORTER` has not executed `SELECT` on `FINANCE_DB.PAYROLL` in 120 days.       |
| Impact  : Low (0 active queries dependent on this grant).                                         |
| Recommendation: Revoke unused schema grant to shrink attack surface.[cite: 49]                              |
|                                                                                                   |
| [ APPLY RECOMMENDED OPTIMIZATION ] [ DISMISS OPTIMIZATION CARD ]                                  |
+---------------------------------------------------------------------------------------------------+

```

## 3. Core Features & Functional Requirements

### 3.1 Self-Healing Auto-Revoke Daemon

* Automatically revokes unapproved Type B rogue grants on a configurable background schedule (e.g., every 15 minutes).

* Logs every self-healing action to an immutable audit trail (`GOVERNANCE_AUDIT_LOG`).

### 3.2 Protected System Whitelist

* Hardcoded guardrail blocking the engine from modifying core system roles (`ACCOUNTADMIN`, `SECURITYADMIN`, `USERADMIN`, `SYSADMIN`, `PUBLIC`).

### 3.3 Least Privilege Usage Optimizer

* Scans query execution history (`QUERY_HISTORY`) to locate permissions unused for $>90$ days.

* Generates actionable optimization cards recommending safe grant revocations.

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native | Databricks Unity Catalog | PostgreSQL / Redshift |
| --- | --- | --- | --- |
| **Auto-Revoke Run** | Transactional `REVOKE` DDL

 | Unity Catalog REST API Revoke | Synchronous `REVOKE` Commands |
| **Usage Scanning** | `SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY`<br> | Databricks Audit Logs System Tables | `pg_stat_statements` Query Logs |
| **System Lockdown** | Lock System Integration Roles | Lock Workspace Admin Principals | Lock Superuser / Postgres Roles |

## 5. REST API & Data Schema

```json
{
  "self_healing_daemon_enabled": true,
  "execution_interval_minutes": 15,
  "protected_system_roles": ["ACCOUNTADMIN", "SECURITYADMIN", "USERADMIN", "SYSADMIN", "PUBLIC"],
  "sod_rules_enforced": [
    {
      "rule_id": "SOD_01",
      "role_a": "ROLE_TRADER",
      "role_b": "TRADE_APPROVER",
      "enforcement_action": "BLOCK_AND_REVOKE"
    }
  ],
  "unused_privileges_detected": 4
}

```

## 6. Edge Cases & Exception Handling

* **Daemon Failure Safeguard:** If the auto-revoke daemon detects $>20$ unauthorized role revocations in a single execution loop, it triggers a emergency pause switch and alerts human administrators to prevent runaway revocations.

* **Exempt Batch Pipeline Roles:** Automated ETL accounts registered as quarterly batch processors are marked as exempt from the 90-day least-privilege inactivity optimizer.
