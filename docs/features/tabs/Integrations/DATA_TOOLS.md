# Integration Specification: Data Tools Tab

## 1. Executive Overview & Management Pain Points

Governing external access and integrations within enterprise data platforms requires balancing developer velocity with rigorous security and compliance. Managing **Data Tools Tab** without dedicated governance tooling introduces critical operational, security, and compliance risks:

* **Over-Privileged Service Accounts: ETL/BI tools (dbt, Fivetran, Tableau) granted `ACCOUNTADMIN` or `SYSADMIN` roles due to complex manual setup.
* **Uncontrolled Query Sprawl & Warehouse Starvation: BI tools running unthrottled concurrent queries, exhausting warehouse credits and blocking critical ETL pipelines.
* **Stale OAuth & Key Exposure: Service account key pairs and PAT tokens for tools like Matillion or dbt left unrotated for years.
* **Lineage Disconnect & Shadow Pipelines: Lack of visibility into which external tool is executing specific DDL/DML operations against the platform.

This specification details the **Data Tools Tab Tab**, providing enterprise administrators full governance, complete visibility, automated guardrails, and lifecycle management for this functional area.

---

## 2. Tab Architecture & UI Layout

The Data Tools Tab Tab is structured into four core operational zones designed for intuitive administration, rapid diagnostic inspection, and bulk workflow control:

1. **Header & Quick Summary Bar**: Displays aggregate health metrics, active connection counts, pending expiration warnings, and real-time status indicators.
2. **Main Configuration & Management Table**: A searchable, filterable grid displaying configured integrations, active bindings, credential age, network rule associations, and execution state.
3. **Contextual Drawer / Inspector Panel**: A slide-out details pane triggered by selecting any record, exposing granular properties, real-time diagnostic logs, credential rotation actions, and security mappings.
4. **Action & Creation Workbench**: Guided wizards and modal workflows for onboarding new configurations, dry-run testing, rotating secrets, and updating policy guardrails.

```text
+---------------------------------------------------------------------------------------------------+
| INTEGRATIONS: DATA TOOLS TAB                                                   |
+---------------------------------------------------------------------------------------------------+
| METRICS: Total Configured: 12 | Active: 10 | Warnings/Errors: 2 | Expiring Credentials (30d): 1 |
| Filter/Search: [ Search data_tools...           ] Status: [ All v ] Environment: [ Prod v ] [ + New ]|
+---------------------------------------------------------------------------------------------------+
| CONFIGURATION GRID                                                                               |
| Name / Endpoint          | Type / Target     | Security / Auth   | Health / Status  | Actions      |
|--------------------------|-------------------|-------------------|------------------|--------------|
| prod_data_tools_endpoint_01 | Enterprise Target | Encrypted Secret  | 🟢 Healthy       | [Edit] [Test]|
| staging_data_tools_target  | Webhook / API     | OAuth2 / KeyPair  | 🔴 Error (403)   | [Edit] [Logs]|
| dev_data_tools_sandbox  | Testing Sandbox   | Service Principal | 🟡 Expiring (12d) | [Rotate Key] |
+---------------------------------------------------------------------------------------------------+
| CONTEXTUAL INSPECTION DRAWER (Selected: prod_data_tools_endpoint_01)                          |
| Scope: PRODUCTION | Owner Role: SECURITY_ADMIN | Last Execution: 2026-08-07 15:42:10 UTC            |
| Network Rule Binding : `NR_OUTBOUND_SECURE_ZONE`                                                  |
| Credential Reference : `SEC_PROD_INTEGRATION_TOKEN` (Rotated 14 days ago)                         |
| Actions: [ 🧪 Run Diagnostic Test ] [ 🔄 Rotate Credentials ] [ 📜 View Audit Trail ] [ ⛔ Disable ] |
+---------------------------------------------------------------------------------------------------+
```

---

## 3. Core Features & Functional Requirements

