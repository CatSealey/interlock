# Segregation of Duties (SoD) Enforcement

## Overview

Segregation of Duties (SoD) is a security principle that prevents any single person from having the power to authorize, record, and reconcile the same transaction. By separating incompatible roles, organizations reduce fraud risk and maintain proper checks and balances.

---

## Purpose & Importance

**Why SoD matters:**
- **Fraud Prevention:** One person cannot complete unauthorized transactions alone
- **Error Detection:** Separating approval/execution roles catches mistakes
- **Regulatory Compliance:** Required in regulated industries (finance, healthcare, government)
- **Accountability:** Clear separation of responsibilities

**Typical SoD Conflicts:**
- **Finance:** Trader cannot approve their own trades; approver cannot execute trades
- **Accounts:** Accountant cannot both authorize and record payments
- **Healthcare:** Prescriber cannot administer their own medications
- **Supply Chain:** Purchaser cannot approve their own invoices
- **Data:** Data analyst cannot also perform data audits (would hide their own misuse)

---

## Identifying SoD Conflicts

### Step 1: Map Incompatible Roles

**Questions to ask:**
- Which roles involve creating/modifying transactions?
- Which roles involve approving/authorizing those transactions?
- Which roles involve auditing/reconciling?
- Could one person misuse combined access?

**Common Conflict Patterns:**

**Pattern 1: Create vs. Approve**
- CREATE_TRANSACTION + APPROVE_TRANSACTION (incompatible)
- Example: Invoice preparer + Invoice approver

**Pattern 2: Record vs. Reconcile**
- RECORD_TRANSACTION + AUDIT_TRANSACTION (incompatible)
- Example: Payment maker + Payment auditor

**Pattern 3: Setup vs. Execution**
- CONFIGURE_SYSTEM + EXECUTE_SYSTEM (incompatible)
- Example: Access admin + Access user

**Pattern 4: Owner vs. Reviewer**
- OWNER + REVIEWER (sometimes incompatible)
- Example: Department head cannot audit their own department

### Step 2: Define Conflict Rules

**InterLock UI:**
- Click "Governance" → "Segregation of Duties"
- Click "Define Conflicts"
- Add rule:
  - Role A: TRADER
  - Role B: TRADE_APPROVER
  - Risk Level: CRITICAL
  - Reason: "One person cannot execute and approve own trades"
  - Approval Required?: Yes (allow exceptions with approval)

**Risk Levels:**
- **CRITICAL:** Absolute violation, no exceptions
  - Example: ACCOUNTANT + AUDITOR (fraudulent)
  - Action: Prevent assignment, alert on violation
- **HIGH:** Violation allowed with dual approval and business justification
  - Example: TRADER + TRADER_APPROVER (small firms only)
  - Action: Alert on assignment, require sign-off every 90 days
- **MEDIUM:** Violation monitored but allowed
  - Example: DATA_ANALYST + DATA_STEWARD (can overlap with controls)
  - Action: Log, report quarterly, monitor activity

---

## Detecting SoD Violations

### Automated Detection

**InterLock scans continuously for:**

1. **Direct Conflicts:** User has both TRADER and TRADE_APPROVER roles
2. **Indirect Conflicts:** User has Role A, Role A inherits Role B, Role B conflicts with Role C (which user also has)
3. **Nested Conflicts:** Through multiple inheritance levels

**InterLock UI:**
- Click "Governance" → "SoD Compliance"
- View compliance status:
  - ✓ COMPLIANT (no conflicts detected)
  - ⚠ WARNING (conflict detected, exception approved)
  - ✗ VIOLATION (conflict detected, no exception)
- Filter by:
  - User
  - Conflict type
  - Risk level
  - Time period

### Violation Alert Examples

**Alert: CRITICAL Violation**
```
⛔ SEGREGATION OF DUTIES VIOLATION
User: JOHN_TRADER
Roles: TRADER, TRADE_APPROVER
Conflict: CRITICAL - Users cannot hold both trading and approval roles
Risk: User can execute and approve their own trades
Action Required: Remove one role immediately
```

**Alert: HIGH Violation with Exception**
```
⚠ SEGREGATION OF DUTIES EXCEPTION
User: MARY_FINANCE
Roles: INVOICE_PREPARER, INVOICE_APPROVER
Conflict: HIGH - Normally incompatible
Exception: Approved by CFO on 2026-06-01, expires 2026-09-01
Reason: "Small company needs flexibility, compensated by CFO oversight"
Review Date: 2026-08-15 (30 days before expiration)
```

---

## Prevention & Enforcement

### Preventing SoD Violations at Assignment Time

When an administrator tries to grant a user a role:

**InterLock Flow:**
1. Administrator selects user and new role
2. InterLock checks all existing roles for conflicts
3. If conflict detected:
   - Display conflict details
   - Block assignment (if CRITICAL)
   - Require exception request (if HIGH/MEDIUM)
4. If exception required:
   - Show exception form
   - Submit to compliance for approval
   - Assign only after approval
   - Schedule review/expiration

**User Interface Example:**
```
Assign Role to User: JOHN_TRADER

Current Roles: TRADER

Attempting to assign: TRADE_APPROVER

⚠ CONFLICT DETECTED
Risk Level: CRITICAL

This role combination is not permitted.
TRADER and TRADE_APPROVER cannot be held by the same user.

Options:
☐ Request Exception (requires business justification + dual approval)
☐ Assign Different Role
☐ Cancel
```

### Break-Glass Exceptions

