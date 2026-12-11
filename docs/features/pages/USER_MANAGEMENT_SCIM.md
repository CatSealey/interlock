# SCIM Behaviour

**SCIM (System for Cross-domain Identity Management)** is an open-standard API protocol designed to automate user provisioning, group mapping, and de-provisioning between an Identity Provider (IdP like **Microsoft Entra ID / Azure AD**, Okta, or PingFederate) and target applications like **Snowflake** or **InterLock**.

Here is a comprehensive breakdown of how user creation, role assignment, and lifecycle management work when using **Azure AD (Entra ID) via SCIM**.

---

## 1. High-Level Architecture & Lifecycle Flow

```
   ┌───────────────────────┐                    ┌────────────────────────┐
   │ Azure AD (Entra ID)   │                    │ Database Platform      │
   │ (Identity Source)     │                    │ (e.g., Snowflake)      │
   ├───────────────────────┤                    ├────────────────────────┤
   │                       │   SCIM 2.0 REST    │                        │
   │ 1. User Added to Group│ ─────────────────► │ 2. POST /v2/Users      │
   │    (e.g., SG-Analyst) │ (Bearer Auth Token)│    Create user object  │
   │                       │                    │                        │
   │ 3. Group Sync Rule    │ ─────────────────► │ 4. POST /v2/Groups     │
   │                       │                    │    Create Account Role │
   │                       │                    │    & Assign to User    │
   │                       │                    │                        │
   │ 5. User Soft-Deleted  │ ─────────────────► │ 6. PATCH /v2/Users     │
   │    or Disabled        │                    │    Set DISABLED = true │
   └───────────────────────┘                    └────────────────────────┘

```

---

## 2. Step-by-Step Provisioning Mechanics

### Step A: Initial Handshake & Security Integration

1. **Snowflake Security Integration:** An administrator creates a `SCIM` security integration in Snowflake (e.g., `aad_provisioning`), generating an endpoint URL (`https://<account>.snowflakecomputing.com/scim/v2/`) and a secret Bearer Token *(which expires every 6 months)*.
2. **Dedicated Provisioner Role:** Snowflake provisions a background owner role (typically `AAD_PROVISIONER`) that owns and executes all SCIM-created objects.
3. **Azure Enterprise App Setup:** In Azure Portal (Entra ID), an Enterprise Application for Snowflake is created, and the SCIM Endpoint and OAuth Bearer Token are entered in the **Provisioning** section.

---

### Step B: User Creation (`POST /Users`)

When a user is assigned to the Azure Enterprise Application (either directly or via an Entra Group):

1. Azure AD formats a SCIM JSON payload containing user metadata (UPN, Email, First Name, Last Name, Employee ID).
2. Azure sends an HTTP `POST` request to the `/v2/Users` endpoint.
3. **Database Result:** A database user is automatically created with:
* **No Local Password** (Forces SSO/SAML authentication).
* `DISABLED = FALSE`.
* Owned by `AAD_PROVISIONER`.



---

### Step C: Role Mapping & Assignment (`POST /Groups`)

This is where identity management bridges into database security:

1. **Entra Groups $\rightarrow$ Database Account Roles:** In Azure AD, groups (e.g., `AZ_FINANCE_ANALYSTS`) are assigned to the Snowflake enterprise app.
2. **SCIM Group Provisioning:** Azure pushes an HTTP `POST` to `/v2/Groups` with the group name and member list.
3. **Role Creation & Membership Grant:**
* If the role `AZ_FINANCE_ANALYSTS` does **not** exist in Snowflake, SCIM creates it as an Account Role.
* SCIM executes `GRANT ROLE AZ_FINANCE_ANALYSTS TO USER <username>`.


4. **Dynamic Attribute Mapping (Custom Roles):** You can also map custom Azure attributes (e.g., `department` or `snowflakeRole`) directly to user defaults (`DEFAULT_ROLE`, `DEFAULT_WAREHOUSE`).

---

### Step D: Offboarding & De-provisioning (`PATCH /Users`)

When an employee leaves the company or is removed from an Azure AD group:

1. **Immediate Revocation (Group Removal):** Removing the user from an Entra group sends a `PATCH` request to remove them from the corresponding database role.
2. **User Deactivation (Termination):** If the user is disabled or deleted in Azure AD:
* Azure sends a `PATCH` request to update `active: false`.
* Snowflake sets `DISABLED = TRUE` on the user, instantly locking them out of all active and future database sessions.



