# Specification: Role Mutation Studio Tab (RBAC Orchestration)

## 1. Executive Overview & Management Pain Points

Modifying existing roles, updating parent hierarchies, or altering permissions in active database environments causes operational risks:
* **Permission Lag & Outages:** Revoking permissions in piecemeal steps leading to temporary service outages for dependent data applications[cite: 47, 49].
* **Unintended Over-Privileging:** Granting elevated privileges without a clear delta view comparing original vs proposed permissions[cite: 47, 49, 51].
* **Unapproved High-Risk Changes:** Modifying sensitive roles without required administrative reviews or sign-offs[cite: 49].

This specification details the **Role Mutation Studio Tab**, providing a visual privilege re-shaper, atomic delta script generation, dry-run previews, and Four-Eyes approval handshakes[cite: 47, 49, 51].

---

## 2. Tab Architecture & UI Layout

The Role Mutation Studio Tab consists of 4 primary operational zones:
1. **Target Role Selector & Inspection Panel**: Search and select target roles to modify parent hierarchies or business metadata[cite: 47, 49].
2. **Visual Privilege Re-Shaper Grid**: Interactive tree browser mapping objects (Databases, Schemas, Tables) to permission toggles[cite: 49].
3. **Staged Delta Viewer**: Side-by-side comparison showing current grants vs staged additions ($\oplus$) and deletions ($\ominus$)[cite: 49].
4. **Four-Eyes Approval & Execution Workbench**: Dual-authorization staging interface for high-risk modifications[cite: 49].

```text
+---------------------------------------------------------------------------------------------------+
| [Account Roles] [Quick Start Templates] [Database Roles] [Lifecycle] [Mutation] [Drift] [Guardrails]|
+---------------------------------------------------------------------------------------------------+
| ROLE MUTATION STUDIO                                                                              |
| Target Role to Modify: [ DATA_ENGINEER v ]   Role Scope: ACCOUNT_ROLE   Status: ACTIVE             |
+---------------------------------------------------------------------------------------------------+
| VISUAL PRIVILEGE RE-SHAPER                                                                        |
| Select Object               | USAGE | SELECT | INSERT | UPDATE | OWNERSHIP | Action             |
| ----------------------------+-------+--------+--------+--------+-----------+------------------- |
| `SALES_DB.PUBLIC` (Schema)  |  [x]  |  [x]   |  [ ]   |  [ ]   |    [ ]    | [ No Change     ]  |
| `SALES_DB.RAW` (Schema)     |  [x]  |  [x]   |  [x]   |  [x]   |    [ ]    | [ ⊕ Add Permission] |
| `ANALYTICS_DB.STAGING` (Sch)|  [ ]  |  [ ]   |  [ ]   |  [ ]   |    [ ]    | [ ⊖ Revoke Grants ]|
+---------------------------------------------------------------------------------------------------+
| STAGED DELTA SCRIPT PREVIEW                                                                       |
| ⊕ GRANT INSERT, UPDATE ON SCHEMA SALES_DB.RAW TO ROLE DATA_ENGINEER;                             |
| ⊖ REVOKE USAGE, SELECT ON SCHEMA ANALYTICS_DB.STAGING FROM ROLE DATA_ENGINEER;                    |
|                                                                                                   |
| Risk Rating: HIGH (Requires Dual Approval)                                                        |
| [ SUBMIT FOR FOUR-EYES APPROVAL ] [ SAVE DRAFT ] [ CANCEL ]                                       |
+---------------------------------------------------------------------------------------------------+

```

## 3. Core Features & Functional Requirements

### 3.1 Visual Privilege Re-Shaper

* Interactive tree browser displaying databases, schemas, tables, and virtual warehouses.

* Toggle privileges (`USAGE`, `SELECT`, `INSERT`, `UPDATE`, `OWNERSHIP`) with immediate visual delta calculation.

### 3.2 Atomic Delta Execution Engine

* Computes real-time diffs between current and target states.

* Generates transactional SQL scripts combining `GRANT` and `REVOKE` statements to eliminate permission lag during updates.

### 3.3 Four-Eyes Approval Handshake (Dual-Authorization)

* Role modifications affecting sensitive objects or high-tier roles (`OWNER`, `ACCOUNTADMIN`) enter a `PENDING_APPROVAL` queue.

* Requires a secondary authorized administrator to review and sign off before executing DDL.

---

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native | Databricks Unity Catalog | PostgreSQL / Redshift |
| --- | --- | --- | --- |
| **Grant Modification** | `GRANT <priv> ON <obj> TO ROLE` | `GRANT <priv> ON <obj> TO <principal>` | `GRANT <priv> ON <obj> TO <role>` |
| **Revoke Modification** | `REVOKE <priv> ON <obj> FROM ROLE` | `REVOKE <priv> ON <obj> FROM <principal>` | `REVOKE <priv> ON <obj> FROM <role>` |
| **Owner Shift** | `GRANT OWNERSHIP ON <obj> TO ROLE` | `ALTER <obj> OWNER TO <principal>` | `ALTER <obj> OWNER TO <role>` |

---

## 5. REST API & Data Schema

```json
{
  "target_role": "DATA_ENGINEER",
  "staged_changes": {
    "grants_to_add": [
      {"object": "SALES_DB.RAW", "object_type": "SCHEMA", "privilege": "INSERT"}
    ],
    "grants_to_revoke": [
      {"object": "ANALYTICS_DB.STAGING", "object_type": "SCHEMA", "privilege": "USAGE"}
    ]
  },
  "requires_four_eyes_approval": true,
  "approval_status": "PENDING_SECONDARY_SIGN_OFF"
}

```

---

## 6. Edge Cases & Exception Handling

* **Self-Approval Prevention:** The system blocks the initiating administrator from approving their own staged mutation requests.

* **Concurrent Mutation Lock:** If a role is currently in `PENDING_APPROVAL` status, further mutation requests for that role are locked until the pending review is completed or rejected.
