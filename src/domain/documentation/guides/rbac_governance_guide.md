# RBAC Governance Implementation Guide

**Version 1.4** | For Internal & Client Use  
**Prepared by** Cat Sealey – InterWorks – May 2026

---

## Overview & Purpose

This guide explains how to design, implement, and govern a formal Role-Based Access Control (RBAC) programme. It is structured around the key pillars of access governance and is intended as a reference for security teams, IT managers, and compliance leads.

### What Good RBAC Governance Achieves

- **Least privilege** — users hold only the permissions their job requires
- **Auditability** — every access grant is traceable to an approved business role
- **Segregation of duties** — conflicting capabilities are never held by the same person
- **Consistent provisioning & deprovisioning** — access follows the employee lifecycle
- **Regulatory compliance** — evidence is retained and reviews are conducted on schedule

---

## 1. Core Principles

Before defining any policy detail, the following principles should be established as non-negotiable foundations. These inform every downstream design decision.

### 1.1 Least Privilege

Every user account, service account, and automated process should hold only the minimum permissions required to perform its defined function. No additional access should be granted on a 'just in case' basis.

### 1.2 Default Deny

Access to all systems is denied unless it has been explicitly approved. The absence of a rule grants nothing. This is the opposite of a permissive model and is essential in high-security environments.

### 1.3 Need-to-Know

Even where a user holds a legitimate role, access to sensitive data should only be granted where there is a specific and demonstrable business need. Sensitivity tiers should map to access justification requirements.

### 1.4 Role-Based (Not Individual) Assignment

Permissions must be assigned to roles or groups — not directly to individual users. Direct permission assignments bypass governance controls, create audit gaps, and make reviews unmanageable at scale.

> **Recommended policy statement:**  
> "All access permissions must be traceable to an approved business role with a named owner and documented business purpose."
>
> This single statement drives the majority of good governance behaviour. It forces role design to be intentional, documented, and owned.

### 1.5 Segregation of Duties (SoD)

Conflicting privileged capabilities must not be held by the same individual. SoD violations create insider threat and fraud risk.

**Examples of toxic combinations:**

| Conflicting Capability A | Conflicting Capability B |
|---|---|
| Create vendor records | Approve vendor payments |
| Request purchase orders | Approve purchase orders |
| Develop application code | Deploy directly to production |
| Create user accounts | Assign privileged roles |
| Initiate payroll changes | Approve payroll runs |

---

## 2. Role Design Standard

This is the section most organisations neglect. Without a role design standard, RBAC groups become informal 'permission dumps' with no owner, no documented purpose, and no way to review them meaningfully.

### 2.1 Required Attributes for Every RBAC Role

Every role must be registered with the following attributes before it can be assigned to users:

| Attribute | Description |
|---|---|
| **Role Name** | Unique, descriptive name reflecting the business function |
| **Business Owner** | Named individual accountable for validating membership and business need |
| **Technical Owner** | Named person(s) responsible for implementing and maintaining permissions |
| **Business Purpose** | A plain-language description of what the role enables and who should hold it |
| **System Scope** | Which systems, environments, or data sets the role grants access to |
| **Privilege Level** | Classification: Standard / Elevated / Administrative / Privileged |
| **Data Classification** | Highest sensitivity tier accessible via this role |
| **SoD Constraints** | Any roles this role must not be combined with |
| **Review Frequency** | How often membership must be formally reviewed |
| **Approval Authority** | Who has the authority to approve assignment to this role |

### 2.2 Role Naming Conventions

Consistent naming makes roles discoverable, reviewable, and maintainable.

**Recommended naming pattern:** `[Department]-[System]-[Function]-[Privilege Level]`

**Examples:**
- `Finance-ERP-APApprover-Standard`
- `IT-CloudPlatform-Admin-Privileged`
- `HR-HRIS-ReadOnly-Standard`
- `Engineering-Prod-DeployApprover-Elevated`

### 2.3 Avoiding Role Sprawl

Role sprawl — where the number of distinct roles grows uncontrollably — is a common governance failure.

**Signs include:**
- Near-identical roles for different teams doing the same job
- Roles created to grant one-off access that was never cleaned up
- Generic roles (e.g. 'Admin') that have accumulated permissions over time
- No review process that would ever challenge the existence of a role

**Mitigation strategies** include establishing a Role Review Board, setting a maximum role count target, and requiring periodic justification for all roles over a defined age threshold.

---

## 3. Access Request & Approval Workflow

A mature approval chain is one of the most visible indicators of access governance maturity. Approvals must be documented, traceable, and appropriately scaled to the risk of the access being requested.

### 3.1 Standard Access

| Step | Requirement |
|---|---|
| 1. Request | Submitted by user or manager via a defined channel (ITSM, IAM portal, or equivalent) |
| 2. Line Manager Approval | Confirms business justification and appropriateness for the user's role |
| 3. Role Owner Approval | Validates the user meets the criteria for the role and that SoD constraints are met |
| 4. Provisioning | Access granted by technical owner; logged with reference to approval |

