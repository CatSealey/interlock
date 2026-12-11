# Governance Health Checks & System Status

## Overview

Governance Health Checks provide automated validation that your data-platform governance system is working correctly, policies are being enforced, and there are no gaps in coverage or configuration.

---

## Pre-Built Health Checks

### 1. RBAC Configuration Validation

**Checks:**
- All databases registered as "managed" actually exist
- Access hierarchy is consistent (no circular dependencies)
- Access privilege definitions are complete (all levels defined)
- Account roles have proper role hierarchy

**Status Indicators:**
- ✓ PASS: All databases exist and are properly configured
- ⚠ WARNING: Configuration mismatch (e.g., database marked managed but doesn't exist)
- ✗ FAIL: Critical configuration error

**InterLock UI:**
- Click "Governance" → "Health Checks" → "RBAC Configuration"
- View:
  - Overall health score (0-100%)
  - Specific issues found
  - Remediation recommendations
- Fix directly from InterLock or export for manual fix

---

### 2. Role Assignment Coverage

**Checks:**
- All active users have at least one account role assigned
- Contractor/partner users have expiration dates set
- No orphaned roles (roles with no users assigned)
- Role assignment documentation is complete

**Status Indicators:**
- ✓ PASS: All users properly assigned, documentation complete
- ⚠ WARNING: Some users missing roles, or incomplete documentation
- ✗ FAIL: Users without any role assignment

**InterLock UI:**
- Click "Governance" → "Health Checks" → "User Coverage"
- View:
  - Total users: 245
  - Users with roles: 243 (99.2%)
  - Users missing roles: 2 (contractors on leave?)
  - Expiring contractors: 3 (action needed)

**Auto-Fix Available:**
- Click "Review Users Without Roles"
- See employee on leave, terminated, or awaiting assignment
- Assign role or mark as inactive

---

### 3. Sensitive Data Classification

**Checks:**
- All tables with PII/sensitive data are identified
- Sensitive tables have RLS policies or data masking
- Access to sensitive data is logged and monitored
- Sensitive object list is current (not stale)

**Status Indicators:**
- ✓ PASS: All sensitive data classified and protected
- ⚠ WARNING: Some sensitive data missing classification
- ✗ FAIL: Unprotected sensitive data detected

**InterLock UI:**
- Click "Data Governance" → "Sensitive Data"
- View:
  - Data classification coverage: 87%
  - Tables with PII: 12
  - Tables with RLS protection: 12 (100%)
  - Tables with masking: 4 (additional layer)
  - Unclassified sensitive tables: 2 (needs review)

---

### 4. Monitoring & Alert Configuration

**Checks:**
- Monitoring enabled for critical areas (RBAC drift, task failures)
- Alert notifications configured (Slack, email, etc.)
- Monitoring tasks running successfully
- Recent alerts have been resolved

**Status Indicators:**
- ✓ PASS: All monitoring active and alerts configured
- ⚠ WARNING: Monitoring enabled but not all alerts configured
- ✗ FAIL: Critical monitoring disabled

**InterLock UI:**
- Click "Monitoring" → "Health Check"
- View:
  - RBAC Drift Detection: ✓ Running (last run 2026-06-05 06:00 UTC)
  - Task Monitoring: ✓ Running (last check 2026-06-05 10:15 UTC)
  - Alert Monitoring: ✓ Running (last check 2026-06-05 10:30 UTC)
  - Ingestion Monitoring: ✗ Disabled (warning: no ingestion monitoring)
  - Slack Integration: ✓ Connected (last message 2026-06-05 09:45)
  - Email Alerts: ✓ Configured (ops@company.com)

---

### 5. Access Control Drift

**Checks:**
- Expected RBAC model matches actual Snowflake state
- No rogue grants outside the control tables
- All database roles properly created
- All required privileges granted

**Status Indicators:**
- ✓ PASS: Perfect alignment between model and actual state
- ⚠ WARNING: Minor drift detected (e.g., stale roles, pending changes)
- ✗ FAIL: Significant drift (roles missing, unauthorized grants)

**InterLock UI:**
- Click "Governance" → "Drift Status"
- View summary:
  - Expected roles: 340
  - Actual roles: 338
  - Missing roles: 2 (SC__FINANCE__READER, SC__SALES__OWNER)
  - Stale roles: 0
  - Rogue grants: 0
- Click to view details and remediate

---

### 6. Active Administrator Accounts

**Checks:**
- ACCOUNTADMIN role assigned to minimum needed people
- Break-glass admin accounts exist but rarely used
- All admin actions are logged and auditable
- Admin access hasn't been proliferated unexpectedly

**Status Indicators:**
- ✓ PASS: Limited admin access, proper controls in place
- ⚠ WARNING: More admins than recommended
- ✗ FAIL: Too many admins, inadequate logging

**InterLock UI:**
- Click "Security" → "Admin Accounts"
- View:
  - ACCOUNTADMIN users: 3 (threshold: ≤4)
  - Break-glass admin: 1 (last used: 45 days ago)
  - Recent admin activity: 12 logins in past week (expected)
  - Admin activity logged: ✓ Yes

---

### 7. Future Grants Consistency

**Checks:**
- Snowflake FUTURE GRANTS match configuration model
- New tables created in managed schemas get proper default access
- No accidental over-granting of future permissions

**Details:**
- Some roles can grant permissions on objects created in the future
- These "future grants" should match the access control model
- If changed outside the system, new objects might get wrong access

**Status Indicators:**
- ✓ PASS: Future grants align with model
- ⚠ WARNING: Some future grants don't match model
- ✗ FAIL: Significant future grant drift

**InterLock UI:**
- Click "Governance" → "Future Grants Check"
- View for each schema:
  - Expected future grants
  - Actual future grants in Snowflake
  - Mismatches detected
  - Remediation available

---

### 8. Authentication Policy Compliance

**Checks:**
- Users are on appropriate authentication policies
- MFA requirement is met
- No users on deprecated authentication methods
- Key pair/token expiration is tracked

**Status Indicators:**
- ✓ PASS: All users on current policies, MFA where required
- ⚠ WARNING: Some users on legacy policies, grace period active
- ✗ FAIL: Expired credentials, unauthorized auth methods

**InterLock UI:**
- Click "Security" → "Authentication Health"
- View:
  - Policy compliance: 98%
  - Users on Human Standard: 240
  - Users on Service Principals: 5
  - Users on legacy policies: 0 (all migrated)
  - MFA enabled: 240/245 (98%)
  - Credentials expiring in 30 days: 2 (dbt key, tableau token)

---

### 9. Network Policy Effectiveness

**Checks:**
- Network policies are applied to appropriate roles
- IP ranges in use are documented
- Partner access is properly restricted
- Access attempts from unauthorized networks are blocked

**Status Indicators:**
- ✓ PASS: Network policies configured and enforced
- ⚠ WARNING: Some roles missing network policies
- ✗ FAIL: Network policies not enforced or misconfigured

**InterLock UI:**
- Click "Security" → "Network Policy Health"
- View:
  - Roles with network policies: 15/18
  - Partner access properly restricted: ✓ Yes
  - Blocked access attempts (past 7 days): 0
  - IP ranges documented: 12/12
  - Ranges recently changed: None

---

### 10. Data Retention & Archival

**Checks:**
- Audit logs retained per policy
- Old data properly archived
- Compliance logs preserved
- Disaster recovery backups current

**Status Indicators:**
- ✓ PASS: All retention policies met
- ⚠ WARNING: Some logs approaching expiration
- ✗ FAIL: Data retention violation (logs purged too early)

**InterLock UI:**
- Click "Operations" → "Data Retention Health"
- View:
  - Audit log retention: 730 days (configured) ✓
  - Query history available: Back to 2025-12-06 (180 days) ✓
  - Last backup: 2026-06-04 23:47 UTC (recent) ✓
  - Backup retention: 90 days (current backup will expire 2026-09-03)

---

## Health Score & Dashboard

**Overall Governance Health Score: 92/100**

```
RBAC Configuration ................ 100/100 ✓
User Coverage ...................... 99/100 ⚠ (2 users missing roles)
Sensitive Data Protection .......... 87/100 ⚠ (2 tables unclassified)
Monitoring & Alerts ............... 95/100 ⚠ (ingestion monitoring disabled)
Access Control Drift ............... 99/100 ⚠ (2 stale roles detected)
Admin Account Management .......... 100/100 ✓
Future Grants Consistency ......... 100/100 ✓
Authentication Compliance ......... 98/100 ⚠ (2 tokens expiring soon)
Network Policy Effectiveness ..... 100/100 ✓
Data Retention & Compliance ....... 100/100 ✓
────────────────────────────────
OVERALL HEALTH SCORE: 92/100 (GOOD)
```

**Recommended Actions:**
1. Assign roles to 2 inactive users or mark as terminated
2. Classify 2 remaining sensitive data tables
3. Renew 2 expiring tokens before deadline
4. Investigate 2 stale roles (can be removed?)

---

## Automated Remediation

**InterLock can auto-fix some issues:**

**Auto-Fixable:**
- Remove stale roles (after confirmation)
- Renew expiring credentials
- Re-sync RBAC to match control tables
- Enable missing monitoring

**Requires Manual Review:**
- User role assignments (might be intentional)
- Sensitive data classification (requires data owner input)
- Future grant changes (might be intentional)
- Authentication policy changes (might be policy update)

**InterLock UI:**
- Review each finding
- Click "Auto-Fix" for simple items (after confirmation)
- Click "Create Ticket" to assign work to team
- Track remediation progress

---

## Health Check Schedule

**Automatic Runs:**
- Daily: Configuration validation, user coverage, monitoring status
- Weekly: RBAC drift, SoD violations, sensitive data protection
- Monthly: Future grants, authentication policies, comprehensive audit

**Manual Runs:**
- Click "Run Health Check Now" to run on-demand
- Useful after major changes or before audits

---

## Health Check Reports

**Available Reports:**
- Weekly Health Summary (email)
- Monthly Comprehensive Audit (PDF)
- Pre-Audit Compliance Report (for external audits)
- Executive Dashboard (high-level overview)

**Configure:**
- Click "Settings" → "Health Check Reports"
- Choose recipients
- Choose frequency (weekly, monthly, quarterly)
- Download formats (PDF, HTML, CSV)

---

## Related Features

- **RBAC System:** Core system being validated
- **Monitoring:** Alerts on health issues
- **User Management:** User coverage validation
- **Data Governance:** Sensitive data protection checks
- **Compliance:** Evidence for audit compliance