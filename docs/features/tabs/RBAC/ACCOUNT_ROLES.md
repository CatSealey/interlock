# Specification: Account Roles Tab (RBAC Orchestration)

## 1. Executive Overview & Management Pain Points

Managing account-level functional roles across enterprise data platforms creates severe governance and operational risks:
* **Circular Role Inheritance Loops:** Complex inheritance trees accidentally creating loops (e.g., `Role A -> Role B -> Role A`), causing recursive evaluation deadlocks or unexpected privilege escalation[cite: 18].
* **Role Explosion & Orphaned Nodes:** Proliferation of account roles where administrators create ad-hoc roles without parent links, leaving unmonitored "shadow" account roles[cite: 18].
* **Lack of Visual Ancestry Lineage:** Inability to inspect the full upstream/downstream impact before modifying a parent role's grants or inheritance[cite: 18].
* **Cross-Engine Hierarchy Mismatches:** Differences in how engines handle account-level role inheritance (e.g., Snowflake `GRANT ROLE A TO ROLE B` vs Databricks Unity Catalog nested groups)[cite: 18].

This specification details the **Account Roles Tab**, functioning as the **Primary Control Plane** for the entire system via an interactive Directed Acyclic Graph (DAG) Command Center, context-aware inspection drawers, and real-time circular dependency checks[cite: 18, 19].

---

## 2. Tab Architecture & UI Layout

The Account Roles Tab consists of 4 primary operational zones:
1. **Interactive Hierarchy DAG Visualizer**: Canvas displaying account role inheritance trees with interactive nodes and multi-mode overlays[cite: 18, 19].
2. **Contextual Action Inspector (Drawer)**: Slide-out drawer triggered by selecting a role node to inspect grants, clone structures, archive roles, or navigate seamlessly across tabs[cite: 18, 19].
3. **Filter & Search Toolbar**: Controls for Ancestry Isolation, Search by Object Access, and Overlay Toggles (Drift, Activity, Temporary Grants)[cite: 18, 19].
4. **Role Provisioning & Hierarchy Mutation Workbench**: Fast controls to insert child/sibling roles, re-parent roles, or clone existing role structures[cite: 18, 19].

```text
+---------------------------------------------------------------------------------------------------+
| [Account Roles] [Quick Start Templates] [Database Roles] [Lifecycle] [Mutation] [Drift] [Guardrails]|
+---------------------------------------------------------------------------------------------------+
| COMMAND CENTER: ACCOUNT ROLE HIERARCHY                                                             |
| Search Role/Object: [ PROD_DB.RAW_SCH  ] Overlay: [ Drift (🔴/🟢) v ] [ Lineage Focus ] [ Reset ] |
+---------------------------------------------------------------------------------------------------+
| HIERARCHY CANVAS                                                                                  |
|                                                                                                   |
|    [ ACCOUNTADMIN ] (System Locked)                                                               |
|           │                                                                                       |
|    [ DATA_PLATFORM_OWNER ] ──(🟢 Compliant)                                                        |
|           ├──► [ DATA_ENGINEER ] ──(🔴 Drift Detected) ──► [ DB_SALES__WRITER ]                   |
|           └──► [ DATA_ANALYST ] ───(🟡 Expiring Grant) ──► [ DB_SALES__READER ]                   |
|                                                                                                   |
+---------------------------------------------------------------------------------------------------+
| CONTEXTUAL INSPECTION DRAWER (Selected Node: DATA_ENGINEER)                                       |
| Scope: ACCOUNT_ROLE | Status: 🔴 DRIFT DETECTED | Direct Users: 14 | Child Roles: 2                  |
| Upstream Ancestors  : `DATA_PLATFORM_OWNER`                                                        |
| Downstream Inherited: `DB_SALES__WRITER`, `DB_FINANCE__READER`                                     |
| Actions:                                                                                          |
| [ 🔧 Edit Grants ] [ 👤 Assign Users ] [ ➕ Add Child/Sibling ] [ 📋 Clone ] [ 📦 Deprecate/Archive ]|
+---------------------------------------------------------------------------------------------------+

```

