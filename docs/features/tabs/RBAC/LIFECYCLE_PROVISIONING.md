# Specification: Lifecycle Provisioning & User Offboarding Tab (RBAC Orchestration)

## 1. Executive Overview & Management Pain Points

Unmanaged role creation and offboarding procedures create security vulnerabilities and compliance failures:
* **Arbitrary Role Sprawl:** Users creating roles with unstandardized names, missing business descriptions, or no clear ownership[cite: 47, 49].
* **Orphaned Ex-Employee Access:** Terminated users or contractors retaining indirect access via lingering role assignments[cite: 47, 49].
* **Unmonitored Exception Roles:** Business-critical exception roles granted without review timelines or assigned business owners[cite: 47, 48, 49].

This specification details the **Lifecycle Provisioning & User Offboarding Tab**, providing rule-bound role creation, bespoke role tracking, temporary JIT access management, and atomic offboarding[cite: 47, 49].

---

## 2. Tab Architecture & UI Layout

The Lifecycle Provisioning & User Offboarding Tab consists of 4 primary operational zones:
1. **Rule-Bound Role Creation Wizard**: Interface enforcing role naming rules, scope selection, and parent assignments[cite: 47, 49].
2. **Bespoke Exception Role Registry**: Panel tracking custom business roles with assigned owners and mandatory recertification dates[cite: 47, 48, 49].
3. **Just-In-Time (JIT) Escalation Portal**: Access request module with automatic countdown timers[cite: 49].
4. **Atomic User Offboarding Workbench**: Single-click remediation engine revoking access, cancelling sessions, and logging audit evidence[cite: 47, 49].

```text
+---------------------------------------------------------------------------------------------------+
| [Account Roles] [Quick Start Templates] [Database Roles] [Lifecycle] [Mutation] [Drift] [Guardrails]|
+---------------------------------------------------------------------------------------------------+
| ROLE LIFECYCLE & PROVISIONING WORKBENCH                                                           |
| Action Mode: [ 🚀 Create New Role v ]  Target Scope: [ ACCOUNT_ROLE v ]                            |
+---------------------------------------------------------------------------------------------------+
| ROLE CREATION FORM                                                                                |
| Naming Rule Enforcer: `[PREFIX]__[FUNCTION/DATABASE]__[SUFFIX]`                                   |
| Generated Role Name : `ACC__FINANCE__DATA_ANALYST`                                                |
| Business Owner Email: `finance_lead@company.com`                                                  |
| Parent Role         : `ACC__FINANCE__LEAD`                                                        |
|                                                                                                   |
| [x] Mark as Bespoke Exception Role (Requires Business Justification & Review Schedule)[cite: 47, 49]       |
| Business Justification : Legacy quarterly audit script access                                     |
| Mandatory Review Cycle : [ 90 Days (2026-11-05) v ]                                               |
|                                                                                                   |
| [ STAGE ROLE CREATION ] [ GENERATE DDL ]                                                          |
+---------------------------------------------------------------------------------------------------+
| ATOMIC USER OFFBOARDING WORKBENCH                                                                 |
| Target Offboarding User: [ MARK_CONTRACTOR (Inactive in IdP) v ]                                 |
| Assigned Roles Detected: 3 (`ACC__FINANCE__DATA_ANALYST`, `DB_SALES__USE`, `ROLE_AUDITOR`)        |
|                                                                                                   |
| [ EXECUTE ATOMIC DE-PROVISIONING NOW ] [ SCHEDULE DEFERRED OFFBOARDING ]                         |
+---------------------------------------------------------------------------------------------------+

```

## 3. Core Features & Functional Requirements

### 3.1 Naming Rule Enforcer & Bespoke Lifecycle

* Enforces role naming patterns (`PREFIX__SCOPE__ROLE__SUFFIX`).

* Marking `IS_BESPOKE = TRUE` requires an assigned business owner email, business rationale, and review frequency ($30/90/365$ days) for recertification.

### 3.2 JIT Elevation & Automated Expiration

* Provision temporary access windows (e.g., 2 hours of `PROD_PATCH` access) backed by an automated background revocation scheduler.

### 3.3 Atomic User Offboarding Pipeline

* Select a user to compute all direct and indirect role assignments.

* **Immediate Revoke:** Executes atomic transactions revoking all account roles, dropping direct grants, and terminating active database sessions.

---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native | Databricks Unity Catalog | PostgreSQL / Redshift |
| --- | --- | --- | --- |
| **Role Creation** | `CREATE ROLE <name>`<br> | Unity Catalog Group Creation

 | `CREATE ROLE <name>`<br> |
| **Session Termination** | `SYSTEM$ABORT_SESSION(<id>)` | Cancel Active Workspace Jobs | `pg_terminate_backend(pid)` |
| **Role Revocation** | `REVOKE ROLE <role> FROM USER <usr>` | Remove User from UC Group | `REVOKE <role> FROM <usr>` |

---

## 5. REST API & Data Schema

```json
{
  "role_name": "ACC__FINANCE__DATA_ANALYST",
  "is_bespoke": true,
  "business_owner": "finance_lead@company.com",
  "review_frequency_days": 90,
  "next_review_date": "2026-11-05T00:00:00Z",
  "parent_role": "ACC__FINANCE__LEAD"
}

```

## 6. Edge Cases & Exception Handling

* **Expired JIT Revocation Failures:** If target database engine connectivity is lost during an automated JIT expiration window, the scheduler retries every 60 seconds and triggers a high-severity security alert.

* **Bespoke Owner Offboarding:** If a bespoke role's assigned business owner is offboarded, the role is flagged and escalated to the department manager for ownership re-assignment.
