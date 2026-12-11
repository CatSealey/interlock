# Specification: Navigation Visibility & Feature Toggle Settings Tab

## 1. Executive Overview & Management Pain Points
As enterprise governance platforms scale across multiple teams, business units, and target database engines, presenting an un-curated interface creates governance hazards:
- **Feature Overwhelm & Cognitive Burden:** Non-technical compliance officers or auditors get lost when exposed to advanced DDL generators, warehouse auto-suspend tuners, or raw SQL log inspectors.
- **Accidental Operations on Unsupported Engines:** Showing Snowflake-specific features (e.g., Warehouse Resource Monitors, Micro-partition Clustering) when connected to target engines like PostgreSQL or Databricks creates confusion or erroneous configurations.
- **Unauthorized Feature Access via UI Exposure:** Exposing tabs like "Segregation of Duties Exception Overrides" or "Row-Access Policy Editor" to lower-tier roles invites unauthorized access attempts or compliance friction.
- **Lack of Environment Scoping:** Showing production-only drift remediation or break-glass triggers in sandbox environments (or vice versa) leads to operational missteps.

This specification details the **Navigation Visibility Tab**, enabling platform administrators to dynamically control page, tab, and sub-panel visibility based on user roles, connected database types, environment tier, and compliance posture.

---

## 2. Tab Architecture & UI Layout

The Navigation Visibility Tab features 4 primary management zones:
1. **Global Navigation Mode & Preset Profiles**: Quick-apply presets (e.g., "Auditor Minimal", "DBA Full Access", "Data Owner Governance").
2. **Role & Group Visibility Matrix**: Hierarchical tree-view mapping platform roles to app pages/tabs.
3. **Database Engine & Feature Compatibility Filter**: Auto-hiding engine-specific tabs when target engine lacks capability.
4. **Environment & Compliance Override Rules**: Hiding destructive or simulation tabs in Production instances.


```

+---------------------------------------------------------------------------------------------------+
| [Nav Visibility] [SCIM Simulation] [Engine Connections] [Governance Defaults] [Platform RBAC]     |
+---------------------------------------------------------------------------------------------------+
| GLOBAL NAVIGATION PRESET                                                                          |
| Active Preset Profile: [ Standard Enterprise (Custom) v ]    [ SAVE NEW PRESET ]  [ REVERT TO DEFAULT ]|
| Auto-Hide Incompatible Engine Tabs: [ ENABLED ✓ ]   Hide Sandbox Tools in Prod: [ ENABLED ✓ ]     |
+---------------------------------------------------------------------------------------------------+
| PAGE & TAB VISIBILITY MATRIX                                                                      |
| Navigation Item                | Global Visible | Admin | Compliance Auditor | Data Engineer | Action|
| -------------------------------+----------------+-------+--------------------+---------------+-------|
| ▾ Security & Auth              |                |       |                    |               |       |
|   ├── Auth Policies            | [✓] Visible    |  [✓]  |        [✓]         |      [ ]      | [Edit]|
|   ├── Network Perimeter        | [✓] Visible    |  [✓]  |        [✓]         |      [ ]      | [Edit]|
| ▾ Governance & Risk            |                |       |                    |               |       |
|   ├── SoD Conflict Matrix      | [✓] Visible    |  [✓]  |        [✓]         |      [✓] Read | [Edit]|
|   ├── RLS Policy Workbench     | [✓] Visible    |  [✓]  |        [ ]         |      [✓]      | [Edit]|
| ▾ Health Checks                |                |       |                    |               |       |
|   ├── Resource Auditor         | [✓] Visible    |  [✓]  |        [ ]         |      [✓]      | [Edit]|
| ▾ System Settings              |                |       |                    |               |       |
|   ├── SCIM Simulation          | [!] Dev Only   |  [✓]  |        [ ]         |      [ ]      | [LOCK]|
+---------------------------------------------------------------------------------------------------+
| VISIBILITY RULE INSPECTOR (Selected: System Settings -> SCIM Simulation)                           |
| Rule Type: Hard Environment Lock                                                                  |
| Status: HIDDEN IN PRODUCTION (Environment = 'PROD')                                               |
| Applicable Engines: ALL | Allowed Roles: PLATFORM_ADMIN, DEV_LEAD                                |
|                                                                                                   |
| [ OVERRIDE ENVIRONMENT LOCK ] [ APPLY TO ALL DEV CLUSTERS ]                                       |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Granular Role-Based Tab Suppression
- Controls visibility down to individual sub-tabs, buttons, and action panels.
- Differentiates between **Hidden** (completely removed from DOM/nav bar) and **Disabled/Read-Only** (visible with tooltip explaining lack of permission).

### 3.2 Target Engine Dynamic Capability Filtering
- Automatically evaluates connected target engines (e.g., Snowflake vs Databricks vs Postgres).
- If a Snowflake feature like "Virtual Warehouse Auto-Suspend Auditor" is active, but the user selects a PostgreSQL connection target, InterLock dynamically hides or tags the warehouse tab as "N/A for PostgreSQL".

### 3.3 Strict Production Lockouts for Dev/Sandbox Features
- Features categorized as "Development / Simulation" (such as the SCIM Simulator or Mock Policy Tester) are hard-locked and hidden whenever InterLock detects `ENVIRONMENT_TIER = PRODUCTION` in settings or environment variables.

### 3.4 Compliance Audit Mode
- Enables a 1-click **"Auditor View Toggle"** allowing admins to preview exactly what an external auditor or internal business analyst will see upon logging in.

---

## 4. Multi-Database Abstraction & Navigation Scoping

| Database Target | Visible Specialized Tabs | Hidden / Filtered Tabs |
| :--- | :--- | :--- |
| **Snowflake** | Virtual Warehouse Auditor, RLS Row Access Policies, Future Grants, Network Policies | Databricks Unity Catalog Volumes, Postgres Schema Search Paths |
| **Databricks Unity Catalog** | Unity Catalog Privilege Lineage, Storage Credentials, Workspace IP Access Lists | Snowflake Virtual Warehouse Auditor, Future Grants |
| **PostgreSQL / Redshift** | Role Inheritance Tree, `pg_hba` Network Rules, Schema Search Path Grants | Snowflake Warehouse Auto-Suspend, Unity Catalog Metastore Sync |

---

## 5. REST API & Data Schema

```json
{
  "preset_id": "enterprise_standard",
  "navigation_rules": [
    {
      "page_id": "settings_scim_simulation",
      "global_visible": false,
      "environment_restrictions": ["PRODUCTION"],
      "allowed_roles": ["PLATFORM_ADMIN", "DEV_LEAD"],
      "engine_compatibility": ["ALL"]
    },
    {
      "page_id": "health_resource_auditor",
      "global_visible": true,
      "environment_restrictions": [],
      "allowed_roles": ["PLATFORM_ADMIN", "DATA_ENGINEER", "FINOPS_ADMIN"],
      "engine_compatibility": ["SNOWFLAKE", "DATABRICKS"]
    }
  ]
}

```

---

## 6. Edge Cases & Handling

* **Direct URL Bypassing:** Hiding a tab in navigation automatically enforces backend REST API authorization. If a user attempts to access `/settings/scim-simulator` directly, the backend returns `403 Forbidden`.
* **Role Escalation Conflicts:** If a user possesses multiple roles (e.g., `ANALYST` + `SECURITY_ADMIN`), InterLock applies the **Union of Allowed Visibilities** while retaining action-level RBAC enforcement.
