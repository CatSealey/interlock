# RBAC Role Register Implementation Guide

**Healthcare Edition:** How to Create, Maintain, and Govern Your Organisation's Master Role Catalogue  
**Version 1.3** | For Internal & Client Use  
**Prepared by** Cat Sealey – InterWorks – April 2026

---

## What is the Role Register?

The **Role Register** is the master catalogue of every RBAC role or group in your organisation's systems. It is the document that gives your RBAC governance model substance — turning policy statements into an auditable, reviewable record of every access control group that exists, why it exists, who owns it, and what it permits.

### The Relationship Between Policy and the Role Register

| | Statement |
|---|---|
| **RBAC Governance Policy says:** | "Every role must have a named owner, a documented purpose, a privilege level, and a defined review frequency." |
| **Role Register is:** | The document where you record all of that, for every role that actually exists in your environment. |

**Without the Role Register:** The policy is an aspiration.  
**With the Role Register:** The policy is an enforceable, auditable reality.

### What the Role Register Enables

| Capability | Without a Role Register | With a Role Register |
|---|---|---|
| **Access request approval** | Approvers don't know what permissions a group actually grants | Approvers can read documented purpose and permission set before approving |
| **Access reviews** | Reviewers cannot tell if user's access is still appropriate | Reviewers can compare user's current job to documented role purpose |
| **SoD enforcement** | Nobody knows which roles conflict | Every SoD constraint documented against each role; conflicts detectable at provisioning |
| **Leaver deprovisioning** | IT must guess which groups to remove; some are missed | All groups held by a leaver can be systematically removed |
| **Audit response** | Auditors ask "why does this group exist?" and no one knows | Register provides instant evidence of purpose, owner, and review history |
| **Role sprawl prevention** | Groups accumulate silently | Every new group must be registered; sprawl is visible and quantifiable |

---

## Section 1: The Anatomy of a Role Record

What every entry in the register must contain.

Each role in the register is a structured record. The fields below are the **minimum required** for a role to be considered properly governed. Roles that cannot be completed to this standard should be investigated — if a field cannot be filled in, that is a governance gap, not a documentation gap.

### 1.1 Identity & Classification Fields

| Field | Description | Why It Matters |
|---|---|---|
| **Role Reference** | Unique identifier for this role (e.g. ROLE-0042). Used for cross-referencing in SoD matrix, access reviews, and audit trails | Allows unambiguous reference to a role across all governance documents without relying on name stability |
| **Role Name** | Name of group as it appears in IAM system / Active Directory / identity provider | Must match technical implementation exactly to avoid confusion or mismatch during reviews |
| **Platform / System** | System(s) this role grants access to (e.g. EPR, HR System, Finance Platform, Azure, M365) | Scopes the role to specific systems; a role may span multiple platforms |
| **Environment** | Production / Non-Production / All — the environment scope of role | Prevents production roles from being confused with development or test equivalents |
| **Privilege Level** | Standard / Elevated / Administrative / Privileged — classification of access granted | Determines review frequency, approval chain, and audit requirements |
| **Data Classification** | Highest sensitivity tier of data accessible via this role | Ensures appropriate controls applied proportionate to data sensitivity |
| **Role Status** | Active / Under Review / Deprecated / Decommissioned | Enables lifecycle management; deprecated roles should have target removal date |

### 1.2 Ownership Fields

**Every role must have two owners** — a business owner and a technical owner. These are distinct roles with different responsibilities. The absence of either is a governance failure.

| Owner Type | Who They Are | What They Are Responsible For |
|---|---|---|
| **Business Owner** | Named individual in the business accountable for the role — typically head of the function the role serves (e.g. Head of Finance for a finance approver role) | Validating role still serves legitimate business need; approving membership; confirming purpose during reviews; owning SoD exceptions for their domain |
| **Technical Owner** | Named individual or team responsible for technical implementation — typically system owner, DBA, or IAM engineer | Ensuring role grants correct permissions; maintaining group membership integrity; implementing changes; monitoring for technical misuse |

**What happens when ownership is absent:**
- ⚠️ A role with **no business owner** cannot be reviewed — no one can confirm whether users still need it.
- ⚠️ A role with **no technical owner** cannot be safely modified — no one knows what it grants.
- ⚠️ When an owner **leaves**, the role must be **reassigned immediately**.
- 🚨 Roles ownerless for more than **30 days** should be flagged for **suspension**.

### 1.3 Purpose & Permissions Fields

| Field | Description | Guidance |
|---|---|---|
| **Business Purpose** | Plain-language description of what role enables and who should hold it | Should be written so line manager with no technical knowledge can understand whether their team member needs this role |
| **Intended Users** | Job functions, departments, or user categories who should typically hold this role | Used during access reviews to identify users whose current role no longer matches intended audience |
| **Permissions Summary** | Human-readable summary of what role grants — not raw technical permissions list, but meaningful description | e.g. "Read and write access to patient administrative records in EPR. Cannot access clinical notes or prescribing." |
| **Systems Accessed** | List of specific systems, databases, modules, or data assets role grants access to | Enables cross-referencing with data classification and RLS policies |
| **Sensitive Access Flag** | Yes / No — does this role grant access to personal data, financial data, or other sensitive assets? | If Yes, triggers enhanced review requirements and must cross-reference with data classification policy |

### 1.4 Governance & Control Fields

