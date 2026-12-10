# Specification: User Offboarding & Deprecation Tab (User Management)

## 1. Executive Overview & Management Pain Points

Offboarding departing employees, terminated contractors, or decommissioned service accounts is a major area of database security failure:

* **Partial Offboarding & IdP Mismatches:** Identity Providers (Okta/Azure AD) deactivate SSO access, but direct database user accounts, local passwords, or OAuth refresh tokens remain active.
* **Orphaned Database Objects:** Terminated users who owned schemas, tables, virtual warehouses, or tasks leave orphaned dependencies that fail or block cleanup DDLs.
* **Abrupt Pipeline Breakage:** Immediately dropping a service account or user who owns active background tasks or Snowpipes breaks production data pipelines.
* **Lack of Audit Offboarding Proof:** Inability to produce auditor-ready evidence showing exact timestamps of user disablement, role revocation, and key termination.

This specification details the **User Offboarding Tab**, providing a 3-stage offboarding lifecycle (Soft-Lock -> Object Reassignment -> Hard Purge), ownership transfer tools, and 1-click evidence generation.

---

## 2. Tab Architecture & UI Layout

The User Offboarding Tab features 4 operational sub-panels:

1. **Offboarding Queue & IdP Deactivation Monitor**: Stream of users disabled in IdP requiring database cleanup.
2. **Object Ownership & Dependency Transfer Inspector**: Catalog of tables, views, tasks, and warehouses owned by the user.
3. **Multi-Stage Offboarding Execution Workbench**: Controls for Soft-Locking, Role Revocation, and Dropping identities.
4. **Offboarding Audit Certificate Generator**: Export portal for compliance documentation.

```text
+---------------------------------------------------------------------------------------------------+
| [User Provisioning] [Role & SoD Assignment] [User Offboarding] [Credentials & Tokens] [Partner Access] |
+---------------------------------------------------------------------------------------------------+
| OFFBOARDING QUEUE & IDP SYNC                                                                      |
| Target User: [ MARK_CONTRACTOR (Offboarded in Okta 2 days ago) v ]   Status: [ SOFT-LOCKED ⚠ ]     |
+---------------------------------------------------------------------------------------------------+
| OBJECT DEPENDENCY & OWNERSHIP TRANSFER                                                            |
| Owned Database Objects Detected: 3                                                                |
| Object Name               | Object Type | Target New Owner Role / User  | Reassignment Status  |
| --------------------------+-------------+-------------------------------+--------------------- |
| DEV_DB.PUBLIC.STAGE_TABLE | Table       | `ROLE_DATA_ENGINEER`          | PENDING              |
| TASK_NIGHTLY_SYNC         | Task        | `SERVICE_ETL_PIPELINE`        | PENDING              |
+---------------------------------------------------------------------------------------------------+
| STAGED OFFBOARDING EXECUTION WORKBENCH                                                            |
| Step 1: Soft-Lock User (`ALTER USER ... SET DISABLED = TRUE`)           [ COMPLETED ✓ ]           |
| Step 2: Revoke All Granted Roles (`REVOKE ROLE ... FROM USER ...`)      [ EXECUTE NOW ]           |
| Step 3: Reassign Owned Objects (`GRANT OWNERSHIP ON ... TO ROLE ...`)   [ EXECUTE NOW ]           |
| Step 4: Drop Identity (`DROP USER MARK_CONTRACTOR`)                      [ LOCKED (Grace Period) ] |
|                                                                                                   |
| [ EXECUTE FULL REMEDIATION PIPELINE ] [ EXPORT OFFBOARDING CERTIFICATE ]                          |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 3-Stage Offboarding Lifecycle (SCIM Integrated)

To ensure zero operational breakage, offboarding follows a staged process mapped to SCIM events:

1. **Stage 1 (Soft-Lock / Immediate Disable):**
* Triggered automatically when SCIM sends `PATCH /v2/Users/{id}` with `"active": false`.
* Executes `ALTER USER <usr> SET DISABLED = TRUE` and immediately aborts active sessions via `SYSTEM$ABORT_SESSION`.
* Returns standard `200 OK` with `"active": false` to SCIM.


2. **Stage 2 (Ownership Reassignment & Role Revocation):**
* Scans database metadata and reassigns owned database objects (tasks, tables, pipes) to a designated team role.
* Revokes assigned user roles and removes API/RSA keys.


3. **Stage 3 (Hard Purge & Deferred SCIM Deletion):**
* Intercepts SCIM `DELETE /v2/Users/{id}` requests and defers physical execution until Stage 2 completes and a 30-day grace period expires.
* Drops the database user object safely without cascading task failures.



### 3.2 Automated Dependency Resolution

* Scans database metadata to identify objects owned by the target user and generates DDL to transfer ownership (`GRANT OWNERSHIP ON ... TO ROLE <target_role>`) before attempting `DROP USER`.

### 3.3 Instant Session Termination & Key Revocation

* Immediately revokes active Personal Access Tokens (PATs), invalidates OAuth refresh tokens, and aborts running queries executed by the target user.

---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native | Databricks Unity Catalog | PostgreSQL / Redshift |
| --- | --- | --- | --- |
| **Disable User** | `ALTER USER <usr> SET DISABLED = TRUE` | Databricks SCIM Deactivate API | `ALTER ROLE <usr> NOLOGIN` |
| **Abort Sessions** | `SELECT SYSTEM$ABORT_SESSION(<id>)` | Cancel Active Workspace Jobs | `SELECT pg_terminate_backend(pid)` |
| **Reassign Ownership** | `GRANT OWNERSHIP ON ... TO ROLE ...` | `ALTER <object> OWNER TO <principal>` | `REASSIGN OWNED BY <usr> TO <role>` |

---

## 5. REST API & Data Schema

```json
{
  "username": "MARK_CONTRACTOR",
  "offboarding_stage": "SOFT_LOCKED",
  "scim_deactivation_received": true,
  "idp_deactivation_timestamp": "2026-08-02T10:00:00Z",
  "owned_objects_count": 2,
  "reassignment_target_role": "ROLE_DATA_ENGINEER",
  "grace_period_expiration": "2026-09-02T00:00:00Z"
}

```

---

## 6. Edge Cases & Exception Handling

* **Offboarding Shared Service Accounts:** If a service account marked for offboarding is actively used by multiple tools, InterLock blocks hard deletion and triggers an application owner alert.
* **SCIM Hard Delete Guardrail:** If an IdP sends an immediate `DELETE` request, InterLock acknowledges receipt to the IdP while holding the database entity in Stage 2 until dependency reassignment completes.