Managed Tool Onboarding Wizards:**  Template-driven creation of dedicated service principals, isolated compute warehouses, and scoped access roles.
* Administrative UI controls to register, modify, and decommission configurations with role-based access restrictions.
* Automated tracking of ownership, business context, and operational criticality tags.

Warehouse Resource Guardrails & Throttling:**  Set hard credit caps, statement timeout limits, and query concurrency controls per tool.
* Zero-trust security enforcement ensuring credentials and tokens are stored in encrypted secrets and never rendered in UI or logs.
* Integrated network rule binding to restrict endpoint egress strictly to whitelisted DNS names or IP ranges.

Credential Lifecycle & Automatic Key Pair Provisioning:**  Automated 90-day RSA key pair generation, rotation workflow, and instant revocation.
* Proactive lifecycle management with automated alerts before key/token expiration.
* Guided or fully automated rotation workflows with multi-key staging to prevent service disruption.

Tool Lineage & Credit Attribution Dashboard:**  Real-time tracking of credit consumption, active connections, and query history broken down by integrated tool.
* Built-in telemetry tracking failure rates, execution latency, and request volume.
* Automated anti-flapping and rate-limiting guardrails to protect external endpoints and warehouse resources.

---

## 4. Multi-Database Abstraction Layer

To ensure seamless expansion beyond Snowflake to Databricks Unity Catalog, PostgreSQL, Redshift, and other enterprise data platforms, feature implementations map across engine-specific constructs:

| Governance Function | Snowflake Native | Databricks Unity Catalog | Enterprise PostgreSQL / Redshift |
| --- | --- | --- | --- |
| **Service Principal Setup** | `Snowflake Service User + Key Pair` | `Databricks Service Principal + Token` | `PostgreSQL Dedicated Role / IAM DB Auth` |
| **Resource Control** | `Dedicated Warehouse + Resource Monitor` | `Dedicated SQL Warehouse / Auto-scale Cluster` | `Resource Queue / Workload Management (WLM)` |
| **Access Scope** | `Database / Schema / Table Grants` | `Unity Catalog Catalog/Schema Permissions` | `Database Schemas & Role Privileges` |

---

## 5. REST API & Data Schema

All UI operations are backed by a standardized REST API and schema representation:

```json
{
  "integration_id": "INT-DATA_TOOLS-88421",
  "name": "PROD_DATA_TOOLS_INTEGRATION",
  "tab_category": "DATA_TOOLS",
  "environment": "PRODUCTION",
  "status": "ACTIVE",
  "security_binding": {
    "network_rule": "NR_DATA_TOOLS_ALLOWED_ENDPOINTS",
    "secret_reference": "SEC_DATA_TOOLS_AUTH_TOKEN",
    "credential_age_days": 14,
    "expiration_timestamp": "2026-11-05T00:00:00Z"
  },
  "health_metrics": {
    "last_execution_status": "SUCCESS",
    "last_execution_timestamp": "2026-08-07T16:15:00Z",
    "failure_count_24h": 0,
    "average_latency_ms": 142
  },
  "governance_metadata": {
    "owner_role": "SECURITY_ADMIN",
    "created_by": "admin@company.com",
    "last_modified": "2026-07-20T10:00:00Z"
  }
}
```

---

## 6. Edge Cases & Exception Handling

* **Credential Rotation Grace Period Sync**: During credential or key updates, the platform enforces a dual-credential window (maintaining both old and new keys active for a configurable grace period) to prevent pipeline failures in distributed downstream consumers.
* **Network Egress Isolation Failures**: If an external DNS endpoint resolves to an unapproved IP range dynamically, the egress guardrail automatically blocks the outbound connection and logs an immediate security audit alert.
* **Service Dependency Downtime & Backoff**: When an integrated external system returns HTTP 5xx or times out, the platform engages exponential backoff with jitter to prevent endpoint flooding and execution resource exhaustion.
* **Cross-Environment Spillover Block**: Enforces strict tag-based checks ensuring non-production environments (DEV/STAGE) cannot reference production secrets or make outbound calls to production external endpoints.
