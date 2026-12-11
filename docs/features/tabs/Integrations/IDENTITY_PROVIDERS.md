# Integration Specification: Identity Providers Tab

## 1. Executive Overview & Management Pain Points

Governing external access and integrations within enterprise data platforms requires balancing developer velocity with rigorous security and compliance. Managing **Identity Providers Tab** without dedicated governance tooling introduces critical operational, security, and compliance risks:

* **SCIM Sync Desynchronization & Zombie Accounts: Offboarded employees remaining active in the data platform due to silent SCIM sync failures or token expiration.
* **OAuth Client Secret & SAML Certificate Expiration: Sudden enterprise outages when IdP signing certificates or OAuth secrets expire without advance warning.
* **Shadow Local Users & MFA Bypasses: Native password users created outside IdP SSO, creating unmonitored backdoors and bypassing corporate MFA.
* **Group-to-Role Mapping Drift: Mismatches between Azure AD / Okta groups and internal data platform roles leading to unauthorized access.

This specification details the **Identity Providers Tab Tab**, providing enterprise administrators full governance, complete visibility, automated guardrails, and lifecycle management for this functional area.

---

## 2. Tab Architecture & UI Layout

The Identity Providers Tab Tab is structured into four core operational zones designed for intuitive administration, rapid diagnostic inspection, and bulk workflow control:

1. **Header & Quick Summary Bar**: Displays aggregate health metrics, active connection counts, pending expiration warnings, and real-time status indicators.
2. **Main Configuration & Management Table**: A searchable, filterable grid displaying configured integrations, active bindings, credential age, network rule associations, and execution state.
3. **Contextual Drawer / Inspector Panel**: A slide-out details pane triggered by selecting any record, exposing granular properties, real-time diagnostic logs, credential rotation actions, and security mappings.
4. **Action & Creation Workbench**: Guided wizards and modal workflows for onboarding new configurations, dry-run testing, rotating secrets, and updating policy guardrails.

```text
+---------------------------------------------------------------------------------------------------+
| INTEGRATIONS: IDENTITY PROVIDERS TAB                                                   |
+---------------------------------------------------------------------------------------------------+
| METRICS: Total Configured: 12 | Active: 10 | Warnings/Errors: 2 | Expiring Credentials (30d): 1 |
| Filter/Search: [ Search identity_providers...           ] Status: [ All v ] Environment: [ Prod v ] [ + New ]|
+---------------------------------------------------------------------------------------------------+
| CONFIGURATION GRID                                                                               |
| Name / Endpoint          | Type / Target     | Security / Auth   | Health / Status  | Actions      |
|--------------------------|-------------------|-------------------|------------------|--------------|
| prod_identity_providers_endpoint_01 | Enterprise Target | Encrypted Secret  | 🟢 Healthy       | [Edit] [Test]|
| staging_identity_providers_target  | Webhook / API     | OAuth2 / KeyPair  | 🔴 Error (403)   | [Edit] [Logs]|
| dev_identity_providers_sandbox  | Testing Sandbox   | Service Principal | 🟡 Expiring (12d) | [Rotate Key] |
+---------------------------------------------------------------------------------------------------+
| CONTEXTUAL INSPECTION DRAWER (Selected: prod_identity_providers_endpoint_01)                          |
| Scope: PRODUCTION | Owner Role: SECURITY_ADMIN | Last Execution: 2026-08-07 15:42:10 UTC            |
| Network Rule Binding : `NR_OUTBOUND_SECURE_ZONE`                                                  |
| Credential Reference : `SEC_PROD_INTEGRATION_TOKEN` (Rotated 14 days ago)                         |
| Actions: [ 🧪 Run Diagnostic Test ] [ 🔄 Rotate Credentials ] [ 📜 View Audit Trail ] [ ⛔ Disable ] |
+---------------------------------------------------------------------------------------------------+
```

---

## 3. Core Features & Functional Requirements

Federation Config & SAML/OAuth Workbench:**  Setup SAML 2.0 endpoints, auto-renew X.509 certificates, and configure OAuth 2.0 authorization servers.
* Administrative UI controls to register, modify, and decommission configurations with role-based access restrictions.
* Automated tracking of ownership, business context, and operational criticality tags.

SCIM Provisioning Engine & Token Lifecycle:**  Automate user creation, group sync, and 120-day SCIM token rotation with zero-downtime grace periods.
* Zero-trust security enforcement ensuring credentials and tokens are stored in encrypted secrets and never rendered in UI or logs.
* Integrated network rule binding to restrict endpoint egress strictly to whitelisted DNS names or IP ranges.

Identity Drift & Zombie Account Scanner:**  Real-time comparison between IdP directory state and data platform users to instantly isolate orphaned accounts.
* Proactive lifecycle management with automated alerts before key/token expiration.
* Guided or fully automated rotation workflows with multi-key staging to prevent service disruption.

Authentication Policy & MFA Enforcement:**  Enforce SSO-only logins, block local password authentication, and mandate MFA for privileged access.
* Built-in telemetry tracking failure rates, execution latency, and request volume.
* Automated anti-flapping and rate-limiting guardrails to protect external endpoints and warehouse resources.

---

## 4. Multi-Database Abstraction Layer

To ensure seamless expansion beyond Snowflake to Databricks Unity Catalog, PostgreSQL, Redshift, and other enterprise data platforms, feature implementations map across engine-specific constructs:

| Governance Function | Snowflake Native | Databricks Unity Catalog | Enterprise PostgreSQL / Redshift |
| --- | --- | --- | --- |
| **SSO Integration** | `Snowflake Security Integration (SAML2/OAuth)` | `Databricks Account SSO / OAuth 2.0 IDP` | `PostgreSQL OIDC / LDAP / Kerberos / Redshift IAM` |
| **User Provisioning** | `Snowflake Native SCIM Integration` | `Databricks SCIM API (Account Level)` | `Custom SCIM Bridge / IAM User Provisioning` |
| **Auth Guardrails** | `ALLOW_CLIENT_MFA_CACHING / Local Pwd Block` | `Account Passthrough / Single Sign-On Mandate` | `pg_hba.conf Authentication Rules / IAM Roles` |

---

## 5. REST API & Data Schema

All UI operations are backed by a standardized REST API and schema representation:

```json
{
  "integration_id": "INT-IDENTITY_PROVIDERS-88421",
  "name": "PROD_IDENTITY_PROVIDERS_INTEGRATION",
  "tab_category": "IDENTITY_PROVIDERS",
  "environment": "PRODUCTION",
  "status": "ACTIVE",
  "security_binding": {
    "network_rule": "NR_IDENTITY_PROVIDERS_ALLOWED_ENDPOINTS",
    "secret_reference": "SEC_IDENTITY_PROVIDERS_AUTH_TOKEN",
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
