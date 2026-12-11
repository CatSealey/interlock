# Role Register & Hierarchy Management Tab

## 1. Overview & Business Value
The **Role Register** tab provides an interactive visual topology and central registry of all account roles, database roles, functional roles, and object privilege inheritance structures. It resolves the complexity of role explosion, circular inheritance lockouts, and unmanaged shadow roles across database environments.

---

## 2. Management Difficulties Addressed
* **Circular Role Inheritance Loops:** Inadvertent grants (e.g., `Role A -> Role B -> Role C -> Role A`) causing recursive evaluation locks and security vulnerabilities.
* **Role Explosion:** Uncontrolled proliferation of single-purpose roles created ad-hoc by database administrators.
* **Opaque Inheritance Trees:** Inability to visualize inherited permissions leading to accidental grant of administrative privileges to operational accounts.
* **Orphan Roles:** Roles created for temporary projects or departed employees remaining active without documented ownership.

---

## 3. Core Governance Features & Controls

### 3.1. Interactive DAG Visualizer
* **Directed Acyclic Graph (DAG) Topology:** Full visual rendering of role relationships from root administrative roles down to underlying schema object privileges.
* **Cycle Detection Engine:** Pre-flight algorithm preventing the creation of circular grant paths during drag-and-drop hierarchy adjustments.
* **Overlay Heatmap Toggles:**
  * *Drift Status Heatmap:* Color-codes nodes (Red = Rogue/Unmanaged Grants, Green = Aligned with Governance Baseline).
  * *Activity Frequency Heatmap:* Identifies dormant roles ($0$ queries executed by assigned members in $>90$ days).

### 3.2. Central Role Registry & Metadata Directory
* Comprehensive tabular registry tracking every role across connected database engines:
  * Role Name & Standardized Category (`FUNCTIONAL`, `ACCESS_DATABASE`, `ACCESS_SCHEMA`, `SYSTEM`).
  * Assigned Business Owner & Technical Contact.
  * Explicit Grants vs. Inherited Privilege Count.
  * Member User Count & Active Session Count.
  * Lifecycle State (`ACTIVE`, `DEPRECATED`, `PENDING_RETIREMENT`).

### 3.3. Rule-Bound Naming Convention Enforcer
* Validates role creation against organizational regex pattern standards:
  * *Account Roles:* `<ENV>__<DEPT>__<FUNCTION>__<LEVEL>` (e.g., `PROD__FINANCE__ANALYST__READ`).
  * *Database/Schema Roles:* `DB__<DB_NAME>__<LEVEL>` or `SC__<SCHEMA_NAME>__<LEVEL>`.
* Blocks creation of non-compliant role names via platform hooks or automated alert flags.

### 3.4. Role Retirement & Migration Studio
* Guided workflow to merge duplicate roles, reassign users, re-parent child objects, and safely execute `DROP ROLE` DDLs without operational downtime.

---

## 4. Role Hierarchy Structural Specification

```
[Account Role: PROD_FINANCE_ANALYST]
       │
       ├──> [Database Role: DB_FINANCE_READ]
       │           │
       │           └──> [Schema Role: SC_FINANCE_ANALYTICAL_READ]
       │                       │
       │                       └──> [Grants: USAGE ON SCHEMA, SELECT ON ALL TABLES]
       │
       └──> [Warehouse Role: WH_ANALYTICS_USAGE]
                   │
                   └──> [Grants: USAGE ON WAREHOUSE ANALYTICS_WH]
```
