# Specification: Policy Review, Audit & Lifecycle Management Tab

## 1. Executive Overview & Management Pain Points

Changes to security policies (RLS, CLS, DDM) directly impact business continuity and regulatory compliance. Direct, unreviewed edits by database administrators introduce major operational risks:

* **Unapproved Production Changes:** DDL modified directly in production without security team sign-off.
* **Lack of Audit Trail & Lineage:** Inability to answer auditor questions like *"Who modified the Salary masking rule on March 12th and why?"*
* **Stale & Abandoned Policies:** Policies remaining active long after business initiatives end or regulatory frameworks shift.
* **Missing Re-Attestation:** Failure to conduct mandatory periodic reviews (e.g., quarterly SOX or HIPAA policy re-certifications).

This specification details the **Policy Review Tab**, establishing a strict governance lifecycle, multi-stage approval workflows, visual diff inspection, version control, and automated re-attestation scheduling.

---

## 2. Tab Architecture & UI Layout

The Policy Review Tab features 4 operational panels:

1. **Approval Queue & Lifecycle State Machine**: Pending draft policy changes awaiting review.
2. **Visual Version Diff & DDL Inspector**: Line-by-line comparison of policy changes.
3. **Re-Certification & Attestation Scheduler**: Automated compliance review engine.
4. **Emergency "Break-Glass" Exception Tracker**: Audit trail for temporary policy overrides.

```
+---------------------------------------------------------------------------------------------------+
|  [RLS Governance]   [CLS Governance]   [Tag-based DDM]   [Policy Review]   [Coverage Dashboard]   |
+---------------------------------------------------------------------------------------------------+
| PENDING APPROVAL QUEUE (3 Request(s) Awaiting Sign-Off)                                            |
| Request ID | Policy Name                 | Change Type | Submitted By | Date       | Status        |
| -----------+-----------------------------+-------------+--------------+------------+-------------- |
| REQ-8821   | MASK_SSN_PARTIAL_REDACT     | Modify CLS  | j.doe (Dev)  | 2026-08-01 | [ PENDING ]   |
| REQ-8819   | RLS_STORE_MANAGER_FILTER    | Create RLS  | a.smith(Data)| 2026-07-30 | [ APPROVED ]  |
+---------------------------------------------------------------------------------------------------+
| POLICY DIFF INSPECTOR (Selected: REQ-8821)                                                        |
| Target: FINANCIAL_DB.PAYROLL.EMPLOYEE_SALARIES (Column: SSN)                                      |
|                                                                                                   |
|  CURRENT ACTIVE VERSION (v2)              |  PROPOSED DRAFT VERSION (v3)                          |
| ----------------------------------------- | ----------------------------------------------------- |
|  WHEN 'AUDITOR' THEN                      |  WHEN 'AUDITOR' THEN                                  |
| -  val                                    | +  CONCAT('XXX-XX-', RIGHT(val, 4))                   |
|  ELSE 'XXX-XX-XXXX'                       |  ELSE 'XXX-XX-XXXX'                                   |
|                                                                                                   |
| JUSTIFICATION: "Audit compliance requested partial SSN redaction for internal audit role."        |
| APPROVAL WORKFLOW: [ Sign-Off: Data Security Admin (OK) ] -> [ Sign-Off: Compliance Lead (Pending) ]|
|                                                                                                   |
| [ APPROVE & DEPLOY TO SNOWFLAKE ] [ REJECT / REQUEST CHANGES ] [ SCHEDULE DEPLOYMENT ]            |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Policy Lifecycle State Machine

Enforces strict transitions across policy states:
`DRAFT` $\rightarrow$ `PENDING_REVIEW` $\rightarrow$ `APPROVED` $\rightarrow$ `ACTIVE` $\rightarrow$ `DEPRECATED` $\rightarrow$ `ARCHIVED`.

* Direct execution of DDL on production databases is disabled; all changes must pass through the state machine.

### 3.2 Visual Diff & AST Comparison

* Line-by-line colored diff display highlighting added, modified, or deleted SQL logic and target bindings.
* Performs Abstract Syntax Tree (AST) validation to ensure proposed SQL is syntactically valid in the target engine prior to approval.

### 3.3 Multi-Stage Approval Workflows & Segregation of Duties

* Configurable approval chains based on target sensitivity:
* *Low Sensitivity:* Requires 1 Data Steward approval.
* *High Sensitivity (PII/Financial):* Requires dual sign-off (Data Security Admin + Chief Compliance Officer).


* Enforces **Segregation of Duties (SoD)**: The user who created or modified the draft policy **cannot** approve their own request.

### 3.4 Automated Attestation & Re-Certification

* Assigns an expiration / review frequency to every active policy (e.g., 90 days).
* Automated notifications alert policy owners 14 days prior to expiration.
* Unattested policies are flagged on the Coverage Dashboard and can be configured to auto-escalate to compliance admins.

### 3.5 Break-Glass / Emergency Exception Management

* Allows temporary policy bypass for emergency operational issues.
* Requires mandatory ticket reference (e.g., Jira incident ID) and automated auto-reversion timer (e.g., automatically restores policy after 4 hours).

---

## 4. Multi-Database Abstraction Layer

| Feature | InterLock Control Plane | Snowflake Engine Action | Databricks Engine Action |
| --- | --- | --- | --- |
| **Version History** | Stored in Git/Internal DB | Metastore tagging / History | Unity Catalog System Tables |
| **Scheduled Deployment** | Asynchronous Queue | Scheduled Task Execution | Workflow Job Trigger |
| **Audit Logging** | Centralized Immutable Log | Query History & Access History | System Audit Logs |

---

## 5. REST API & Data Schema

### Policy Review Request Schema (`JSON`)

```json
{
  "request_id": "REQ-8821",
  "policy_id": "cls-pol-44012",
  "version": 3,
  "change_type": "MODIFY",
  "submitted_by": "j.doe@company.com",
  "submission_timestamp": "2026-08-01T09:30:00Z",
  "justification": "Audit compliance requested partial SSN redaction for internal audit role.",
  "required_approvers": ["DATA_SECURITY_ADMIN", "COMPLIANCE_LEAD"],
  "approvals": [
    {
      "role": "DATA_SECURITY_ADMIN",
      "approved_by": "m.boss@company.com",
      "timestamp": "2026-08-01T11:15:00Z",
      "status": "APPROVED"
    },
    {
      "role": "COMPLIANCE_LEAD",
      "approved_by": null,
      "timestamp": null,
      "status": "PENDING"
    }
  ],
  "lifecycle_state": "PENDING_REVIEW"
}

```

---

## 6. Edge Cases & Exception Handling

* **Out-of-Band Schema Drift:** If a database administrator manually drops a table or alters a policy directly in Snowflake, the review tab detects the drift, raises a critical alarm, and offers a 1-click "Restore to Compliant State" button.