---

## 3. Benefits vs. Operational Gotchas with Azure SCIM

### 🟢 Key Benefits

* **Zero Manual Onboarding:** HR adds someone to an Azure AD group on day one, and their database user and roles exist automatically before their first login.
* **Instant Lockout:** Disabling an account in corporate AD revokes database access everywhere without needing to log into individual databases.
* **Audit Compliance:** Eliminates local passwords; all authentication runs through corporate Single Sign-On (MFA, Conditional Access).

### 🔴 Operational Limitations & Gotchas

* **6-Month Token Expiration:** SCIM bearer tokens in Snowflake expire every 180 days. If the IT team fails to renew the token in Azure AD, user provisioning breaks.
* **Native vs. Custom Role Sync:** Native built-in roles (e.g., `ACCOUNTADMIN`, `SECURITYADMIN`) **cannot** be managed via SCIM; only custom account roles can be assigned.
* **Network Policies & PrivateLink:** If Azure AD SCIM traffic travels over the public web, Snowflake network policies must be configured to allow Azure’s public IP ranges (unless hosted entirely within an Azure VNet).
* **Sync Interval Delay:** Azure AD runs SCIM cycles every **20 to 40 minutes**, so updates are near real-time but not instantaneous (unlike direct API creation).

---

## 4. How InterLock Enhances SCIM Governance

InterLock acts as an intelligent orchestration layer on top of standard SCIM:

1. **SCIM Health & Expiry Monitoring:** InterLock tracks SCIM token age and alerts admins 30 days before the 6-month token expiration window.
2. **Pre-Flight Segregation of Duties (SoD) Verification:** When Azure AD attempts to assign a new group/role via SCIM, InterLock intercepts the sync log and flags toxic role combinations before they compromise compliance.
3. **Object Ownership Transfer on De-provisioning:** Standard SCIM disables users but leaves behind orphan database objects. InterLock detects SCIM de-provisioning events and automatically triggers the **Object Ownership Transfer Wizard**.

## Onboarding SCIM vs Snowflake

**No, having SCIM set up does not prevent users from being created directly inside Snowflake**, and **yes, your app can (and should) check Snowflake directly to discover all users**, regardless of how they were created!

---

### 1. Why SCIM Doesn't Block Direct User Creation

SCIM is simply an **inbound HTTP synchronization pipeline** (from Azure AD -> Snowflake). It acts as an automated admin that runs `CREATE USER` and `GRANT ROLE` commands behind the scenes.

However, Snowflake does not restrict user creation solely to SCIM. An administrator with `ACCOUNTADMIN` or `SECURITYADMIN` privileges can still manually run SQL queries or use Snowflake UI to create local users (e.g., emergency break-glass accounts, legacy service principals, contractors, or local passwords).

---

### 2. Can Your App Check Snowflake for Users?

**Yes, absolutely.** Your app should **always query Snowflake directly** (`SHOW USERS` or querying `SNOWFLAKE.ACCOUNT_USAGE.USERS`) as the single source of truth for database users.

#### How Your App Distinguishes SCIM Users vs. Local Users

When your app queries Snowflake (`SHOW USERS;`), every user object has an **`OWNER`** property:

* **SCIM-Provisioned Users:** Owned by the SCIM provisioner role (e.g., `OWNER = 'AAD_PROVISIONER'` or `'OKTA_PROVISIONER'`).
* **Manually / Locally Created Users:** Owned by human admin roles (e.g., `OWNER = 'ACCOUNTADMIN'` or `'SECURITYADMIN'`).

Your app can execute a simple SQL check:

```sql
-- Query all active users in Snowflake
SHOW USERS;

-- Filter the result set in your app backend or via RESULT_SCAN
SELECT 
    "name" AS login_name,
    "email",
    "owner",
    "disabled",
    "has_password",
    "has_rsa_public_key",
    CASE 
        WHEN "owner" IN ('AAD_PROVISIONER', 'OKTA_PROVISIONER', 'GENERIC_SCIM_PROVISIONER') -- This should be variable to the SCIM provisioner for the connected environment
        THEN 'SCIM'
        ELSE 'Local / Manual Creation'
    END AS provisioning_source
FROM TABLE(RESULT_SCAN(LAST_QUERY_ID()));

```

---

### 3. How Your App Should Handle This Architecture

To give your app total governance over user management, it should implement a **Hybrid User Discovery Engine**:

