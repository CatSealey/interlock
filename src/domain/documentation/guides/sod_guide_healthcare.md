# Segregation of Duties Implementation Guide

**Healthcare Edition:** Clinical · Finance · HR · IT · Procurement  
**Version 1.3** | For Internal & Client Use  
**Prepared by** Cat Sealey – InterWorks – May 2026

---

## What is Segregation of Duties?

Segregation of Duties (SoD) is a foundational internal control that prevents a single individual from holding enough system access to initiate, authorise, and complete a high-risk process without independent oversight.

The principle exists because many fraud, error, and data integrity scenarios require control over more than one step in a process. By dividing those steps between different people or roles, no single actor can abuse the process undetected.

### The Core Idea

**Without SoD:**
1. Person A can create a supplier
2. Person A can raise invoices to that supplier
3. Person A can approve payment of those invoices
4. Person A receives the funds — with no other person needing to be involved

**With SoD:**
Steps 1 and 3 cannot be held by the same person. Fraud requires conspiracy.

### Why SoD is Especially Important in Healthcare

Healthcare organisations face a distinctive combination of SoD risks not found in most other sectors:

| Risk Area | Healthcare-Specific Concern |
|---|---|
| **Patient data access** | Clinical and administrative roles may overlap, creating opportunities for inappropriate access to patient records without clinical need |
| **Prescription & dispensing** | A clinician who can both prescribe and dispense controlled drugs presents serious regulatory and patient safety risk |
| **Procurement fraud** | High-value medical equipment procurement is a target; vendor creation and payment approval must be separated |
| **Payroll manipulation** | Staff rostering, bank staff approval, and payroll processing must not be held by same person |
| **Billing & coding fraud** | Ability to create, submit, and approve healthcare billing codes must be divided across roles |
| **Regulatory compliance** | CQC, NHS DSPT, and ICO expectations include evidence that access controls prevent data misuse |

---

## Section 1: Core SoD Concepts

Understanding the building blocks before designing your matrix.

### 1.1 Toxic Combinations

A **toxic combination** is a pair (or group) of permissions or roles that must not be held simultaneously by the same individual. They are the specific scenarios your SoD programme is designed to prevent.

Toxic combinations fall into three broad categories:

| Category | Description | Example |
|---|---|---|
| **Initiation + Authorisation** | The ability to both create and approve the same transaction | Raise a purchase order AND approve it for payment |
| **Creation + Execution** | The ability to set up a record and then act on it | Create a supplier AND process payments to them |
| **Access + Audit** | The ability to both perform an action and review or hide evidence of it | Administer a system AND manage its audit logs |
| **Clinical + Administrative** | Ability to both provide care and manage administrative record of that care | Prescribe a medication AND record it as dispensed |

### 1.2 SoD Classification Levels

Not all conflicts carry the same risk. A three-tier classification helps prioritise enforcement and exception management:

| Level | Label | Meaning |
|---|---|---|
| **Level 1** | Prohibited | Must never be held by same individual under any circumstances. Cannot be approved by exception. Requires immediate remediation if detected. |
| **Level 2** | Restricted | Should not be held together. May be approved by exception with documented business justification, compensating controls, and named risk acceptance. Must be reviewed quarterly. |
| **Level 3** | Permitted | No conflict identified. Combination may be held without restriction or additional oversight. |

---

## Section 2: Healthcare SoD Risk Catalogue

Domain-by-domain breakdown of toxic combinations with risk rationale.

### Domain A: Clinical & Patient Safety

⚠️ **Clinical SoD conflicts are not just fraud risks — they are patient safety risks.**

Regulatory frameworks including CQC standards, NHS policies, and controlled drugs legislation require that clinical checks and balances are built into system access, not just procedure.

| Role / Permission A | Role / Permission B | Risk Scenario | Classification |
|---|---|---|---|
| **Prescribe controlled drugs** | **Dispense controlled drugs** | Single clinician could prescribe and self-dispense controlled substances with no independent check — violating Misuse of Drugs Regulations | **Prohibited** |
| **Create patient record** | **Authorise clinical coding** | Clinical coding determines reimbursement; same person creating and coding encounters can manipulate billing without oversight | **Prohibited** |
| **Access patient records (all)** | **Administer record audit logs** | User who can both access records and manage audit logs could cover evidence of inappropriate access — direct GDPR and DSP Toolkit risk | **Prohibited** |
| **Prescribe medication** | **Approve medication** | Same clinician could override clinical governance checks designed to catch unsafe prescribing | **Restricted** |
| **Diagnose condition** | **Create billing code for that condition** | Same person could code diagnoses to maximize reimbursement without clinical oversight | **Restricted** |

### Domain B: Finance & Procurement

| Role / Permission A | Role / Permission B | Risk Scenario | Classification |
|---|---|---|---|
| **Create supplier record** | **Approve payment to supplier** | Fraudster creates fictitious supplier, raises invoices, and approves payment — no detection | **Prohibited** |
| **Raise purchase order** | **Approve purchase order** | Requester could approve their own unauthorized purchases | **Prohibited** |
| **Process payment** | **Reconcile payment accounts** | Payment processor could hide evidence of unauthorized transfers in reconciliation | **Prohibited** |
| **Approve capital expenditure** | **Authorize procurement** | Same person could approve high-value purchases without competitive bidding | **Restricted** |
| **Approve invoice** | **Approve payment** | Can approve their own invoices and immediately release payment | **Restricted** |

### Domain C: User Access Management

