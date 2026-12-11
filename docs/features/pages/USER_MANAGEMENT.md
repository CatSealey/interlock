# User Management & Authentication

## Overview

Complete user lifecycle management with support for different user types, authentication methods, network policies, and automated provisioning/deprovisioning. Seamlessly handles both SSO-integrated and local authentication scenarios.

---

## User Types & Creation

### 1. Standard Users (SSO/SAML)
**Purpose:** End users authenticated via corporate SSO (Azure AD, Okta, etc.)

**Characteristics:**
- Federated identity from external IdP
- No local password in Snowflake
- MFA enforced by IdP
- Cannot directly authenticate to Snowflake (must go through IdP)

**InterLock Setup:**
- Click "User Management" → "Create User"
- Select "Standard User (SSO)"
- Enter corporate email/username
- Assign account roles
- Set federation mapping
- System checks IdP for user existence
- Confirm creation in Snowflake

**Process:**
1. User exists in corporate IdP
2. Configure Snowflake SAML integration
3. User logs into Snowflake via SSO
4. First login creates Snowflake user automatically
5. InterLock assigns roles on first login

**Default Roles:**
- Account roles assigned based on department/group (via SAML attributes)
- Can be overridden manually in InterLock

---

### 2. Service Principals (Automated Access)
**Purpose:** Non-human accounts for automated processes (dbt, Matillion, Tableau, etc.)

**Characteristics:**
- No interactive login
- Authenticated via key pair (PKI) or personal access token (PAT)
- Long-lived credentials with expiration
- Audit logged for all activity
- Network-restricted (optional)

**Key Pair Authentication:**
- Public key stored in Snowflake
- Private key securely generated and delivered
- 90-day default expiration (configurable)
- Rotation required before expiration

**Personal Access Token (PAT):**
- Token-based authentication
- 30-day to 1-year lifetime
- Can be rotated without key pair replacement
- Easier for short-lived integrations

**InterLock Setup:**

**Option A: Create with Auto-Generated Key Pair**
- Click "User Management" → "Create User"
- Select "Service Principal (Key Pair)"
- Enter service name (e.g., "dbt_automation", "tableau_connector")
- Choose key type: RSA_2048, RSA_3072, RSA_4096
- InterLock generates keypair
- Public key stored, private key provided via secure download
- Private key expires in 90 days (notify 30 days before)
- Assign roles and network policies
- Note fingerprint for external systems

**Option B: Create with Personal Access Token**
- Click "User Management" → "Create User"
- Select "Service Principal (PAT)"
- Enter service name
- Select token lifetime (30 days to 1 year)
- InterLock generates token
- Token provided once (cannot be retrieved later)
- Assign roles and network policies
- Schedule renewal before expiration

**Process:**
1. Create service principal in InterLock
2. Authenticate generated credentials
3. Update external system with new credentials
4. Test connectivity
5. Monitor audit logs for usage
6. Rotate credentials before expiration

**Rotation Process:**
- InterLock alerts when expiring (30 days before)
- Generate new key/token
- Update external systems
- Old credential disabled
- Complete cleanup

---

### 3. Admin User (Break-Glass Account)
**Purpose:** Local admin account for emergency access when SSO is unavailable

**Characteristics:**
- Local password authentication (not SSO)
- Mandatory MFA
- Network-restricted (specific IPs only)
- Minimal usage expected
- Fully audited
- Dual approval required for critical actions

**Security Controls:**
- Complex password required (16+ characters, special chars)
- MFA enforced on every login
- Network policy restricts to corporate IPs
- Cannot be used for automated processes
- Requires re-approval every 90 days
- Activity logged per query

**InterLock Setup:**
- Click "User Management" → "Create User"
- Select "Admin User (Break-Glass)"
- Generate strong password (or use provided one)
- Enter MFA device serial/registration
- Define IP whitelist
- Set review frequency (default 90 days)
- Require dual approval from security team
- Issue certificate of creation with password

**Process:**
1. Admin user created with temporary password
2. User logs in, changes password to own secure password
3. Registers MFA device
4. Confirms network restriction
5. User acknowledged for emergency use only
6. Scheduled 90-day reviews

**When To Use:**
- SSO system is down
- Emergency access needed
- Account recovery scenarios

---

### 4. Email-Only User
**Purpose:** Special user for email delivery (support@company, alerts@monitoring)