```
                       ┌───────────────────────────────┐
                       │    InterLock Application      │
                       └──────────────┬────────────────┘
                                      │
                        Queries Snowflake SQL Engine
                     ("SHOW USERS" / ACCOUNT_USAGE)
                                      │
              ┌───────────────────────┴───────────────────────┐
              ▼                                               ▼
   [ OWNER = 'AAD_PROVISIONER' ]                  [ OWNER = 'ACCOUNTADMIN' ]
              │                                               │
              ▼                                               ▼
     SCIM-Managed User                               Direct Local User
 ────────────────────────────                    ───────────────────────────
 • Show 🔒 "Managed by Azure"                    • Show ✏️ "Editable in InterLock"
 • Disable manual role edits                     • Allow local password / key management
 • Warn if deleted in IdP                        • Flag for Security & SoD Audit

```

#### Best Practices for Your App:

1. **Always Sync from Snowflake, Not SCIM Logs:** SCIM only tells you what Azure *tried* to do. Snowflake's user catalog tells you what *actually exists* inside the database engine.
2. **Flag Unmanaged / Rogue Users:** If a user is created locally in Snowflake (`OWNER != SCIM`), your app can highlight them with an **Alert Badge**: *"⚠️ Unmanaged Local User (Not tracked in Azure AD)"*.
3. **Prevent Configuration Drift:** If an admin tries to manually edit a SCIM-owned user in your app, warn them: *"This user is managed via Azure SCIM. Direct changes in InterLock may be overwritten during the next Azure sync cycle."*

## Offboarding Issues

**Yes, offboarding a user inside your app can cause SCIM issues (specifically "State Drift" and Sync Conflicts)** if not handled properly.

Here is an explanation of what happens under the hood when you offboard a SCIM-managed user directly inside Snowflake/InterLock, along with strategies to handle it safely.

---

### 1. What Happens When You Offboard in InterLock vs. Azure AD

When a user is provisioned via Azure AD SCIM, **Azure considers itself the authoritative "Source of Truth"** for that user.

```
Scenario: You click "Offboard User" inside InterLock / Snowflake
──────────────────────────────────────────────────────────────────
1. InterLock runs:  ALTER USER jdoe SET DISABLED = TRUE;
                    REVOKE ROLE ANALYST FROM USER jdoe;
2. Snowflake Result: User 'jdoe' is disabled and stripped of access inside Snowflake.

3. The SCIM Conflict:
   • Azure AD STILL thinks 'jdoe' is active and assigned to the application.
   • In the next sync cycle (every 20–40 mins), Azure AD sends a SCIM PATCH request 
     to update 'jdoe' attributes or group memberships.
   • If someone adds 'jdoe' to a new group in Azure AD, Azure will attempt to 
     RE-ENABLE the user or RE-GRANT roles, overwriting your offboarding!

```

---

### 2. The 3 Types of SCIM Issues That Can Occur

1. **State Reversion (Configuration Drift):**
* If you disable a user in Snowflake, but Azure AD still sees them as "Enabled", Azure’s periodic sync cycle might flip `active: true` back on or push new role mappings back to Snowflake.


2. **Orphaned Access Grants:**
* If you revoke role grants in Snowflake during offboarding, but Azure AD still has the user mapped to the SCIM group, SCIM will attempt to re-grant those roles on its next sync pass.


3. **Synchronization Log Errors:**
* If your app's offboarding workflow **drops/deletes** the user object (`DROP USER jdoe;`), the next time Azure attempts a `PATCH` request for that user, Azure SCIM will throw a `404 Not Found` or `409 Conflict` error, creating noisy sync errors in the Azure Enterprise App logs.



---

### 3. How InterLock Should Handle Offboarding Safely

To prevent SCIM conflicts while still allowing emergency offboarding from within your app, implement **SCIM-Aware Offboarding Workflows**:

#### Strategy A: "Lock & Mark" (Recommended for Hybrid/SCIM Environments)

Instead of deleting or modifying SCIM-managed objects directly without Azure's knowledge:

1. **Detect Ownership:** Check if `OWNER == 'AAD_PROVISIONER'`.
2. **If SCIM-Managed:**
* Run `ALTER USER <user> SET DISABLED = TRUE;` (This immediately stops database logins).
* **Do NOT DROP the user.** Keeping the record prevents Azure SCIM from throwing 404 sync errors.
* **Display a Warning Banner:** > ⚠️ *"User disabled locally in Snowflake. To make this permanent, please remove or disable this account in Azure AD, otherwise SCIM sync may re-enable access."*
* **Trigger an Webhook/Alert:** InterLock sends an alert to your IT Security team or triggers an IT service API (e.g., ServiceNow/Jira) to disable the user in Azure AD automatically.



