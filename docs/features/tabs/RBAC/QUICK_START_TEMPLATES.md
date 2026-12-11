Here is the fully complete, updated version of `QUICK_START_TEMPLATES.md` incorporating all the technical requirements, discovery queries, execution modes, and guardrails:

```markdown
# Specification: Quick Start Templates & Migration Tab (RBAC Orchestration)

## 1. Executive Overview & Management Pain Points

Setting up or standardizing enterprise RBAC creates major friction:
* **Greenfield vs Greenfield Fallacy:** Most deployment tools assume a clean database, but enterprise environments contain legacy roles, overlapping permissions, and active production pipelines[cite: 51, 52, 53].
* **Destructive Deployment Risks:** Applying standard role templates (e.g., Medallion Architecture or HIPAA compliance) onto active environments can overwrite or drop active roles[cite: 51, 52, 53].
* **Lack of Staged Migration:** Inability to execute a phased takeover of ad-hoc RBAC configurations leads to migration delays or broken access[cite: 52, 53].

This specification details the **Quick Start Templates & Migration Tab**, offering state-aware conflict resolution (Merge & Append, Takeover & Align, Clean Slate, Dry-Run / Audit), pre-flight delta preview, and automatic routing to the Migration Studio[cite: 51, 52, 53].

---

## 2. Tab Architecture & UI Layout

The Quick Start Templates & Migration Tab consists of 4 primary operational zones:
1. **Compliance Blueprint Cards**: Selection gallery for pre-built role architectures (Medallion, HIPAA, Finance SoD)[cite: 47, 52, 53].
2. **Pre-Flight Conflict Gate & Pre-Screener**: Scanner evaluating target environment for role name collisions and privilege hierarchies[cite: 52, 53].
3. **State-Aware Resolution Mode Selector**: User decision gate choosing Merge & Append, Takeover & Align, Clean Slate, or Dry-Run / Audit[cite: 52, 53].
4. **Impact Analysis Visualizer & Execution Workbench**: Delta visualizer highlighting additions, updates, and deletions before running transactional DDL[cite: 52, 53].

```text
+---------------------------------------------------------------------------------------------------+
| [Account Roles] [Quick Start Templates] [Database Roles] [Lifecycle] [Mutation] [Drift] [Guardrails]|
+---------------------------------------------------------------------------------------------------+
| RBAC TEMPLATE SELECTION & MIGRATION HUB                                                            |
| Select Template: [ 🟢 Medallion Lakehouse (RAW -> INT -> PROD) v ]                                 |
+---------------------------------------------------------------------------------------------------+
| PRE-FLIGHT CONFLICT ANALYSIS                                                                      |
| Target Account Status: 12 Overlapping Roles Detected!                                            |
|                                                                                                   |
| Conflict Strategy Selection:                                                                      |
| (•) Merge & Append (Safe)   : Preserves existing grants; appends missing template roles.          |
| ( ) Takeover & Align      : Overwrites role hierarchy to strictly match template.                 |
| ( ) Clean Slate (Destructive): Drops custom roles and rebuilds structure from scratch.             |
| ( ) Dry-Run / Audit       : Generates read-only simulation delta plan without making changes.     |
+---------------------------------------------------------------------------------------------------+
| IMPACT ANALYSIS VISUALIZER                                                                        |
|  🟢 TO CREATE: `ROLE_RAW_READER`, `ROLE_INT_WRITER`, `ROLE_PROD_OWNER`                            |
|  🟡 TO MODIFY: Hierarchy link `DATA_ENGINEER` -> `ROLE_INT_WRITER`                               |
|  🔴 TO DROP  : None (Merge Mode Active)                                                           |
|                                                                                                   |
| [ DEPLOY TEMPLATE NOW ] [ STAGE MIGRATION PLAN ] [ EXPORT DDL SCRIPT ]                            |
+---------------------------------------------------------------------------------------------------+

```

## 3. Core Features & Functional Requirements

### 3.1 Compliance Blueprint Library

* **Medallion Lakehouse:** Enforces `RAW_READER -> INT_WRITER -> PROD_OWNER` hierarchy.

* **Healthcare HIPAA:** Isolates PHI data with mandatory business owner logging and auditor review schedules.

* **Finance SoD:** Implements Segregation of Duties rules separating trading roles from approval roles.

### 3.2 State-Aware Conflict Resolution Engine

* **Merge & Append (Default):** Leaves pre-existing roles intact; adds missing template roles and relationships.

* **Takeover & Align:** Preserves role entities but modifies hierarchy and grant links to match the standard.

* **Clean Slate (Destructive):** Wipes custom roles and recreates structure from scratch (requires multi-party approval, MFA, and double-key confirmation typing `CONFIRM DESTRUCTIVE OVERWRITE`).

* **Dry-Run / Audit:** Generates a read-only delta simulation plan without modifying live target database objects.

### 3.3 Large-Scale Migration Auto-Routing

* Scans account for existing unmanaged roles; if $>50$ non-standard roles are detected, prompts the user to route through the **Migration Studio** for phased execution.

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native | Databricks Unity Catalog | PostgreSQL / Redshift |
| --- | --- | --- | --- |
| **Role Provisioning** | Batch `CREATE ROLE` DDL

 | Unity Catalog Account Groups API

 | Batch `CREATE ROLE` statements

 |
| **Grant Inheritance** | `GRANT ROLE A TO ROLE B`<br> | Nested Group Attachments

 | `GRANT role_a TO role_b`<br> |
| **Conflict Discovery** | `SHOW ROLES LIKE '...';`<br>

<br>`SHOW GRANTS OF ROLE <role>;`<br>

<br>`SHOW GRANTS TO ROLE <role>;`<br> | `GET /api/2.0/account/scim/v2/Groups`<br> | `SELECT rolname FROM pg_roles`<br> |


## 5. REST API & Data Schema

```json
{
  "template_id": "medallion_lakehouse",
  "resolution_strategy": "MERGE_AND_APPEND",
  "overlapping_roles_found": ["DATA_ENGINEER", "ANALYST"],
  "actions_summary": {
    "roles_to_create": 3,
    "hierarchies_to_modify": 2,
    "roles_to_drop": 0
  },
  "is_migration_redirect_recommended": false
}

```

## 6. Edge Cases & Exception Handling

* **Protected System Role Lock:** System-defined roles (`ACCOUNTADMIN`, `SECURITYADMIN`, `USERADMIN`, `SYSADMIN`, `PUBLIC`) are strictly locked from being modified or dropped during Clean Slate execution.

* **Double-Key Confirmation Safeguard:** Destructive resolution modes (Clean Slate) require the user to complete MFA authentication and manually type the confirmation string `CONFIRM DESTRUCTIVE OVERWRITE` before processing.

* **Transaction Rollback:** Template executions run inside a transactional execution pipeline; any DDL failure triggers an immediate rollback to prevent partial configuration states.