**When exceptions are necessary:**

Limited circumstances where SoD conflicts are unavoidable:
- Small organizations (fewer people than roles)
- Temporary coverage during emergencies
- Specific business models requiring flexibility

**Exception Process:**

1. **Request Exception**
   - Click "Request SoD Exception"
   - Justify business need
   - Specify duration (must have end date)
   - Request approval

2. **Approval Workflow**
   - Requires dual approval (not just one person)
   - Requires business owner + compliance officer approval
   - Documented with full justification

3. **Active Monitoring During Exception**
   - Increased audit logging
   - Weekly review by compliance
   - Escalation if suspicious activity detected
   - Automatic revocation at expiration date

4. **Documentation**
   - Full audit trail of approval
   - Justification stored permanently
   - Activity logs retained
   - Compliance report evidence

**InterLock Exception Form:**
```
SoD EXCEPTION REQUEST

User: MARY_FINANCE
Conflicting Roles: INVOICE_PREPARER + INVOICE_APPROVER
Risk Level: HIGH

Business Justification:
"Small office opening, need 6 months coverage until new hire onboards"

Duration: 2026-06-01 to 2026-09-01

Approvals Required:
☐ Department Head (CFO_USER)
☐ Compliance Officer (COMPLIANCE_OFFICER)
☐ Security Review (SECURITY_ADMIN)

Additional Controls:
☐ Dual-approve all transactions over $10,000
☐ Weekly audit of all transactions
☐ No invoice approval without CFO review

Status: Pending Approval
```

---

## Monitoring & Reporting

### SoD Dashboard

**InterLock UI:**
- Click "Governance" → "SoD Compliance Dashboard"
- View at-a-glance:
  - Total users: 250
  - Compliant: 245 (98%)
  - Violations: 3 (1.2%)
  - Exceptions (approved): 2 (0.8%)
  - Conflicts by risk level (pie chart)

### Compliance Reports

**Pre-built Reports:**

**1. SoD Violations Report**
- All SoD conflicts detected
- Severity level
- Time detected
- Recommended action
- Current status

**2. SoD Exception Report**
- All active exceptions
- Approval dates
- Expiration dates
- Review dates coming due
- Justification summary

**3. SoD Change Log**
- All role assignment changes
- Conflicts detected (allowed/rejected)
- Exceptions approved/rejected
- Compliance trend over time

**4. User Access Summary**
- Each user's roles
- Any conflicts (highlighted)
- Any exceptions (noted with approval date)
- Activity levels in conflicting roles

### Activity Monitoring During Exceptions

**For users with approved exceptions:**
- All transactions logged (extra detail)
- Weekly activity summary to compliance
- Alert on activity inconsistent with normal patterns
- Automated weekly email to compliance/approvers

**Example Activity Log:**
```
Exception: INVOICE_PREPARER + INVOICE_APPROVER
User: MARY_FINANCE
Week of June 3-9, 2026

Invoices Prepared: 47
Invoices Approved: 45 (matching)
Invoices >$50K Prepared: 3
Invoices >$50K Approved: 1 (requires CFO countersign: ✓ PRESENT)

Anomalies: None
Status: Compliant ✓
```

---

## Sector-Specific SoD Rules

### Finance Sector
- Trader ↔ Trade Approver (CRITICAL)
- Invoice Preparer ↔ Invoice Approver (HIGH)
- Payment Maker ↔ Payment Auditor (HIGH)
- Cash Manager ↔ Bank Reconciler (HIGH)

### Healthcare Sector
- Prescriber ↔ Dispenser (CRITICAL)
- Service Provider ↔ Service Biller (HIGH)
- Clinical Decision Maker ↔ Audit Reviewer (MEDIUM)

### Manufacturing/Retail
- Purchaser ↔ Invoice Approver (HIGH)
- Inventory Manager ↔ Inventory Auditor (MEDIUM)
- Price Setter ↔ Discount Approver (MEDIUM)

### Government/Public Sector
- Grant Maker ↔ Grant Auditor (CRITICAL)
- Policy Developer ↔ Policy Reviewer (HIGH)
- Procurement Officer ↔ Procurement Approver (HIGH)

---

## Best Practices

1. **Define conflicts explicitly** - Don't assume; document all incompatible pairs
2. **Use risk levels appropriately** - CRITICAL for fraud risks, HIGH for detectable risks, MEDIUM for audit trails
3. **Document exceptions thoroughly** - Future auditors will want to understand why
4. **Regular review** - Quarterly audit of active exceptions and compliance status
5. **Monitoring during exceptions** - Increased vigilance when controls are relaxed
6. **Automatic expiration** - No permanent exceptions; set hard end dates
7. **Prompt removal** - When exception expires or employee leaves, immediately revoke role
8. **Training** - Users understand why roles are separated

---

## Integration with RBAC System

**How SoD integrates with RBAC:**

**When defining access matrix (RBAC):**
- Check SoD conflicts before granting roles
- InterLock prevents invalid configurations

**When reviewing RBAC drift:**
- SoD violations flagged as high-priority drift
- Drift report recommends SoD remediation

**When creating access request:**
- Conflict detection built into approval workflow
- Compliance approver notified of conflicts

---

## Related Features

- **RBAC System:** Role assignment that respects SoD rules
- **User Management:** Assign/remove roles while checking SoD
- **Monitoring:** Track SoD compliance continuously
- **Audit & Compliance:** Report on SoD exceptions and violations
- **Governance Guides:** Sector-specific SoD templates