#### Strategy B: Automated Webhook to Azure / IdP

If InterLock connects to Microsoft Graph API or an IdP automation workflow:

* Clicking **"Offboard"** in InterLock triggers an API call directly to **Entra ID (Azure AD)** to remove the user from the Snowflake Enterprise App.
* Azure AD then sends a native SCIM `PATCH` request to disable the user in Snowflake. This keeps both systems 100% in sync without drift.

---

### Summary Checklist for InterLock App Offboarding

| Action inside InterLock | SCIM-Managed User (`OWNER = AAD_PROVISIONER`) | Local / Manual User (`OWNER = ACCOUNTADMIN`) |
| --- | --- | --- |
| **Disable Account (`DISABLED=TRUE`)** | ⚠️ Safe immediately, but must also disable in Azure AD to prevent sync override. | 🟢 Safe & Permanent. |
| **Drop User (`DROP USER`)** | 🔴 **Avoid!** Causes `404 Not Found` sync errors in Azure AD log. | 🟢 Safe & Permanent. |
| **Revoke Roles** | ⚠️ SCIM may re-grant them if user remains in Azure Group. | 🟢 Safe & Permanent. |
| **Reassign Owned Objects** | 🟢 **Safe & Essential.** SCIM doesn't handle database object reassignment, so InterLock *must* handle this. | 🟢 **Safe & Essential.** |

## SCIM Interaction

**No, your app cannot directly call SCIM APIs on Snowflake or Azure AD to manipulate users.** SCIM operates strictly as a **one-way protocol** where the Identity Provider (Azure AD / Okta) acts as the **SCIM Client (sender)** and the target database (Snowflake) acts as the **SCIM Server (receiver)**. Snowflake or your app cannot send SCIM requests back to Azure AD.

However, **yes, your app can interact with SCIM workflows**, but it must use the **Microsoft Graph API** (for Azure AD) or **Okta API**, rather than the SCIM protocol itself.

---

### 1. Why You Can't Use "SCIM" Directly From Your App

```
                          SCIM Protocol Flow
  ┌───────────────────────┐   SCIM POST/PATCH   ┌───────────────────────┐
  │ Azure AD (Entra ID)   │ ──────────────────► │ Snowflake             │
  │ [SCIM Client / Push]  │  (Bearer Auth Token)│ [SCIM Server / Recv]  │
  └───────────────────────┘                     └───────────────────────┘
                                                            ▲
                                                            │ Standard SQL Commands
                                                            │ (SHOW USERS / ALTER USER)
                                                ┌───────────┴───────────┐
                                                │ InterLock App         │
                                                └───────────────────────┘

```
* **Snowflake's SCIM endpoint** (`https://<account>.snowflakecomputing.com/scim/v2/Users`) only accepts incoming HTTP requests authenticated by Azure AD's bearer token. Your app cannot query or inject SCIM events directly into Snowflake's SCIM endpoint.
* **Azure AD's SCIM endpoint** does not accept inbound SCIM requests to manage users in Entra ID.

---

### 2. How Your App CAN Interact with SCIM Workflows

To trigger actions in Azure AD from your app (like adding a user to a SCIM-synced group or disabling an account at the source), your app can use **Native IdP APIs** (e.g., **Microsoft Graph API**).

```
                             InterLock App API Flow
                                 ┌──────────────┐
                                 │  InterLock   │
                                 └──────┬───────┘
                                        │
           ┌────────────────────────────┴────────────────────────────┐
           ▼                                                         ▼
[ Direct Snowflake Access via SQL ]                      [ Identity Management via Graph API ]
• SHOW USERS;                                            • POST https://graph.microsoft.com/v1.0/groups/{id}/members/$ref
• ALTER USER set DISABLED = TRUE;                        • PATCH https://graph.microsoft.com/v1.0/users/{id}
(Immediate Snowflake-side control)                       (Triggers native SCIM push to Snowflake)
```

---

### 3. Practical API Implementations for InterLock

Here is how your app can handle key identity operations using Microsoft Graph API alongside Snowflake SQL:

