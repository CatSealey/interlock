# Specification: Platform RBAC & Delegated Administration Settings Tab

## 1. Executive Overview & Management Pain Points
Managing who can configure and administer **InterLock itself** requires strict internal access control:
- **Platform Admin Monopoly:** Requiring Central IT or DBAs for every minor governance task (such as approving an RLS policy for marketing or viewing a health report) creates operational bottlenecks.
- **Unrestricted Administration Risks:** Giving department leads administrative power in InterLock allows them to improperly grant themselves target database roles or disable SoD rules.
- **Emergency Access Abuse ("Break-Glass"):** Lack of auditing or time-bound revocation when administrators activate emergency privileges to fix production outages.
- **Audit Trail Gaps on Governance Changes:** Inability to prove to external auditors *who changed a setting within InterLock* (e.g., who changed SCIM simulation mode or lowered dormancy thresholds).

This specification details the **Platform RBAC & Delegated Administration Tab**, governing internal InterLock user roles, domain delegation, emergency break-glass procedures, and internal platform audit logging.

---

## 2. Tab Architecture & UI Layout

The Platform RBAC Tab features 4 operational sub-panels:
1. **InterLock Platform Role Assignment Roster**: Internal user permissions (Platform Admin, Governance Lead, Security Auditor, Domain Admin).
2. **Domain & Business Unit Delegation Matrix**: Restricting domain administrators to specific database schemas or departments (e.g., Marketing Admin vs Finance Admin).
3. **Emergency Break-Glass Workbench**: Requesting temporary elevated administrative rights with automatic revocation.
4. **Internal Platform Audit Log**: Full audit trail of all settings modifications made inside InterLock.


```

+---------------------------------------------------------------------------------------------------+
| [Nav Visibility] [SCIM Simulation] [Engine Connections] [Governance Defaults] [Platform RBAC]     |
+---------------------------------------------------------------------------------------------------+
| INTERLOCK PLATFORM USERS & ROLES                                                                  |
| User Email          | Platform Role     | Delegated Scope    | MFA Status | Last Active | Action|
| --------------------+-------------------+--------------------+------------+-------------+-------|
| ciso@company.com    | PLATFORM_ADMIN    | Global (All Targets| ENFORCED ✓ | 10 mins ago | [EDIT]|
| auditor@audit.com   | AUDITOR_READ_ONLY | Global (Read Only) | ENFORCED ✓ | 2 hours ago | [EDIT]|
| mgr.fin@company.com | DOMAIN_GOV_LEAD   | Schema: `FINANCE.*`| ENFORCED ✓ | Yesterday   | [EDIT]|
+---------------------------------------------------------------------------------------------------+
| DELEGATED DOMAIN SCOPING (Selected: mgr.fin@company.com)                                          |
| Assigned Domain Scope: Business Unit = Finance                                                    |
| Granted Capabilities:                                                                             |
| - [✓] Approve RLS Row Access Policies for `FINANCE_DB`                                              |
| - [✓] View Governance Health Checks for Finance Schemas                                         |
| - [ ] CANNOT modify Global Engine Connection Credentials                               |
| - [ ] CANNOT alter Global Platform RBAC or Navigation Visibility                                  |
|                                                                                                   |
| [ SAVE DELEGATION SCOPE ]                                                                         |
+---------------------------------------------------------------------------------------------------+
| EMERGENCY BREAK-GLASS ACCESS CONTROL                                                              |
| Status: INACTIVE (Normal Operations)                                                              |
| Break-Glass Duration Limit: 2 Hours (Requires secondary admin approval)                        |
|                                                                                                   |
| [ REQUEST BREAK-GLASS ELEVATION ]                                                                 |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Delegated Domain Administration
- Prevents central security bottlenecks by allowing department leads to manage RLS policies, review user assignments, and clear health findings **only for their assigned database schemas or business units**.

### 3.2 Time-Bound Break-Glass System
- Allows designated engineers to temporarily elevate to `PLATFORM_ADMIN` during outages.
- Automatically logs all actions taken during elevated sessions, triggers real-time alerts to the CISO, and revokes access after a configured window (e.g., 2 hours).

### 3.3 Immutable InterLock Audit Log
- Every action taken within Settings (changing navigation rules, modifying webhooks, triggering SCIM simulations) is logged to an internal, append-only audit stream for compliance verification.

---

## 4. REST API & Data Schema

```json
{
  "user_email": "mgr.fin@company.com",
  "platform_role": "DOMAIN_GOV_LEAD",
  "delegated_scope": {
    "databases": ["FINANCE_PROD_DB"],
    "schemas": ["PAYROLL", "PUBLIC"],
    "allowed_actions": ["APPROVE_RLS", "VIEW_HEALTH", "MANAGE_EXCEPTIONS"]
  },
  "mfa_enforced": true,
  "break_glass_eligible": false
}
