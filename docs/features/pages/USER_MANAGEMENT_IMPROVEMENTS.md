# User Management Improvements

## 1. Multi-Option Role Assignment (SCIM, Groups & Direct Grants)

In an enterprise database environment, role assignment isn't just a simple checkbox—it happens through three distinct mechanisms depending on the account type and identity origin.

### A. Role Assignment Mechanisms Matrix

```
                          ┌───────────────────────────────────────────┐
                          │         USER / IDENTITY TARGET            │
                          └─────────────────────┬─────────────────────┘
                                                │
         ┌──────────────────────────────────────┼──────────────────────────────────────┐
         ▼                                      ▼                                      ▼
┌───────────────────┐                  ┌───────────────────┐                  ┌───────────────────┐
│ 1. SCIM / IdP     │                  │ 2. Direct Explicit│                  │ 3. Automated      │
│    Automated Sync │                  │    Grants         │                  │    Rules & ABAC   │
├───────────────────┤                  ├───────────────────┤                  ├───────────────────┤
│ • Okta / Azure AD │                  │ • Break-glass     │                  │ • Attribute rules │
│   group mappings  │                  │ • Local service   │                  │   (e.g., Dept =   │
│ • Managed externally│                │   principals      │                  │    Finance)       │
│ • Prevents manual │                  │ • Override & JIT  │                  │ • Auto-assigned   │
│   drift           │                  │   access          │                  │   on creation     │
└───────────────────┘                  └───────────────────┘                  └───────────────────┘

```

### B. Functional Breakdown for Tab 2 (`roles`)

When an admin views a user's **Role Assignment** tab, the UI should explicitly show **how** a role was granted to provide clear auditing:

* **Identity Provider (SCIM) Managed Roles:**
* Displays a lock icon: *Managed by Okta Group `SG_FINANCE_ANALYSTS*`.
* Admin can view effective inheritance but cannot manually strip it here (must be modified in IdP, or overridden via InterLock policy).

* **Directly Granted Account/Database Roles:**
* Toggle list of Account Roles and Database Roles.
* Allows assigning **Default Role** (`DEFAULT_ROLE`) and **Secondary Roles** (`DEFAULT_SECONDARY_ROLES = ALL | NONE`).

* **Just-In-Time (JIT) Temporary Escalation:**
* "Grant Temporary Role" button with a mandatory duration (e.g., 2 hours) and Jira/ServiceNow ticket ID.

---

## 2. Segregation of Duties (SoD) Enforcement on Users

Segregation of Duties prevents toxic combinations of access (e.g., a single user having both `PAYLOAD_DEVELOPER` and `PROD_DEPLOYER`, or `PAYROLL_WRITER` and `PAYROLL_AUDITOR`).

Integrating SoD into User Management transforms it from a passive report into an **active prevention engine**.

### A. Pre-Flight SoD Conflict Prevention

When an administrator (or automated SCIM sync) attempts to assign a new role to a user:

1. **Pre-Flight Conflict Scan:** InterLock checks the user’s *existing assigned & inherited roles* against active SoD matrices.
2. **Conflict Alert Modal:** If assigning `ROLE_B` violates an SoD rule because the user already has `ROLE_A`, InterLock intercepts the action:

```
┌────────────────────────────────────────────────────────────────────────────────┐
│ ⚠️ SEGREGATION OF DUTIES (SoD) CONFLICT DETECTED                               │
├────────────────────────────────────────────────────────────────────────────────┤
│ Target User: j.smith@company.com                                               │
│ Attempted Role Assignment:  [ PROD_DATABASE_ADMIN ]                            │
│ Conflicting Existing Role:  [ SEC_AUDITOR_ROLE ]                               │
│ Rule Violated:              SOD-POL-04: "Audit & Admin Separation"             │
├────────────────────────────────────────────────────────────────────────────────┤
│ Action Options:                                                                │
│                                                                                │
│  (o) Block Assignment (Recommended)                                            │
│      Do not assign PROD_DATABASE_ADMIN. Maintain compliance.                   │
│                                                                                │
│  ( ) Request Break-Glass Exception                                             │
│      Assign role temporarily with mandatory business justification and         │
│      time-bound auto-expiration (e.g., 24 hours).                              │
└────────────────────────────────────────────────────────────────────────────────┘

```

### B. User-Level SoD Policy Assignment & Exceptions

In addition to role-based SoD, you can assign **User-Specific SoD Constraints**:

* **Exemption & Break-Glass Policies:** Assign specific users (e.g., Lead DevOps) an explicit SoD Exception with an expiration date, manager approval track, and heightened audit logging.
* **SoD Violation Score per User:** A security score (e.g., 🟢 *Compliant*, 🟡 *1 Mitigated Exception*, 🔴 *Active Unhandled Conflict*) displayed directly on the user row in the Directory and Offboarding tabs.

