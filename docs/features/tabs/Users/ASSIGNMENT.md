# Specification: Role & SoD Assignment Tab (User Management)

## 1. Executive Overview & Management Pain Points

Assigning roles and permissions to database users creates significant governance and fraud risks:

* **Segregation of Duties (SoD) Conflicts:** Users accumulating incompatible roles (e.g., holding both `TRADER` and `TRADE_APPROVER` or `INVOICE_PREPARER` and `INVOICE_APPROVER`), enabling unauthorized transactions.
* **Privilege Creep:** Employees changing departments or projects retain legacy roles, leading to bloated access privileges over time.
* **Lack of Time-Bound Access:** Contractor or project roles granted permanently without mandatory auto-expiration dates.
* **Inherited / Indirect Conflict Blindness:** SoD violations occurring implicitly through deep role-inheritance trees rather than direct role grants.

This specification details the **Role & SoD Assignment Tab**, offering automated SoD conflict pre-screening, time-bound role assignment, inheritance graph inspection, and exception workflow management.

---

## 2. Tab Architecture & UI Layout

The Role & SoD Assignment Tab consists of 4 primary operational modules:

1. **User Role Inventory & Assignment Matrix**: Current role assignments and inheritance hierarchy.
2. **Real-Time SoD Conflict Pre-Screener**: Instant evaluation of proposed role grants against corporate SoD rules.
3. **Time-Bound Expiration & Contractor Configurator**: Setting mandatory end-dates for temporary access.
4. **Break-Glass SoD Exception Workbench**: Dual-approval interface for legitimate business overrides.

```text
+---------------------------------------------------------------------------------------------------+
| [User Provisioning] [Role & SoD Assignment] [User Offboarding] [Credentials & Tokens] [Partner Access] |
+---------------------------------------------------------------------------------------------------+
| ROLE ASSIGNMENT & SOD PRE-SCREENER                                                                |
| Target User: [ JOHN_TRADER (Finance Dept) v ]   Active Assigned Roles: 2   SoD Status: [ PASS ✓ ] |
+---------------------------------------------------------------------------------------------------+
| PROPOSED ROLE ASSIGNMENT                                                                          |
| Select New Role to Grant: [ ROLE_TRADE_APPROVER v ]                                               |
|                                                                                                   |
| ⛔ SOD CONFLICT DETECTED!                                                                         |
| Conflict Rule : `FIN_SOD_01` (Critical Severity)                                                  |
| Violation     : User already holds `ROLE_TRADER`. Cannot hold `ROLE_TRADE_APPROVER`.             |
| Risk Impact   : User can execute and approve their own financial trades.                          |
|                                                                                                   |
| Access Expiration: [x] Set Temporary Access End Date: [ 2026-11-04 ] (90 Days)                    |
+---------------------------------------------------------------------------------------------------+
| ACTION WORKBENCH                                                                                  |
| Options:                                                                                          |
| [ ] Request SoD Exception (Requires CFO & Compliance Dual Approval)                             |
| [ ] Assign Non-Conflicting Alternative Role (`ROLE_TRADE_VIEWER`)                                 |
|                                                                                                   |
| [ SUBMIT FOR SOD APPROVAL ] [ CANCEL ASSIGNMENT ]                                                 |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Pre-Assignment SoD Conflict Enforcement & SCIM Interception

* Intercepts all role assignment requests from UI and incoming SCIM group updates (`PATCH /v2/Groups/{id}`).
* Evaluates both **Direct Grants** (`GRANT ROLE A TO USER`) and **Indirect Inheritance** (`GRANT ROLE A TO ROLE B TO USER`).
* **SCIM Error Format Mapping:** If a group assignment coming from Okta/Azure AD violates an SoD rule, the API rejects the request synchronously with an HTTP 409 error:
```json
{
  "schemas": ["urn:ietf:params:scim:api:messages:2.0:Error"],
  "detail": "SoD Violation: User holds ROLE_TRADER and cannot be assigned ROLE_TRADE_APPROVER.",
  "status": "409",
  "scimType": "invalidValue"
}

```



### 3.2 Time-Bound Role Expirations & SCIM Reconciliation

* Supports assigning roles with mandatory auto-expiration dates (e.g., 30/60/90 days for contractors or project auditors).
* Automatically executes `REVOKE ROLE` DDL when the expiration timestamp is reached.
* Notifies the IdP via SCIM outbound API (`PATCH /v2/Groups/{id}`) when a time-bound role expires to keep identity state synchronized and avoid drift.

### 3.3 Break-Glass Exception Workflow

* Provides a formal exception request process for high-severity or medium-severity conflicts.
* Requires dual-sign-off (e.g., Department Head + Compliance Officer) and mandatory justification before executing the grant DDL.

---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native | Databricks Unity Catalog | PostgreSQL / Redshift |
| --- | --- | --- | --- |
| **Role Grant** | `GRANT ROLE <role> TO USER <usr>` | Unity Catalog Group / Principal Grant | `GRANT <group_role> TO <usr>` |
| **Role Revoke** | `REVOKE ROLE <role> FROM USER <usr>` | Unity Catalog Group Revoke | `REVOKE <group_role> FROM <usr>` |
| **Inheritance Check** | Recursive `SHOW GRANTS` tree | Account Group Inheritance | `pg_has_role()` recursive query |

---

## 5. REST API & Data Schema

```json
{
  "username": "JOHN_TRADER",
  "proposed_role": "ROLE_TRADE_APPROVER",
  "sod_check": {
    "is_compliant": false,
    "severity": "CRITICAL",
    "conflict_rule_id": "FIN_SOD_01",
    "conflicting_assigned_role": "ROLE_TRADER"
  },
  "expiration_date": "2026-11-04T00:00:00Z",
  "exception_requested": true
}

```

---

## 6. Edge Cases & Exception Handling

* **Circular Role Dependencies:** Detects circular role hierarchy loops (e.g., `Role A -> Role B -> Role A`) and blocks assignment until the loop is resolved.
* **SCIM Re-Grant Loop Prevention:** If InterLock revokes a role due to SoD policy and the IdP attempts to re-grant it during a sync cycle, the request is permanently blocked until an exception ticket is approved in the workbench.