**Characteristics:**
- No interactive login capability
- Cannot execute queries
- Can only receive emails from Snowflake
- Used for centralized notification inbox

**InterLock Setup:**
- Click "User Management" → "Create User"
- Select "Email-Only User"
- Enter email address
- Confirm email exists and is monitored
- System tests email delivery
- User created in "LOCKED" state

**Process:**
1. Create email-only user
2. Test email delivery from Snowflake
3. Configure alert/monitoring tasks to email this user
4. Verify emails arrive in monitored inbox
5. No password/MFA required

---

### 5. Partner/Contractor User
**Purpose:** Temporary access for external partners with expiration

**Characteristics:**
- Federated if partner has corporate IdP, otherwise local
- Mandatory expiration date (no permanent access)
- Limited role scope (specific databases/schemas)
- Requires business owner approval
- Monitored separately for compliance

**InterLock Setup:**
- Click "User Management" → "Create User"
- Select "Partner/Contractor"
- Enter partner name and company
- Choose auth method (SSO if available, else PAT)
- Select roles and scope (database/schema level)
- Set expiration date
- Require business owner approval
- Add to separate "Partner" group for monitoring
- Configure data lineage for audit

**Process:**
1. Business owner requests partner access
2. Partner details collected
3. Create temporary user in InterLock
4. Send access details to partner
5. Monitor usage throughout engagement
6. Automatic cleanup at expiration date
7. Archive audit logs for contract duration

---

## User Lifecycle Management

### Provisioning Workflow

**Step 1: Access Request**
- Manager requests access for user
- Specifies roles needed and business justification
- InterLock creates approval task

**Step 2: Review & Approval**
- Security/RBAC admin reviews request
- Checks against SOD rules
- Approves or requests changes

**Step 3: User Creation**
- InterLock creates user in Snowflake
- Assigns requested roles
- Applies network policies
- Generates initial credentials (if local auth)

**Step 4: Notification**
- User notified of access grant
- Credentials delivered (if applicable)
- Quick-start guide provided
- First-login instructions sent

**Step 5: Audit Logging**
- User creation logged
- Approval record stored
- Credentials delivery tracked
- First login monitored

### Provisioning Templates

**New Data Engineer:**
- ENGINEER account role
- Access to DEV/STAGING databases
- Warehouse allocation (medium)
- dbt service principal setup
- Network policy (corporate network)

**New Data Analyst:**
- ANALYST account role
- Access to PROD analytics schemas
- Tableau connector setup
- Network policy (corporate + VPN)

**New Finance Contractor:**
- FINANCE_ANALYST account role (limited)
- Access to FINANCE_DB.PUBLISHED only
- 3-month expiration
- IP whitelist (specific office)
- Dual approval required

**DevOps/Automation:**
- SERVICE_PRINCIPAL role
- Access to all automation-related schemas
- Key pair authentication
- PAT fallback token
- Webhook notifications enabled

---

### Deprovisioning Workflow

**Trigger Events:**
- Employee termination
- Department transfer
- Role change
- Access expiration
- Security incident

**Automated Deprovisioning Steps:**

**Step 1: Revocation**
- InterLock identifies all role assignments
- Revokes all roles from user
- Removes from groups
- Disables authentication methods (keys, tokens)

**Step 2: Object Transfer**
- Transfers owned objects to manager/department
- Can keep as archived (frozen state)
- Database ownership transferred to DATA_PLATFORM_MANAGER

**Step 3: Audit Cleanup**
- Disable user login (but keep for history)
- Archive audit logs
- Retain for compliance period
- Block future login attempts

**Step 4: Notification**
- Manager notified of completion
- IT confirmed user cannot access
- Records stored in HR integration (if applicable)

**Step 5: Monitoring**
- Weekly verification that user has no access
- Alert if rogue access is detected
- Clean up failed integrations

**One-Click Deprovisioning:**
- Click "User Management" → "Users"
- Find user to deactivate
- Click "Deactivate User"
- Confirm scope (immediate vs. 30-day notice)
- Execute revocation

---

## Authentication Policies

Authentication policies restrict how users can authenticate to Snowflake.

### Policy Types

**Human Standard Policy**
```
Allowed authentication:
  - Password
  - SAML (SSO)
  - Personal Access Token
  - OAuth

Requires:
  - Dual-factor authentication (optional, not enforced globally)
  - Can be enforced per user

Used for:
  - All standard employees
  - Contractors with corporate access
```