### 3.2 Privileged or Elevated Access

| Step | Requirement |
|---|---|
| 1. Request with justification | Includes specific system, duration (if temporary), and business need |
| 2. Manager approval | Written confirmation of business case |
| 3. System/Role Owner approval | Technical validation of need and SoD check |
| 4. Security approval | Required for roles with administrative, privileged, or production access |
| 5. Provisioning & logging | Provisioned with full audit trail; user notified of monitoring obligations |

### 3.3 Emergency (Break-Glass) Access

Emergency access processes must exist but be tightly controlled to prevent normalisation.

- **Must be time-bound** (maximum duration defined in policy, e.g. 4 or 8 hours)
- **Requires retrospective approval** from a named authority within a defined window
- **All activity during the session must be logged and reviewed**
- **Must automatically expire** — no manual step should be required to remove it
- **Frequency of use should be tracked** as a governance KPI

---

## 4. Joiner / Mover / Leaver (JML) Controls

Access must follow the employee lifecycle. Failures at transition points — particularly departures — are among the most common sources of access-related risk.

### 4.1 Joiners

Access for new starters must be based on a pre-defined role matrix, not ad-hoc requests. Before a joiner's first day, the following should be established:

- Approved role matrix for the job function and department
- Named approver (line manager) who confirms the matrix applies
- Onboarding checklist confirming access is aligned to the role, not copied from a colleague

⚠️ **Common failure mode — 'Copy user' provisioning**

A frequent mistake is provisioning a new joiner by copying all permissions from an existing colleague. This bypasses role design entirely, propagates access creep, violates least privilege, and makes access reviews meaningless. **Policy should explicitly prohibit this practice.**

### 4.2 Movers (Internal Role Changes)

When an employee changes department, role, or responsibility:

- All access must be formally revalidated against the new role
- Access from the previous role must be removed within a defined SLA
- Mover events must trigger a review — not just addition of new access
- Temporary access retention during handover periods must be formally approved and time-limited

### 4.3 Leavers

| Departure Type | Privileged Access | Standard Access |
|---|---|---|
| Involuntary (e.g. dismissal) | Immediate — same day, coordinated with HR | Immediate — same day |
| Voluntary (standard notice) | Within 24 hours of last working day | Within 24–48 hours |
| Contractor / Third Party | Immediate on contract end | Immediate on contract end |
| Long-term leave (e.g. parental) | Suspend all access; review on return | Suspend all access; review on return |

---

## 5. Privileged Access Controls

Privileged accounts represent the highest risk in any access control model. They require additional controls above and beyond standard user access governance.

### 5.1 Separate Admin Accounts

Administrators must use separate, dedicated accounts for privileged activity. Day-to-day tasks (email, browsing, standard applications) must be performed on standard accounts. This limits the blast radius of phishing and credential compromise.

### 5.2 No Shared Accounts

Shared accounts must not be used unless formally approved with documented compensating controls (e.g. session recording, concurrent use detection). Shared accounts are unauditable and should be eliminated progressively.

### 5.3 MFA Everywhere

Multi-factor authentication is mandatory for all privileged accounts without exception. For highly sensitive environments, phishing-resistant MFA (e.g. FIDO2, hardware tokens) should be required.

### 5.4 Just-In-Time (JIT) Access

Privileged access should be requested, approved, and provisioned just-in-time rather than standing. This reduces the window of exposure and makes it easier to audit exactly when and why access was used.

---

## 6. Access Reviews

Regular access reviews are the cornerstone of access governance. Reviews must be:

- **Timely** — conducted at defined intervals (typically quarterly or semi-annually)
- **Comprehensive** — cover all users, all roles, all systems
- **Documented** — attestation from role owner, approval signature, evidence retained
- **Actionable** — access removed if role owner cannot justify continued membership
- **Escalated** — exceptions flagged for compliance team and management review

### Review Frequency by Risk Level

- **Standard roles:** Annually
- **Elevated/Administrative roles:** Semi-annually
- **Privileged/Highly-sensitive roles:** Quarterly
- **Bespoke/One-off access:** Every 30 days (auto-expire if not renewed)

---

## Best Practices Summary

✅ **Role ownership** — every role has a named business owner who can explain its purpose  
✅ **Principle of least privilege** — access granted is minimal and necessary  
✅ **Segregation of duties** — conflicting capabilities tracked and prevented  
✅ **Audit trail** — every access grant and revocation is logged with reason  
✅ **Regular reviews** — access reviewed at defined intervals; unused access removed  
✅ **Exception handling** — deviations from policy are formally approved and time-limited  
✅ **Automation** — provisioning, deprovisioning, and reviews are automated where possible  
✅ **User awareness** — employees understand why access governance matters

---

**For questions or feedback, contact your security governance team.**