| Role / Permission A | Role / Permission B | Risk Scenario | Classification |
|---|---|---|---|
| **Create user accounts** | **Assign administrative privileges** | Account creator could create backdoor administrative accounts undetected | **Prohibited** |
| **Manage user passwords** | **Audit password changes** | Password manager could change user passwords and hide evidence in audit logs | **Prohibited** |
| **Grant system access** | **Review access approvals** | Access granter could approve their own escalated privileges | **Prohibited** |
| **Remove user access** | **Audit access removals** | Could remove a user and hide evidence of the removal in audit logs | **Restricted** |

### Domain D: HR & Payroll

| Role / Permission A | Role / Permission B | Risk Scenario | Classification |
|---|---|---|---|
| **Create employee record** | **Approve salary** | HR staff could create fictitious employees and approve their salary | **Prohibited** |
| **Approve time entry** | **Process payroll** | Approver could manipulate time entries and process inflated payroll | **Prohibited** |
| **Approve leave request** | **Record final pay** | Could approve unauthorized leave and adjust final pay without oversight | **Restricted** |
| **Hire temporary staff** | **Approve temporary payment** | Could hire contractors and immediately approve overstated invoices | **Restricted** |

---

## Section 3: Building Your SoD Framework

### 3.1 Step 1: Create Your SoD Matrix

Build a conflict matrix mapping all roles and identifying toxic combinations.

**Template:**

```
        | Role A | Role B | Role C | Role D |
--------|--------|--------|--------|--------|
Role A  |   -    |   1    |   2    |   3    |
Role B  |   1    |   -    |   3    |   2    |
Role C  |   2    |   3    |   -    |   3    |
Role D  |   3    |   2    |   3    |   -    |
```

Where:
- **1** = Prohibited (never hold together)
- **2** = Restricted (can hold with exception)
- **3** = Permitted (no conflict)

### 3.2 Step 2: Document Conflict Rules

For each toxic combination identified, document:

**Conflict Rule Template:**

```
Rule ID:              SOD-CLI-001
Conflicting Roles:    Prescriber, Dispenser
Risk Classification:  Level 1 (Prohibited)
Risk Scenario:        Same clinician prescribes and self-dispenses controlled drugs
Regulatory Driver:    Misuse of Drugs Regulations, CQC Standards
Compensating Control: None — prohibition is absolute
Audit Frequency:      Monthly (any violations flagged immediately)
Remediation SLA:      24 hours
```

### 3.3 Step 3: Detect Violations

Implement automated detection to identify users holding prohibited combinations.

**Detection Query (SQL Example):**

```sql
SELECT u.user_id, u.username, 
       STRING_AGG(r.role_name, ', ') AS roles_held,
       sr.conflict_rule
FROM users u
JOIN user_roles ur ON u.user_id = ur.user_id
JOIN roles r ON ur.role_id = r.role_id
JOIN sod_conflict_rules sr ON (
  (r.role_name = sr.role_a AND EXISTS (
    SELECT 1 FROM user_roles ur2
    JOIN roles r2 ON ur2.role_id = r2.role_id
    WHERE ur2.user_id = u.user_id
    AND r2.role_name = sr.role_b
  ))
  OR
  (r.role_name = sr.role_b AND EXISTS (
    SELECT 1 FROM user_roles ur2
    JOIN roles r2 ON ur2.role_id = r2.role_id
    WHERE ur2.user_id = u.user_id
    AND r2.role_name = sr.role_a
  ))
)
WHERE sr.classification = 'Prohibited'
GROUP BY u.user_id, u.username, sr.conflict_rule;
```

### 3.4 Step 4: Exception Management

For Level 2 (Restricted) conflicts, establish a formal exception process:

**Exception Approval Workflow:**

1. **Requester submits exception request** with business justification
2. **Risk review** — documented assessment of risk and compensating controls
3. **Business owner approval** — named individual approves business case
4. **Compliance approval** — named compliance officer approves risk mitigation
5. **Audit log** — exception recorded with approvers, date, duration
6. **Quarterly review** — exception automatically reviewed; reapproved or revoked
7. **Auto-expiry** — exception expires after defined period (typically 6-12 months)

**Never approve Level 1 (Prohibited) exceptions under any circumstances.**

---

## Section 4: Monitoring & Remediation

### 4.1 Detection Schedule

- **Monthly:** Full matrix scan for Level 1 violations
- **Quarterly:** Full matrix scan for Level 2 violations
- **On change:** Detect conflicts when user is granted/revoked access
- **Real-time:** Prevent assignment if it would create Level 1 violation

### 4.2 Remediation by Classification

**Level 1 (Prohibited):**
- ⚠️ **Response time:** Immediate (within 24 hours)
- Action: Revoke one of the conflicting roles
- Escalation: Report to compliance officer and management

**Level 2 (Restricted):**
- Response time: Within 5 business days
- Action: Either revoke conflicting role OR create documented exception with approvals
- Escalation: Escalate to business owner if no exception requested

**Level 3 (Permitted):**
- No action required; log as baseline

---

## Best Practices

✅ **Principle of least privilege** — assign only roles necessary for job function  
✅ **Conflict matrix governance** — review and update matrix annually  
✅ **Automated detection** — catch violations in real-time, not in audits  
✅ **Zero tolerance for Level 1** — never approve exceptions for prohibited combinations  
✅ **Compensating controls** — for Level 2 exceptions, document detective controls (e.g. daily audit reviews)  
✅ **Exception review cadence** — quarterly minimum; sooner for high-risk roles  
✅ **User awareness** — train staff on why SoD matters and how it works  
✅ **Audit trail** — log every role grant, revoke, and exception with business reason  

---

**For questions or SoD framework support, contact your compliance team.**
