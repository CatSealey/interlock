# Access Review & Recertification Tab

## 1. Overview & Business Value
The **Access Review** tab automates periodic access reviews (Attestation/Recertification campaigns) required by SOC 2, ISO 27001, and SOX frameworks. It transforms slow, manual spreadsheet reviews into a streamlined, activity-informed workflow that eliminates rubber-stamping and automatically revokes excessive or stale access.

---

## 2. Management Difficulties Addressed
* **Manager "Rubber-Stamping":** Reviewers approve all user access without inspection due to lack of visibility into actual query activity.
* **Spreadsheet Fatigue & Errors:** Tracking thousands of user-role assignments across CSVs leads to missed review deadlines and incomplete audit records.
* **Privilege Creep:** Employees changing departments retain old access rights indefinitely because offboarding/transfer reviews are omitted.
* **Enforcement Delay:** Approved revocations during reviews sit in administrative queues for weeks before being executed in the database.

---

## 3. Core Governance Features & Controls

### 3.1. Campaign Orchestration Studio
* **Configurable Campaign Triggers:** Schedule reviews Quarterly, Bi-Annually, or on Trigger Events (e.g., Employee Department Transfer).
* **Multi-Tier Review Scopes:** Target reviews by Database, High-Risk Roles (`ACCOUNTADMIN`, `DB_OWNER`), or Specific User Groups (Contractors, Third-Party Service Accounts).

### 3.2. Usage-Informed Certification UI
* **Stale Access Indicators:** Highlights privileges unused for $>30/60/90$ days using real-time platform query history (`SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY`).
* **Contextual User Dossier:** Displays user job title, department, manager, last login timestamp, and explicit list of queries executed against sensitive schemas.

### 3.3. Automated Multi-Tier Escalation
* **Reviewer Routing:** Automatically assigns reviews to direct managers or data object owners based on Identity Provider (IdP) sync.
* **SLA Enforcer:** Configurable escalation paths (e.g., Send reminder at Day 7, Escalate to CISO at Day 14, Auto-Revoke unreviewed access at Day 21).

### 3.4. Closed-Loop Automated Remediation
* **Atomic Auto-Revoke:** Clicking "Deny" or "Revoke" immediately queues transactional DDL statements (`REVOKE ROLE`, `REVOKE PRIVILEGE`) to execute upon campaign finalization.
* **Audit Package Exporter:** Generates tamper-proof, signed PDF and CSV attestation reports for external auditors.

---

## 4. Access Review Lifecycle Workflow

```
[Launch Campaign] ──> [Notify Reviewers] ──> [Reviewer Inspects Usage Data]
                                                          │
[Audit Report Signed] <── [Auto-Execute Revocations] <── [Approve / Deny Decision]
```
