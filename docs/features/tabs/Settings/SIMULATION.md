# Specification: Environment Simulation & SCIM Mocking Settings Tab

## 1. Executive Overview & Management Pain Points
Implementing and testing enterprise database access controls (RBAC, SoD rules, User Provisioning, Row-Level Security) against enterprise Identity Providers (Okta, Azure AD, PingFederate) introduces severe friction during development and testing:
- **Dependency on Enterprise Identity Teams:** Dev teams must wait days or weeks for IdP admins to create test SAML/SCIM tenants, assign mock groups, or trigger webhooks.
- **Accidental Pollution of Staging IdPs:** Testing automated de-provisioning or role revocation in real IdPs risks locking out actual users or dirtying corporate directories.
- **Inability to Replicate Complex Edge Cases:** Simulating rare events—such as rapid contractor offboarding, multi-group conflict resolution, or high-volume SCIM batch payload failures—is difficult in production IdPs.
- **Production Guardrail Hazards:** Running simulated SCIM de-provisioning scripts against production Snowflake or database instances could cause catastrophic outage or data loss.

This specification details the **Environment Simulation / SCIM Tab**, providing a fully isolated, mock SCIM v2.0 server, user/group assertion simulator, event sequence recorder, and strict safety guardrails.

---

## 2. Tab Architecture & UI Layout

The SCIM Simulation Tab features 4 operational modules:
1. **Simulation Guardrails & Engine Target Safety Indicator**: Prominent safety banner preventing execution against production endpoints.
2. **Mock Identity & Group Directory Workbench**: Local mock store for users, departments, service accounts, and entitlement groups.
3. **SCIM v2.0 REST API Event Generator**: Triggering simulated SCIM actions (Create User, Patch Attributes, Deprovision, Add to Group).
4. **Access Matrix Impact & Policy Evaluation Preview**: Showing how simulated identity changes alter RBAC, SoD, and RLS rules in real time.


```

+---------------------------------------------------------------------------------------------------+
| [Nav Visibility] [SCIM Simulation] [Engine Connections] [Governance Defaults] [Platform RBAC]     |
+---------------------------------------------------------------------------------------------------+
| ⚠ ENVIRONMENT SIMULATION (SANDBOX / DEVELOPMENT ONLY)                                             |
| Active Target Database: [ SNOWFLAKE_DEV_DB (Dev Cluster) v ]    Simulation Engine: [ ACTIVE ✓ ]   |
| Production Safety Lock: [ ENFORCED - Executions Blocked on PROD Target Engines ]                  |
+---------------------------------------------------------------------------------------------------+
| MOCK SCIM DIRECTORY WORKBENCH                                                                     |
| User / Group Name  | Simulated IdP | External ID | Department  | SCIM Status | Simulated Action    |
| -------------------+---------------+-------------+-------------+-------------+-------------------  |
| test.analyst@dev   | Okta Mock     | usr_99812   | Finance     | ACTIVE      | [PATCH] [DEPROVISION]|
| dev.contractor@dev | Azure AD Mock | usr_33104   | Engineering | SUSPENDED   | [RE-ACTIVATE]       |
| GRP_FINANCE_AUDIT  | Okta Mock     | grp_44120   | Finance     | N/A (Group) | [ADD USER] [DELETE] |
+---------------------------------------------------------------------------------------------------+
| SCIM v2.0 PAYLOAD & EVENT GENERATOR                                                               |
| Event Type: [ PATCH User (Disable & Remove Groups) v ]   Target User: [ test.analyst@dev v ]       |
| Simulated Payload Preview:                                                                        |
| { "schemas": ["urn:ietf:params:scim:api:messages:2.0:PatchOp"], "Operations": [                   |
|     { "op": "replace", "path": "active", "value": false } ] }                                     |
|                                                                                                   |
| [ FIRE SIMULATED SCIM EVENT ] [ RECORD EVENT SEQUENCE ] [ RESET MOCK DIRECTORY ]                   |
+---------------------------------------------------------------------------------------------------+
| REAL-TIME SIMULATION IMPACT PREVIEW                                                               |
| Resulting Snowflake Changes (Dev Target):                                                        |
| - Executing: `ALTER USER TEST_ANALYST SET DISABLED = TRUE;`                                       |
| - Executing: `REVOKE ROLE ROLE_FINANCE_ANALYST FROM USER TEST_ANALYST;`                          |
| - SoD Status Impact: Resolves 1 Active SoD Exception                                       |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Fully Isolated SCIM v2.0 Mock Server
- Implements standard SCIM endpoints (`/scim/v2/Users`, `/scim/v2/Groups`) within InterLock.
- Allows developers to test webhook connectivity from actual staging IdPs or execute local REST calls without external network dependencies.

### 3.2 Automated Governance Impact Assessment
When a simulated SCIM event is triggered (e.g., removing a user from `GRP_PAYROLL_APPROVERS`):
- InterLock evaluates resulting database changes (role revocations, table grants removed).
- Checks whether the change resolves or creates **Segregation of Duties (SoD) Conflicts**.
- Evaluates whether **Row-Level Security (RLS)** determinant values (e.g., `DEPARTMENT = 'Finance'`) need updating.

### 3.3 Fail-Safe Production Guardrails
- **Host & Connection Verification:** InterLock checks the target database connection string before executing any simulated DDL.
- If the host matches production parameters (e.g., `production.snowflakecomputing.com`), the simulation engine refuses to execute and triggers a high-severity alert.

### 3.4 Event Replay & Testing Templates
- Includes pre-built simulation scenario templates:
  - *"Contractor Expiration & Immediate Offboarding"*.
  - *"Department Transfer (Finance to Data Engineering)"*.
  - *"MFA De-authentication & Emergency Lockout"*.

---

## 4. Multi-Database Abstraction Layer

| Concept | Snowflake Engine Target | Databricks Unity Target | PostgreSQL Target |
| :--- | :--- | :--- | :--- |
| **User Provisioning** | `CREATE / ALTER USER ... SET DISABLED = TRUE` | Databricks SCIM Users API | `CREATE / ALTER ROLE ... NOLOGIN` |
| **Group Sync** | `GRANT / REVOKE ROLE ... TO USER ...` | Workspace Account Groups API | `GRANT / REVOKE <group_role> TO <user>` |
| **Attribute Sync** | `ALTER USER ... SET COMMENT / TAG` | Service Principal / User Metadata | `COMMENT ON ROLE ...` |

---

## 5. REST API & Data Schema

```json
{
  "simulation_id": "sim_evt_883921",
  "event_type": "SCIM_USER_DEPROVISION",
  "target_environment": "DEVELOPMENT",
  "mock_identity": {
    "user_principal_name": "test.analyst@dev",
    "scim_id": "usr_99812",
    "attributes": {
      "department": "Finance",
      "cost_center": "CC_102"
    }
  },
  "simulated_database_actions": [
    "ALTER USER TEST_ANALYST SET DISABLED = TRUE;",
    "REVOKE ROLE ROLE_FINANCE_READ FROM USER TEST_ANALYST;"
  ],
  "governance_effects": {
    "sod_violations_resolved": ["SOD_FIN_001"],
    "rls_policies_affected": ["RLS_PAYROLL_POLICY"]
  }
}

```

---

## 6. Edge Cases & Exception Handling

* **Partial SCIM Payload Failures:** Allows testing how InterLock handles corrupt or missing JSON attributes (e.g., SCIM patch missing `externalId`) to ensure error handling before production deployment.