## 3. Core Features & Functional Requirements

### 3.1 Interactive DAG Hierarchy & Multi-Overlay Engine

* **DAG Renderer:** Renders role hierarchy dynamically as a Directed Acyclic Graph (DAG).

* **Drift Overlay:** Highlights compliant nodes in 🟢 **Green**, non-compliant/drifted nodes in 🔴 **Red**, and pending approval states in 🟡 **Yellow**.

* **Activity Heatmap:** Shades nodes based on query execution history ($0$ executions over 90 days = gray/stale; high frequency = deep blue).

* **Temporary Grants Overlay:** Highlights roles assigned with pending time-bound expiration dates in 🟡 **Yellow**.

### 3.2 Contextual Navigation & In-Context Action Drawer

Selecting any role node opens the contextual drawer, facilitating targeted cross-tab shortcuts:

| Selected Node Action | Target Destination | Workflow Behavior |
| --- | --- | --- |
| **Modify Grants** | 🔧 **Role Mutation Studio** (Tab 5) | Pre-selects the chosen role in the mutation workbench.

 |
| **Assign Users** | 👤 **User Management Page** (External) | Deep-links to User-Role Assignment with role pre-filled.

 |
| **Add Child / Sibling** | 🚀 **Lifecycle Provisioning** (Tab 4) | Pre-configures parent/sibling relationships in creation wizard.

 |
| **Clone Role Structure** | 🚀 **Lifecycle Provisioning** (Tab 4) | Copies role grants into a draft template for new role creation.

 |
| **Reconcile Drift** | 📊 **Reconciliation & Drift** (Tab 6) | Focuses drift analysis strictly on selected role metadata.

 |
| **Deprecate / Archive** | 🚀 **Lifecycle Provisioning** (Tab 4) | Initiates offboarding and revocation lifecycle workflow.

 |

### 3.3 Search & Structural Lineage Isolation

* **Ancestry & Descendant Isolation:** Entering a role name isolates its complete direct lineage (parents and children), filtering out unrelated branches.

* **Search by Object Access:** Enter a specific platform object (e.g., `PROD_DB.RAW_SCH`) to highlight every role node in the tree holding direct or inherited permissions to that object.

## 4. Multi-Database Abstraction Layer

| Governance Feature | Snowflake Native | Databricks Unity Catalog | PostgreSQL / Redshift |
| --- | --- | --- | --- |
| **Role Creation** | `CREATE ROLE <role_name>`<br> | Account Groups API / UC Roles

 | `CREATE ROLE <role_name> NOLOGIN`<br> |
| **Role Hierarchy** | `GRANT ROLE <child> TO ROLE <parent>`<br> | Nested Group Membership

 | `GRANT <child_role> TO <parent_role>`<br> |
| **Hierarchy Query** | Recursive `SHOW GRANTS` tree

 | Group Member Graph API

 | `pg_has_role()` recursive CTE

 |

## 5. REST API & Data Schema

```json
{
  "role_name": "DATA_ENGINEER",
  "role_type": "ACCOUNT_ROLE",
  "parent_roles": ["DATA_PLATFORM_OWNER"],
  "child_roles": ["DB_SALES__WRITER", "DB_FINANCE__READER"],
  "compliance_status": "DRIFT_DETECTED",
  "has_expiring_grants": false,
  "active_users_count": 14,
  "last_query_execution": "2026-08-07T12:30:00Z"
}

```

## 6. Edge Cases & Exception Handling

* **Circular Hierarchy Prevention:** Pre-evaluates full ancestry paths prior to staging DDL execution to intercept and block circular loop attempts (e.g., `A -> B -> A`).

* **Unsaved State Protection:** Prompts a confirmation modal if navigating via drawer shortcuts while unsaved changes exist in current tab forms.

* **Cross-Page Routing Protocol:** Uses URL query parameters and state keys to ensure seamless transition when linking to external pages.

* **Render Scaling:** For environments with $>500$ roles, the DAG canvas automatically collapses branches deeper than 2 levels by default to ensure optimal rendering performance.