| Field | Description | Guidance |
|---|---|---|
| **SoD Constraints** | List of other Role Reference IDs this role must not be combined with (referencing SoD matrix) | Cross-reference to SoD matrix. If user holds this role, provisioning process must check for these conflicts |
| **Approval Authority** | Who must approve assignment of this role to a user — specified as a role, not just a name | e.g. "Line manager approval + Finance Director sign-off". Must align with RBAC policy approval chain for privilege level |
| **Review Frequency** | How often the role record and its membership must be formally reviewed | Derived from privilege level: Privileged = monthly, Elevated = quarterly, Standard = semi-annually |
| **Last Reviewed Date** | Date the role record and membership were last formally reviewed and confirmed | Must be updated after each review cycle; roles not reviewed within scheduled period are flagged |
| **Next Review Date** | Target date for next formal review | Should be calculated automatically from last reviewed date + review frequency |
| **Review Completed By** | Name of the person who conducted the last review | Provides audit trail and single point of contact for questions |
| **Notes / History** | Change log of updates to role record over time | Documents why role was modified, who approved changes, and when they were implemented |

---

## Section 2: Building Your Role Register

### 2.1 Phase 1: Discovery & Inventory

**Goal:** Create a complete inventory of every role/group that currently exists.

**Steps:**
1. Query every system's identity directory (Active Directory, LDAP, IAM system, cloud providers)
2. Capture current membership of each group
3. Interview system owners to understand the purpose of each group
4. Consolidate into a master list, de-duplicating where same group exists under different names

**Deliverable:** A spreadsheet with every role/group, its system, current member count, and preliminary purpose.

### 2.2 Phase 2: Record Creation

**Goal:** Create a complete Role Register record for each role.

**For each role, assign:**
- Unique Role Reference (ROLE-0001, ROLE-0002, etc.)
- Documented purpose (why does this role exist?)
- Business owner (who owns the business outcome?)
- Technical owner (who owns the technical implementation?)
- All mandatory fields from Section 1 above

**Critical:** Roles that cannot be documented to this standard are candidates for decommissioning.

### 2.3 Phase 3: SoD Mapping

**Goal:** Document SoD constraints against each role.

1. Review your organization's SoD matrix (see SoD Implementation Guide)
2. For each role, identify which other roles it conflicts with
3. Record SoD Constraints field with conflicting role references
4. Configure access provisioning system to prevent conflicting assignments

### 2.4 Phase 4: First Full Access Review

**Goal:** Validate that current membership matches intended users.

**For each role:**
- Business owner reviews current member list
- Confirms each user still has legitimate business need
- Identifies and flags inappropriate access for removal
- Signs off on role purpose and review

**This review should identify:**
- Users who should be removed immediately (access creep, leavers)
- Users whose role should be changed
- Roles that should be decommissioned (no one assigned)

---

## Section 3: Maintaining the Role Register

### 3.1 Change Management

When a role is created, modified, or decommissioned:

**New Role Request:**
1. Business owner submits change request with business justification
2. Technical owner confirms it doesn't duplicate existing roles
3. SoD review — confirm no new SoD violations created
4. Owner assignments confirmed
5. Role created; added to register with status = "Active"
6. Review scheduled within 30 days

**Role Modification:**
1. Change request captured (what is changing and why)
2. Technical owner implements change
3. SoD revalidated (if permissions changing)
4. Review triggered if ownership or privilege level changed
5. Change logged in role record "Notes" field

**Role Decommissioning:**
1. Business owner confirms role no longer needed
2. All members removed or migrated to replacement role
3. Status changed to "Deprecated" with target removal date
4. System access removed after 90-day notice period
5. Role marked "Decommissioned" in register

### 3.2 Regular Reviews

**Review Frequency by Privilege Level:**

| Privilege Level | Frequency | Trigger | Owner |
|---|---|---|---|
| **Standard** | Semi-annually (6 months) | Last reviewed date + 180 days | Business owner |
| **Elevated** | Quarterly (3 months) | Last reviewed date + 90 days | Business owner + manager |
| **Administrative** | Quarterly (3 months) | Last reviewed date + 90 days | Business owner + compliance |
| **Privileged** | Monthly (4 weeks) | Last reviewed date + 30 days | Business owner + compliance + security |

**Review Checklist:**

- ✅ All members still have legitimate business need?
- ✅ Business purpose still accurate?
- ✅ Permissions still appropriate for role?
- ✅ SoD constraints still valid?
- ✅ Ownership still valid?
- ✅ Any changes since last review?
- ✅ Any security incidents involving this role?
- ✅ Business owner sign-off documented?

---

## Section 4: Best Practices

✅ **One role reference** — never retire a role ID; it may be referenced in audit findings  
✅ **Owners are people, not titles** — name specific individuals, not just "Finance Manager"  
✅ **Document the why** — purpose must be understandable to a non-technical reader  
✅ **No orphan roles** — every role must have a business owner; if none can be identified, deprecate it  
✅ **Review enforcement** — roles past their review date are automatically flagged and escalated  
✅ **Change history** — maintain a full audit trail of modifications to each role record  
✅ **SoD cross-reference** — every SoD conflict must reference role IDs, not just names  
✅ **Quarterly reporting** — publish metrics on role count, overdue reviews, orphan roles  

---

**Your Role Register is your evidence. When auditors ask "why does this role exist?", the answer is: look in the register.**

For register maintenance support, contact your access governance team.