**Human Admin Policy**
```
Allowed authentication:
  - Password only (no SSO allowed for local break-glass)

Requires:
  - Multi-factor authentication (MFA) mandatory
  - Every login must have MFA

Used for:
  - Break-glass emergency accounts
  - Local admin accounts
```

**Service Principals Policy**
```
Allowed authentication:
  - Key pair (PKI)
  - Personal access token

Requires:
  - No: Passwords not allowed
  - No: SAML/OAuth not applicable

Used for:
  - Automated processes
  - Integration accounts
  - Service-to-service communication
```

**Service Principals Legacy Policy** (Temporary)
```
Allowed authentication:
  - Key pair (PKI)
  - Personal access token
  - Password (temporary, deprecated)

Used for:
  - Migration path from old systems
  - Temporary backward compatibility
  - Sunset date must be set
```

**Custom Policies**
- InterLock allows defining custom policies
- Choose allowed auth methods
- Set MFA requirements per method
- Apply to specific roles or users
- Versioning for policy changes

### Applying Policies

**InterLock UI:**
- Click "Security" → "Authentication Policies"
- View all policies
- Edit policy details
- Apply to users/roles
- Set policy as default for new users
- Schedule policy sunset dates

**When Applying:**
- System shows which users affected
- Displays any conflicts (user currently using disallowed auth)
- Grace period before enforcement (30 days default)
- Automatic revocation of non-compliant auth after grace period
- Audit log of all policy applications

---

## Network Policies

Network policies restrict Snowflake access by IP address/CIDR range.

### Policy Scope

**Account-Level Network Policy**
- Applied to all users
- Exception: Service principals often excluded
- IP ranges for corporate network
- VPN gateways (if applicable)

**Role-Level Network Policy**
- Applied to specific account roles
- Example: ANALYST access only from corporate office
- Example: Admin access only from specific IPs
- Example: Service principal access from automation cluster

**User-Level Network Policy**
- Applied to specific users
- Example: Break-glass admin IP-restricted to office building
- Example: Partner contractor restricted to partner office IP
- Example: Remote worker IP list

### Defining Network Policies

**Network Rules Configuration:**

```
Rule Type: INTERNAL
IP Ranges:
  - 10.0.0.0/8 (corporate internal)
  - 192.168.0.0/16 (offices)

Rule Type: VPN
IP Ranges:
  - 100.100.0.0/16 (VPN gateway)

Rule Type: AZURE_PRIVATE_LINK
Endpoint:
  - vpce-12345678.vpce-svc-us-east-1.amazonaws.com

Rule Type: EXTERNAL_PARTNERS
IP Ranges:
  - 203.0.113.0/24 (Partner A office)
  - 198.51.100.0/24 (Partner B office)

Rule Type: SERVICES
IP Ranges:
  - 51.107.0.0/16 (Azure Services)
  - 52.170.0.0/16 (AWS Services)
```

**InterLock UI:**
- Click "Security" → "Network Policies"
- View all rules and their IP ranges
- Create/edit network policies
- Select applicable rules (combine multiple)
- Test IP address against rules
- Assign policies to roles/users
- Track policy change history

**Applying Policies:**
1. Create network rules (reusable across policies)
2. Create network policy (combine rules)
3. Apply policy to users/roles
4. Test with expected source IPs
5. Monitor rejection logs for access attempts

---

## Multi-Factor Authentication (MFA)

### MFA Configuration

**User Registration:**
- User self-registers MFA device (phone, hardware token)
- InterLock prompts during first login
- Backup codes generated and stored securely
- Recovery process if device lost

**MFA Verification:**
- Every login requires MFA challenge
- Timeout: 15 minutes to complete challenge
- Backup codes available if device unavailable
- Admin override available for locked users

**MFA Policies:**
- Can be enforced per authentication policy
- Can be enforced per role
- Can be enforced per user
- Grace period for registration (30 days)
- Audit logs track MFA events

**InterLock MFA Management:**
- Click "Security" → "Multi-Factor Authentication"
- View MFA status by user
- Force MFA re-registration if device compromised
- View backup code usage
- Configure MFA policies
- Reset MFA for locked users (dual approval)

---

## Password Management

### Password Policies

