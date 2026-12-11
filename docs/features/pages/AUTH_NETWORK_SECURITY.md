# Authentication Policies & Network Security

## Overview

Authentication policies control HOW users authenticate to Snowflake (password, SSO, key pair, etc.). Network policies control WHERE from (IP addresses, networks, private links). Together they form the foundational layer of access control before RBAC/RLS checks.

---

## Authentication Policies

### Purpose & Scope

Authentication policies define:
- Which authentication methods are allowed
- Whether MFA is required
- When authentication method expires
- Who can use which methods

**Applies to:**
- User accounts (SSO, local, service principals)
- SCIM-provisioned users
- Federated identities

**Does NOT control:**
- What users can access (that's RBAC)
- Which schemas/tables visible (that's RLS)

### Policy Types

#### 1. Human Standard Policy

**Purpose:** Regular employees and contractors with corporate SSO

**Allowed Authentication Methods:**
- Password (for local-only scenarios, not recommended with SSO)
- SAML/OAuth (corporate SSO)
- Personal Access Token (for tools/apps)
- OKTA (if configured)

**MFA Configuration:**
- Optional (not enforced policy-wide)
- Can be required per user if sensitivity high

**Session Configuration:**
- Session timeout: 4 hours (default)
- Concurrent sessions: Unlimited
- Session binding: Can use from multiple IPs in same day

**Use Case:**
- 95% of users fall into this category
- Standard data analysts, engineers, managers
- Contractors with corporate email

**InterLock Configuration:**
- Click "Security" → "Authentication Policies"
- View "Human Standard"
- Modify if needed (unlikely)
- Check who's assigned

---

#### 2. Human Admin Policy

**Purpose:** Emergency break-glass accounts and privileged admins

**Allowed Authentication Methods:**
- Password ONLY (local, no SSO bypass)

**MFA Configuration:**
- MANDATORY on every login
- Hardware token preferred
- No bypass or grace period
- Backup codes required

**Session Configuration:**
- Session timeout: 15 minutes (short for security)
- Concurrent sessions: 1 (only one active session at a time)
- Session binding: Cannot roam IPs (must come from same IP)

**Network Restrictions:**
- Typically paired with strict network policy (specific IPs only)
- VPN required

**Password Requirements:**
- 16+ characters (longer than standard)
- Special characters mandatory
- Changed every 60 days (not 90)
- Cannot reuse last 10 passwords

**Use Case:**
- Break-glass emergency accounts
- Local admin accounts
- Super-sensitive escalation access
- Rarely used (2-3 admins in typical organization)

**InterLock Configuration:**
- Click "Security" → "Authentication Policies"
- View "Human Admin"
- Cannot be weakened (system policy)
- Review who's assigned:
  - Should be 1-3 accounts maximum
  - Alert if more users assigned than expected

---

#### 3. Service Principals Policy

**Purpose:** Automated access for integration tools, scripts, etc.

**Allowed Authentication Methods:**
- Key pair (PKI) - RSA 2048/3072/4096
- Personal Access Token (PAT)

**NOT Allowed:**
- Password (no interactive login anyway)
- SAML/OAuth (not applicable for non-human)

**Key Pair Configuration:**
- 90-day expiration (force rotation)
- Fingerprint tracking
- Usage audit logging
- Automatic alerts at 30 days before expiration

**Personal Access Token Configuration:**
- 1-year expiration (typical for integrations)
- Can be extended if needed
- Automatic alerts 30 days before expiration
- One-time display (cannot be re-retrieved)

**Session Configuration:**
- Session timeout: 1 hour (longer than human for automation)
- Concurrent sessions: Unlimited (multiple tools using same principal)
- Session binding: None (can use from anywhere)

**Use Case:**
- dbt Cloud → Snowflake
- Tableau → Snowflake
- Matillion → Snowflake
- Data pipelines
- Any automated access

**InterLock Configuration:**
- Click "Security" → "Authentication Policies"
- View "Service Principals"
- Review assigned accounts
- Check credential rotation status
- Alert on approaching expiration

---

#### 4. Service Principals Legacy Policy

**Purpose:** Temporary backward compatibility during migrations

**Allowed Authentication Methods:**
- Key pair (PKI)
- Personal Access Token (PAT)
- Password (deprecated, temporary only)

**When Used:**
- Migrating from old systems that used passwords for automation
- Temporary bridge to new methods
- MUST have sunset date (typically 6 months)

**InterLock Configuration:**
- Click "Security" → "Authentication Policies"
- View "Service Principals Legacy"
- Check sunset date
- Monitor for accounts still on this policy
- Alert if approaching sunset
- Force migration to modern policy

**Migration Process:**
1. Create new service principal with PAT/key pair
2. Update external system with new credentials
3. Test thoroughly
4. Disable password authentication
5. Move account to standard Service Principals policy
6. Retire legacy policy after grace period

---

#### 5. Custom Policies

**Purpose:** Policies tailored to specific requirements

**Examples:**

**Healthcare Custom Policy:**
- MFA mandatory
- Password required (for local break-glass)
- Session timeout: 30 minutes (PHI sensitivity)
- Session binding: Cannot move between networks
- Audit logging: Every access logged
- Applies to: All users accessing patient data

**Partner Access Policy:**
- Limited auth methods (key pair only, no passwords)
- 90-day expiration (contractors)
- Session timeout: 1 hour
- Cannot use from company network (must be external)
- Applies to: All partner accounts

**Finance Trading Policy:**
- Dual authentication (password + hardware token MFA)
- Session timeout: 5 minutes (critical role)
- IP binding: Specific trading floor IPs only
- Transaction logging: Every query logged
- Applies to: TRADER and APPROVER roles

**InterLock Configuration:**
- Click "Security" → "Authentication Policies"
- Click "Create New Policy"
- Define:
  - Policy name and description
  - Allowed authentication methods
  - MFA requirement (optional, required per-method)
  - Session settings (timeout, concurrency)
  - Password requirements (if passwords allowed)
  - Credential expiration
  - Who to assign to
- Test on small user group
- Roll out to broader population

---

### Applying Policies to Users

**InterLock UI:**
- Click "User Management" → "Users"
- Select user
- Click "Edit" → "Authentication Policy"
- Choose policy from dropdown
- Apply
- Notification sent to user of change

**Bulk Application:**
- Select multiple users
- Bulk "Set Authentication Policy"
- Choose policy
- Review scope (how many affected)
- Apply

**Grace Period:**
- When changing policy to more restrictive
- InterLock offers 30-day grace period
- After grace period:
  - Non-compliant auth methods disabled
  - User must re-authenticate with compliant method
  - Notification emails sent (7 days before, then daily countdown)

---

## Network Policies

### Purpose & Scope

Network policies restrict Snowflake access by network location (IP address, CIDR ranges, private link endpoints).

**Controls:**
- Where users can login from
- Which networks can access
- Bypass for certain systems (if configured)

**Does NOT control:**
- What users can access (that's RBAC)

---

### Network Policy Types

#### 1. Corporate Network Policy

**Purpose:** Restrict access to internal/office networks

**Allowed Networks:**
- Corporate IP ranges (e.g., 10.0.0.0/8)
- Office locations (e.g., 203.0.113.0/24)
- VPN gateways (e.g., 100.100.0.0/16)
- Hybrid work (home office IP ranges if tracked)

**Denied Networks:**
- Everything else (public internet)

**Applies To:**
- All standard employees
- Service principals (optional, usually excluded)

**InterLock Configuration:**
- Click "Security" → "Network Policies"
- View "Corporate Network"
- Defined IP ranges:
  - Add office locations (provide CIDR)
  - Add VPN gateways (provide endpoint)
  - Add data centers (if applicable)
- Apply to: "All Standard Users"
- Test: Enter test IP → Shows allowed/denied

**Exceptions:**
- Remote workers: Add home IP range if static, else use VPN
- Partners: Excluded from this policy (separate policy)
- Service principals: Often excluded (run from automation platforms)

---

#### 2. Admin-Only Network Policy

**Purpose:** Restrict admin/sensitive access to specific locations

**Allowed Networks:**
- Single office building (specific IP range)
- Secure network segment
- VPN to specific gateway
- Private link only (no public internet)

**Applies To:**
- Break-glass admin accounts
- ACCOUNTADMIN-assigned users
- Data governance admins

**InterLock Configuration:**
- Click "Security" → "Network Policies"
- View "Admin Network"
- Typically 1-2 IP ranges (office locations with security desk)
- Apply to: ACCOUNTADMIN role
- Very strict (change requires approval)

**Testing:**
- Admin must test login from approved IP
- Confirm locked out from other locations
- Test VPN access if applicable

---

#### 3. Partner Network Policy

**Purpose:** Restrict partner/contractor access to partner networks (NOT company)

**Principle:** "Partners must access from their own network, not company network"
- Prevents data exfiltration
- Prevents exposure of company network topology
- Simpler to remove access (single IP range to delete)

**Allowed Networks:**
- Partner office IP ranges only
- Partner VPN (if applicable)
- Exclude company networks entirely

**Applies To:**
- All partner/contractor accounts
- Partner service principals

**InterLock Configuration:**
- Click "Security" → "Network Policies"
- Create "Partner Network Policy"
- Enter partner office IP range
- Apply to: Specific partner user(s)
- Document why (which partner, contract details)
- Automatically expire at contract end date

---

#### 4. Azure Private Link Policy

**Purpose:** Restrict access to company's Azure private link endpoint (zero-trust)

**When Used:**
- Organization uses Azure Private Link for Snowflake
- Ensures all traffic stays on private network (no public internet)
- Can disable public internet access entirely

**Allowed Networks:**
- Azure private endpoint only
- No IP-based access allowed

**Applies To:**
- All users in zero-trust organization
- Service principals

**InterLock Configuration:**
- Click "Security" → "Network Policies"
- View "Azure Private Link"
- Enter private endpoint details
- Can be enforced account-wide
- Users must configure client to use private link
- Test from client to confirm working

---

#### 5. Custom Network Policies

**Purpose:** Specific use cases and scenarios

**Examples:**

**Remote Work Policy:**
- Allows: VPN from home networks
- Allows: Specific home IP ranges (if tracked)
- Allows: Mobile hotspot from trusted devices
- Applies to: Remote workers (specific users)

**Third-Party Auditor Policy:**
- Allows: Auditor office IP only
- Duration: 2 weeks (audit period)
- Expires: Auto-disables after audit
- Applies to: Specific auditor account

**Development Environment Policy:**
- Allows: Developer laptops (dynamic IPs, tracked via VPN)
- Allows: CI/CD platform IPs (GitHub, GitLab)
- Applies to: DEV environment service principals
- Different rules than PROD

**On-Call Support Policy:**
- Allows: Support team office during business hours
- Allows: On-call mobile access (via VPN) after hours
- Applies to: Support team members
- Time-based (business hours vs on-call)

**InterLock Configuration:**
- Click "Security" → "Network Policies"
- Click "Create New Policy"
- Define:
  - Policy name
  - Description
  - Allowed networks (add multiple CIDR blocks)
  - Denied networks (optional, explicit block list)
  - Time-based rules (if applicable)
  - Expiration date (if temporary)
  - Apply to: Users/roles/service principals
- Test with provided IP tester

---

### Network Rules vs Network Policies

**Network Rules** (reusable collections of IPs)
- CORPORATE_OFFICE_IPS: 10.0.0.0/8, 10.1.1.0/24
- VPN_GATEWAY_ENDO: 100.100.0.0/16
- AZURE_PRIVATE_LINK: [endpoint]
- PARTNER_A_IPS: 203.0.113.0/24

**Network Policies** (apply rules to users)
- Policy = Corporate Rule + VPN Rule (for all employees)
- Policy = Admin Rule ONLY (for admins)
- Policy = Partner A Rule (for partner users)

**InterLock UI:**
- Rules defined under "Network Rules"
- Policies defined under "Network Policies"
- Policies reference rules
- Can reuse rules across policies

---

### Testing Network Policies

**InterLock Provides IP Tester:**
- Click "Security" → "Network Policies"
- Select policy
- Click "Test IP"
- Enter test IP address
- Shows: Allowed or Denied
- If denied, shows which rule blocked it

**Real-World Testing:**
1. User login from different location
2. Verify access allowed/blocked as expected
3. If blocked unexpectedly, check network policy
4. Add IP range if legitimate use case
5. Test again

**Troubleshooting:**
- User says "I can't access from home"
  - Check: Is home on approved IP list?
  - Solution: Add home IP or require VPN
- User says "I can access from everywhere"
  - Check: Is network policy actually applied?
  - Solution: Verify policy applied to user
- Admin accidentally locked out
  - Solution: Temporarily relax policy from different location
  - Permanent fix: Admin login from office

---

## Combining Authentication + Network Policies

### Example Configurations

**Standard Employee:**
- Authentication: Human Standard (SSO + MFA optional)
- Network: Corporate Network (office + VPN)
- Result: Can login from office or VPN, SSO-authenticated

**Break-Glass Admin:**
- Authentication: Human Admin (password + mandatory MFA)
- Network: Admin Network (specific office only)
- Result: Can only login from secure office building with MFA

**Service Principal (dbt):**
- Authentication: Service Principals (key pair)
- Network: None (automation runs from any network)
- Result: Key pair authenticated, no network restrictions

**Partner Contractor:**
- Authentication: Human Standard (PAT, no SSO)
- Network: Partner Network (partner office only)
- Result: Can only login from partner office with token auth

**Data Analyst:**
- Authentication: Human Standard (SSO + MFA required)
- Network: Corporate Network + Remote (VPN)
- Result: Can login from office or home (via VPN) with SSO + MFA

---

## Monitoring Authentication & Network Access

### Access Denied Alerts

**Scenarios:**
1. User tries to login from blocked IP
2. User tries to use blocked authentication method
3. Session expires mid-query
4. MFA attempt fails

**InterLock Monitoring:**
- Click "Monitoring" → "Authentication & Access"
- View:
  - Failed login attempts (chart by reason)
  - IP blocking events
  - Authentication method rejections
  - MFA failures
  - Session timeout events

**Alert Thresholds:**
- Alert on 5+ failed logins in 1 hour (potential attack)
- Alert on repeated IP rejections (possible attack)
- Alert on MFA failures (user locked out?)

### Compliance Reporting

**InterLock Reports:**
- "Authentication Policy Compliance"
  - Show users on each policy
  - Flag if >3 months on legacy policy
  - Compliance score
- "Network Policy Effectiveness"
  - Show IP blocks by policy
  - Track policy changes
  - Location trends
- "High-Risk Access"
  - Admin logins (who, when, from where)
  - Privilege escalation attempts
  - After-hours access patterns

---

## Best Practices

### Authentication Policies
1. **Default to Human Standard** for regular users
2. **Require MFA for admins** (Human Admin policy)
3. **Restrict service principals** to key pair/PAT (no passwords)
4. **Set short expiration** for contractor credentials (90 days)
5. **No exceptions to break-glass policy** (it exists for a reason)
6. **Regular audits** of policy assignments

### Network Policies
1. **Enforce corporate network** for all employees
2. **Use VPN** for remote access (don't whitelist home IPs)
3. **Restrict admins** to specific locations
4. **Lock partners** to their network (not yours)
5. **Service principals** usually don't need network restrictions (run from approved automation)
6. **Test regularly** - verify policies working as expected
7. **Document IP ranges** - keep network rules up-to-date

### Combined
1. **Assume breach:** Security controls should work together
2. **Defense in depth:** Don't rely on one policy
3. **Principle of least privilege:** Most users get standard policies
4. **Time-limit access:** Contractors/temp access expires automatically
5. **Audit everything:** Track logins, policy changes, rejections
6. **Regular reviews:** Quarterly check who's assigned to which policies

---

## Migration from Existing Setups

### Assessing Current State

**InterLock Assessment:**
- Click "Security" → "Authentication" → "Assess Current State"
- App scans:
  - Current login patterns (most common locations)
  - Existing password policies
  - MFA usage
  - SAML/SSO configuration status
- Generates report:
  - Recommendation for auth policies
  - Recommendation for network policies
  - Gap analysis (what's missing)

### Phased Rollout

**Phase 1: Baseline (Months 1-2)**
- Enable audit logging (no enforcement yet)
- Implement loose policies (capture current patterns)
- Identify admin accounts
- Test with pilot group

**Phase 2: Tighten (Months 2-3)**
- Implement standard policies with grace period
- Enforce admins on Human Admin policy
- Move service principals to PAT/key pair
- Train users on MFA

**Phase 3: Enforce (Months 3-4)**
- Move users from grace period to enforcement
- Disable legacy auth methods
- Monitor for access issues
- Support users during transition

**Phase 4: Optimize (Months 4+)**
- Fine-tune based on observed patterns
- Add conditional rules (time-based, behavior-based)
- Continuous monitoring and improvement

---

## Related Features

- **User Management:** Policies applied to users and service principals
- **RBAC System:** Works alongside access control (authentication gets you in, RBAC says what you can do)
- **Monitoring:** Authentication attempts logged and monitored
- **External Access:** Network policies for outbound access