#### Scenario A: Triggering User Provisioning from InterLock

If an admin clicks **"Provision User"** in your app:

1. Your app sends an API call to **Microsoft Graph API**:
```http
POST https://graph.microsoft.com/v1.0/groups/{groupId}/members/$ref
Content-Type: application/json

{
  "@odata.id": "https://graph.microsoft.com/v1.0/directoryObjects/{userId}"
}
```

2. Azure AD adds the user to the `Snowflake-Analysts` group.
3. Azure AD automatically fires its native **SCIM `POST /v2/Users**` request to Snowflake within its next sync cycle.

#### Scenario B: Triggering Safe Offboarding from InterLock

If an admin clicks **"Offboard User"** in your app:

1. **Immediate Action (Snowflake):** Your app executes SQL directly in Snowflake:
```sql
ALTER USER jsmith SET DISABLED = TRUE;
```

*(This immediately kills active sessions and blocks database logins without waiting for SCIM).*

2. **Permanent Source Action (Azure AD):** Your app calls **Microsoft Graph API** to remove the user from the Enterprise App or disable the user in Entra ID:
```http
PATCH https://graph.microsoft.com/v1.0/users/{userId}
Content-Type: application/json

{
  "accountEnabled": false
}

```

3. Azure AD fires a SCIM `PATCH` request to Snowflake, confirming `active: false` at the SCIM level, ensuring Azure won't re-enable the user later.

---

### 4. How to Inspect SCIM Health via APIs

Your app can also monitor SCIM status and history to display health metrics inside your UI:

1. **In Snowflake (via SQL):**
```sql
-- Inspect SCIM Security Integration details & token validity
DESCRIBE INTEGRATION AAD_PROVISIONING;

-- Check recent user/role creation by SCIM provisioner
SHOW USERS LIKE '%'; -- filter by owner = 'AAD_PROVISIONER'
```

2. **In Azure AD (via Graph API):**
Query the Azure Provisioning Logs to display sync failures or progress directly inside InterLock’s **Provisioning Tab**:
```http
GET https://graph.microsoft.com/v1.0/auditLogs/provisioning
```

---

### Summary Architectural Pattern for InterLock

| Operational Goal | Best Mechanism |
| --- | --- |
| **View All Database Users** | Direct Snowflake Query (`SHOW USERS`, `ACCOUNT_USAGE.USERS`) |
| **Emergency Offboard / Lock** | Direct Snowflake SQL (`ALTER USER ... SET DISABLED = TRUE`) |
| **Permanent SCIM Offboard** | **Microsoft Graph API** (Disable user / remove from Azure Group) |
| **Assign SCIM Role** | **Microsoft Graph API** (Add user to corresponding Azure Group) |
| **Assign Local / Break-Glass Role** | Direct Snowflake SQL (`GRANT ROLE ... TO USER`) |
| **Monitor SCIM Health** | Azure AuditLogs API + Snowflake Integration SQL |

## SCIM API Interactions

### Calling the IdP’s REST API (e.g., Microsoft Graph API for Azure AD)

If corporate security mandates that Azure AD (Entra ID) is the authoritative identity source, your app should call the **Identity Provider's API** instead of Snowflake's API:

```
┌─────────────────┐  1. Graph API (POST/PATCH)   ┌──────────────────┐  2. Native SCIM Push  ┌────────────────┐
│ InterLock App   │ ───────────────────────────► │ Azure AD (Entra) │ ──────────────────► │   Snowflake    │
└─────────────────┘                              └──────────────────┘                      └────────────────┘

```

#### What Your App Can Do Via Microsoft Graph API:

1. **Create User in Azure AD:** `POST https://graph.microsoft.com/v1.0/users`
2. **Assign User to SCIM Group:** `POST https://graph.microsoft.com/v1.0/groups/{groupId}/members/$ref` (Azure then automatically pushes the user to Snowflake).
3. **Edit / Disable User in Azure AD:** `PATCH https://graph.microsoft.com/v1.0/users/{id}` (Set `"accountEnabled": false`).
4. **Delete / Drop User in Azure AD:** `DELETE https://graph.microsoft.com/v1.0/users/{id}` (Triggers an automated SCIM de-provisioning push to Snowflake).

✅ **Key Advantage for Option 2:** This eliminates configuration drift entirely! By editing the user at the identity source (Azure AD), Azure automatically pushes the changes to Snowflake via SCIM, keeping both systems 100% in sync.