**Requirements:**
- Minimum 8 characters (recommend 12+)
- Mix of upper, lower, numbers, special characters
- Cannot contain username
- Cannot reuse last 5 passwords
- Expiration period (90 days default)

**InterLock UI:**
- Click "Security" → "Password Policies"
- Configure requirements
- Set expiration period
- Configure grace period before enforcement
- Apply to user population
- Monitor compliance

### Password Reset

**User Self-Service:**
- Click "I forgot my password"
- Receive password reset email
- Set new password via link
- New password must meet complexity

**Admin Reset:**
- InterLock admin initiates reset
- Temporary password generated
- Sent to user email
- User prompted to change on next login

**Break-Glass Reset:**
- Account admin executes manual SQL reset
- Requires dual approval
- Audit logged
- User notified of reset

---

## Credential Rotation

### Key Pair Rotation (Service Principals)

**InterLock Process:**
1. Alert notification when 30 days remain
2. Click "User Management" → "Credentials"
3. Select user → "Rotate Credentials"
4. Generate new key pair
5. Download new key
6. Update external system with new public key
7. Test connectivity with new key
8. Old key disabled after 7-day grace period

**Automated Rotation:**
- Can schedule automatic rotation (e.g., every 90 days)
- InterLock generates new key
- Sends new key to integrated systems (if webhook configured)
- Old key disabled
- Fallback to manual update if automation fails

### Personal Access Token Rotation

**Similar Process:**
1. Alert when 10 days remain before expiration
2. Generate new token in InterLock
3. Download/copy new token
4. Update external system
5. Old token disabled at expiration

### SCIM Token Rotation (Automated)

**Special Case for Automated Provisioning:**
- SCIM integration for automated user creation
- Tokens rotated every 4 months automatically
- Old token kept for 2-week grace period
- InterLock coordinates rotation
- Can be sent to email integration automatically
- Detailed in "External Access" section

---

## Onboarding & Offboarding Guides

### Onboarding

**For New Standard Users:**
1. Email received with Snowflake login link
2. First login redirected to SSO
3. User greeted with "Welcome to InterLock"
4. Quick setup: Change password (optional, SSO managed)
5. Confirm roles assigned
6. Link to data catalog
7. Tutorials on available tools
8. Contact info for support

**For Service Principals:**
1. Credentials provided (key pair or PAT)
2. Authentication test in InterLock
3. Sample code snippets for integration
4. Documentation links
5. Webhook configuration (optional)

### Offboarding

**Manager Initiated:**
1. Manager submits offboarding request
2. InterLock shows all access to be revoked
3. Dual approval from security (if needed)
4. Automatic revocation of all roles
5. Object ownership transfer
6. Final audit log snapshot
7. User deactivated

**Employee Initiated (Resignation):**
1. Employee notifies manager
2. Manager submits offboarding
3. Process flows same as above
4. Can expedite to immediate (security incident)

---

## Integration with External Systems

### LDAP/Active Directory
- (If not using SSO) Can sync users from LDAP
- Import user attributes
- Automatic role assignment based on groups
- Password policy inherited from AD

### Azure AD / Okta / Other IdPs
- SSO integration (SAML/OAuth)
- User provisioning (SCIM)
- Group mappings to Snowflake roles
- Attribute mapping for custom fields

### HR Systems (Workday, SuccessFactors)
- Automatic user creation on hire
- Department/cost center transfer
- Automatic offboarding on termination
- Role mapping based on job title

---

## Security Best Practices

1. **Use SSO whenever possible** - Don't rely on local passwords
2. **Enforce MFA** - Especially for privileged roles
3. **Minimal network exposure** - Restrict IPs for sensitive roles
4. **Rotate credentials regularly** - Key pairs every 90 days
5. **Monitor failed logins** - Alert on repeated failures
6. **Audit all user creation** - Track who granted access
7. **Immediate deprovisioning** - Remove access same-day as termination
8. **Dual approval for admins** - Prevent sole rogue admin
9. **Document access decisions** - Business justification required
10. **Regular access reviews** - Quarterly confirmation of active users

---

## Related Features

- **RBAC System:** Roles managed here are assigned to users
- **Authentication Policies:** Control how users authenticate
- **Network Policies:** Control where users can access from
- **User Governance:** Track user lifecycle in SOD/RLS policies
- **Audit & Compliance:** All user actions logged and audited