---

## 3. Updated `USER_MANAGEMENT.md` (Including SoD & Enhanced Role Assignment)

Here is the expanded markdown specification reflecting multi-channel role assignment (SCIM, Direct, JIT) and active SoD enforcement.


# Enterprise User Management & Identity Governance Specification

## Overview

InterLock provides end-to-end database identity lifecycle management, bridging corporate Identity Providers (Azure AD, Okta, PingIdentity) with database engine security controls (Snowflake, PostgreSQL, Redshift). It enforces least-privilege access, multi-channel role assignment, active Segregation of Duties (SoD) guardrails, contractor isolation, and continuous compliance audit trails.

---

## 1. Core Identity Profiles & Attributes

### Database User Profile Matrix

| Attribute | Standard User | Service Principal | Break-Glass Admin | Partner / Contractor | Email-Only |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Auth Method** | SSO (SAML 2.0 / OAuth) | Key Pair / PAT | Local Password + MFA | SSO or PAT | None (Locked) |
| **Login Type** | Interactive | Programmatic | Emergency Interactive | Interactive / API | Non-login |
| **Default Warehouse** | Assigned by Dept | Specific to Workload | `ADMIN_WH` | Assigned by Scope | None |
| **Secondary Roles** | `ALL` (Enabled) | `NONE` (Explicit) | `NONE` (Explicit) | Restricted | `NONE` |
| **Max Session (Hrs)**| 8 | Unlimited / N/A | 1 | 8 (Time-bound expiry) | N/A |
| **SoD Policy Mode** | Strict (Block) | Automated Rules | Audit-Only (Alert) | Strict (Block) | Strict (Block) |
| **Human Owner** | Self | Required | Security Lead | Internal Sponsor | System Admin |
| **Lifecycle** | IdP Sync / SCIM | Perpetual (Rotated) | 90-Day Attestation | Hard Expiration Date | Fixed |

---

## 2. Advanced Identity & Role Governance Engines

### 2.1 Multi-Channel Role Assignment Architecture
Roles are assigned to database identities via three distinct pathways:

1. **IdP / SCIM Automated Sync:**
   * Identity Provider group memberships automatically map to database Account Roles.
   * Lock-managed in InterLock to prevent manual configuration drift from Okta/Azure AD.
2. **Direct Account & Database Role Grants:**
   * Explicit grants for local users, service principals, or specific database roles.
   * Configures `DEFAULT_ROLE`, `DEFAULT_SECONDARY_ROLES`, and `DEFAULT_WAREHOUSE`.
3. **Just-In-Time (JIT) Temporary Escalation:**
   * Time-bound role grants (e.g., 1 to 8 hours) requiring business justification and ticket cross-referencing.

---

### 2.2 Active Segregation of Duties (SoD) Enforcement Engine
InterLock actively intercepts role assignment operations to enforce SoD compliance rules before changes are committed to the database:


```

[ Assign Role Request ]
│
▼
┌──────────────────────────────────┐
│ Pre-Flight SoD Conflict Checker  │
└─────────────────┬────────────────┘
│
┌─────────┴─────────┐
▼                   ▼
[ No Conflicts ]   [ Conflict Detected! ]
│                   │
▼                   ▼
[ Commit Grant ]    ┌──────────────────────────────────┐
│ 🛑 Block Assignment              │
│    - OR -                        │
│ 🔓 Log Break-Glass Exception     │
│    (Time-bound + Justified)      │
└──────────────────────────────────┘

```

* **Preventative Guardrails:** Rejects toxic role combinations at point-of-assignment.
* **Break-Glass Exceptions:** Allows authorized admins to override an SoD block temporarily with mandatory audit logging, business reason, and auto-revocation timers.
* **Continuous SoD Monitoring:** Scans existing users for indirect conflicts resulting from upstream role-hierarchy changes on the RBAC page.

---

### 2.3 Offboarding & Object Reassignment Engine
When deactivating a database user, objects owned by that user (`OWNERSHIP` privilege) must be safely reassigned to prevent broken pipelines or orphan states:

1. **Initiate Deactivation:** Triggered via manager request, automated SCIM event, or security incident.
2. **Session Termination:** Execute active query cancellation (`CANCEL ALL QUERIES`) and kill active sessions (`ABORT SESSION`).
3. **Role Revocation:** Revoke all account role assignments, database roles, and group memberships.
4. **Object Reassignment:** Reassign `OWNERSHIP` of tables, views, schemas, and tasks to a designated functional role (e.g., `DATA_ENGINEERING_ADMIN`) or manager.
5. **Account Lockout:** Disable account login and clear authentication parameters.
6. **Audit Snapshot:** Log full offboarding metadata to the immutable audit ledger.

---

## 3. UI Module Specifications (`UserManagement.tsx`)

The **User Management** page is organized into 5 focused tabs.


```

┌─────────────────────────────────────────────────────────────────────────────────────────┐
│                                    USER MANAGEMENT                                      │
├──────────────┬───────────────────┬──────────────────┬─────────────────┬─────────────────┤
│ 👤 User      │ 👤 Role & SoD     │ 👤 User          │ 🔑 Credentials  │ 💼 Partner      │
│  Provisioning│    Assignment     │    Offboarding   │    & Tokens     │    Access       │
└──────────────┴───────────────────┴──────────────────┴─────────────────┴─────────────────┘

```

---

### Tab 1: User Provisioning (`provisioning`)

#### Purpose
Manual provisioning of new database identities and real-time monitoring of automated SCIM/SSO identity sync health.

#### Features
* **Manual Provisioning Card:** Form input for Login Name, First/Last Name, Email Address, Initial Role Assignment, and Initial SoD Compliance Profile.
* **SCIM / SSO Health Monitor:** Active status indicator for corporate IdP connectors (e.g., Okta, Azure AD) displaying last sync time, sync errors, and mapped group counts.
* **Live Auto-Provisioning Feed:** Audit list showing recent automated user creations and role updates pushed via SCIM.

---

### Tab 2: Role & SoD Assignment (`roles`)

#### Purpose
Visual user-to-role mapping, SCIM mapping inspection, JIT role escalation, and pre-flight SoD conflict enforcement.

#### Features
* **User Identity Selector & SoD Badge:** Search user directory with visual compliance indicators (🟢 *Compliant*, 🟡 *Mitigated Exception*, 🔴 *SoD Violation*).
* **Multi-Source Role Tree:**
  * 🔒 **SCIM Sync Roles:** Read-only view of roles inherited from IdP groups.
  * ⚡ **Direct Account & Database Roles:** Toggle controls for direct roles and session default configurations (`DEFAULT_ROLE`, `DEFAULT_WAREHOUSE`).
  * ⏱️ **JIT Escalation Controls:** Modal to grant temporary elevated access with ticker timer and Jira ticket reference.
* **Pre-Flight SoD Interceptor:** Modal warning pop-up if an assigned role conflicts with active SoD policies established on the SoD page.

---

### Tab 3: User Offboarding (`offboarding`)

#### Purpose
Atomic de-provisioning workflows, privilege revocation, object ownership transfer, and SoD policy cleanup.

#### Features
* **Offboarding Form:** Input controls for Target User selection, Offboarding Date, and Offboarding Reason (*Resignation*, *Termination*, *Transfer*, *Retirement*).
* **Security & SoD Notice Banner:** Real-time summary of affected roles, active SoD exceptions, and owned database objects.
* **Interactive Offboarding Checklist:** Live step tracker covering:
  1. Revoke account and database role assignments.
  2. Reassign database object ownership (`OWNERSHIP` transfer).
  3. Clear active SoD exception overrides.
  4. Disable database account login and kill active sessions.
  5. Audit log all actions performed.

---

### Tab 4: Credentials & Tokens (`credentials`)

#### Purpose
Programmatic access token generation, RSA dual-key rotation management, SCIM bearer token governance, and credential policies.

#### Features
* **API Key & PAT Token Manager:** Generate and manage short-lived or long-lived Personal Access Tokens (1 to 365 days) for standard users and service principals.
* **Service Principal Key Rotation:** UI supporting zero-downtime RSA public key staging (`RSA_PUBLIC_KEY_2`) and promotion.
* **SCIM Token Governance:** Issue and rotate bearer tokens used by Identity Providers for automated user provisioning.

---

### Tab 5: Partner & Contractor Access (`partner`)

#### Purpose
Time-bound access management and strict SoD enforcement for external vendors, contractors, and third-party partners.

#### Features
* **Active Partnership Cards Grid:** Visual cards for external organizations (e.g., Acme Corp, Globex) displaying:
  * *Contact Email & Organization Name*
  * *Access Level Tag* (`ReadOnly`, `Contributor`, `FullAccess`)
  * *Expiration Warning Badge* (e.g., Expires in `14 days`)
  * *Internal Sponsor Link*
* **Establish New Partnership Wizard:**
  * Input fields for Company Name, Contact Email, Access Level, and Access Duration in Days (default 30 days).
  * Enforces strict SoD rules blocking administrative or cross-schema write roles on partner accounts.

