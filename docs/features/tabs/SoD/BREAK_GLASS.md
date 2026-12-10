# Specification: SoD Break-Glass Exceptions Tab

## 1. Executive Overview & Management Pain Points

While strict SoD enforcement is essential for risk prevention, rigid controls can paralyze business operations during critical emergencies (e.g., system outages, sudden staff shortages, or end-of-quarter financial reconciliations). Organizations encounter severe difficulties managing exceptions:

* **Permanent "Temporary" Exceptions:** Exceptions granted during a crisis that are never revoked, creating permanent compliance loopholes.
* **Single-Sign-Off Abuse:** A single manager approving an exception for their direct report without independent security oversight.
* **Vague Justifications:** Exception records containing useless explanations like *"need access for work"*, failing subsequent regulatory audits.
* **Lack of Time-Bound Automation:** Relying on human memory or calendar reminders to manually revoke granted roles when an exception expires.

This specification details the **SoD Break-Glass Exceptions Tab**, establishing a secure, time-bound, dual-approval workflow engine for managing emergency access requests without compromising auditability.

---

## 2. Tab Architecture & UI Layout

The Break-Glass Exceptions Tab consists of 4 main operational components:

1. **Active Exception Request Form**: Standardized request workflow with mandatory business controls.
2. **Dual-Approval Queue**: Review portal for Business Owners, Compliance Leads, and Security Admins.
3. **Live Active Exceptions Control Plane**: Real-time ticker showing active temporary grants and countdown timers.
4. **Automated Expiration & Revocation Scheduler**: Auto-teardown engine for expired access.

```
+---------------------------------------------------------------------------------------------------+
|  [Conflict Matrix]   [Violation Scanner]   [Break-Glass Exceptions]   [Exception Audit]            |
+---------------------------------------------------------------------------------------------------+
| ACTIVE BREAK-GLASS EXCEPTIONS (2 Active Temporary Grants)                                         |
| Request ID | User        | Conflicting Roles           | Granted By   | Expiration Countdown | Action|
| -----------+-------------+-----------------------------+--------------+----------------------+------- |
| EX-9921    | MARY_FINANCE| PREPARER + APPROVER         | CFO + CISO   | [ 02h : 14m : 33s ]  | [REVOKE]|
| EX-9918    | ALEX_OPS    | ADMIN + AUDITOR             | SecLead      | [ 18h : 05m : 12s ]  | [REVOKE]|
+---------------------------------------------------------------------------------------------------+
| BREAK-GLASS EXCEPTION REQUEST WORKFLOW                                                            |
| Targeted User      : [ MARY_FINANCE                      ]                                        |
| Conflict Requested : SOD-FIN-02 (INVOICE_PREPARER + INVOICE_APPROVER)                             |
| Risk Level         : HIGH                                                                         |
|                                                                                                   |
| Mandatory Business Justification:                                                                 |
| [ Emergency month-end close coverage; lead approver on sick leave (Incident #INC-88102)         ] |
|                                                                                                   |
| Requested Duration : [ 4 Hours v ] (Max allowed for HIGH risk: 24 Hours)                          |
| Compensating Controls Selected:                                                                   |
| [X] Mandate secondary review for transactions > $25,000                                           |
| [X] Enable Verbose Activity Logging during active window                                          |
|                                                                                                   |
| APPROVAL STATUS:                                                                                  |
| [ Sign-Off 1: Department Head (CFO_USER) - APPROVED ]                                            |
| [ Sign-Off 2: Compliance Lead (COMPLIANCE_OFFICER) - PENDING ]                                     |
|                                                                                                   |
| [ SUBMIT EXCEPTION REQUEST ] [ CANCEL ]                                                          |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Standardized Request Engine & Risk-Based Time Limits

* **Max Duration Constraints:** Hard-coded limits on temporary exception lifetimes based on risk tier:
* *Critical Risk:* Max 8 hours (Requires CISO + Business Owner sign-off).
* *High Risk:* Max 24 hours (Requires Dual Sign-off).
* *Medium Risk:* Max 30 days (Requires Single Sign-off + Compensating Controls).


* **Mandatory Incident Ticket Cross-Referencing:** Enforces input of a valid enterprise ITSM ticket number (e.g., Jira, ServiceNow) before a request can be submitted.

### 3.2 Dual-Approval & Segregation Workflow

* Configurable multi-signature approval chains:
* Step 1: Business Line Owner / Department Head sign-off.
* Step 2: Compliance Officer or Security Administrator sign-off.


* **Self-Approval Prohibition:** Strict logic prevents users from requesting or approving break-glass access for themselves.

### 3.3 Automated Self-Destruct / Auto-Revocation Scheduler

* Asynchronous timer engine that triggers automatic DDL revocation commands (`REVOKE ROLE`) in Snowflake precisely when the expiration countdown hits `00:00:00`.
* Sends automated notifications 30 minutes prior to expiration warning the user that temporary privileges are ending.

### 3.4 Compensating Control Enforcement

* Binds mandatory security controls during the exception window:
* Enables temporary **Verbose Query Logging** on the user's active Snowflake warehouse.
* Generates mandatory post-exception review tasks for compliance auditors.



---

## 4. Multi-Database Abstraction Layer

| Concept | Snowflake Action | Databricks Action | PostgreSQL Action |
| --- | --- | --- | --- |
| **Grant Execution** | `GRANT ROLE <role> TO USER` | Databricks Group Entitlement Grant | `GRANT <role> TO <user>` |
| **Auto-Revocation** | Scheduled Task / InterLock Timer | Scheduled REST API Call | Scheduled Cron / SQL Job |
| **Logging Level** | Set Warehouse `STATEMENT_TIMEOUT_IN_SECONDS` & Logging | Audit Log Stream Activation | Set `log_statement = 'all'` |

---

## 5. REST API & Data Schema

### Break-Glass Exception Request Schema (`JSON`)

```json
{
  "exception_id": "EX-9921",
  "user_id": "MARY_FINANCE",
  "rule_id": "SOD-FIN-02",
  "risk_level": "HIGH",
  "ticket_reference": "JIRA-INC-88102",
  "justification": "Emergency month-end close coverage; lead approver on sick leave.",
  "duration_hours": 4,
  "start_timestamp": "2026-08-03T16:00:00Z",
  "expiration_timestamp": "2026-08-03T20:00:00Z",
  "approvals": [
    {
      "step": 1,
      "role": "DEPARTMENT_HEAD",
      "approver": "cfo_user@company.com",
      "status": "APPROVED",
      "timestamp": "2026-08-03T15:45:00Z"
    },
    {
      "step": 2,
      "role": "COMPLIANCE_OFFICER",
      "approver": "compliance_officer@company.com",
      "status": "APPROVED",
      "timestamp": "2026-08-03T15:58:00Z"
    }
  ],
  "status": "ACTIVE_GRANTED"
}

```

---

## 6. Edge Cases & Exception Handling

* **Database Unavailability during Revocation:** If Snowflake is unreachable when an exception expires, InterLock retries revocation every 60 seconds and immediately isolates the target user by invalidating active session tokens via `ALTER USER ... ABORT ALL QUERIES`.
* **Early Revocation:** Provides an emergency "Kill Switch" button allowing Security Admins to terminate an active break-glass session instantly before the countdown expires.

# Specification: SoD Exception Audit & Activity Monitoring Tab

## 1. Executive Overview & Management Pain Points

Granting a temporary SoD exception introduces calculated operational risk. However, the most critical failure point in enterprise governance occurs **during** and **after** the exception window:

* **Unmonitored Exception Activity:** Inability to track what queries or data modifications a user actually performed while holding conflicting roles.
* **Audit Deficiencies:** Inability to prove to external auditors (SOX, HIPAA) that compensating controls were strictly monitored during break-glass periods.
* **Missing Post-Mortem Reviews:** Exceptions expiring without a formal review to verify that no fraudulent or unauthorized transactions took place.
* **Siloed Telemetry:** Disjointed logs spread across database query histories, cloud IAM logs, and application event streams.

This specification details the **SoD Exception Audit Tab**, delivering continuous activity tracking during active exceptions, automated anomaly detection, post-mortem attestation workflows, and audit packet exports.

---

## 2. Tab Architecture & UI Layout

The Exception Audit Tab is organized into 4 primary operational areas:

1. **Activity Monitor & Telemetry Stream**: Real-time SQL statement log generated during active exceptions.
2. **Anomaly & Toxic Execution Detector**: Pattern analyzer flagging suspicious cross-role queries.
3. **Post-Mortem Attestation Workbench**: Sign-off interface for compliance teams following exception expiration.
4. **Auditor Compliance Package Generator**: Export tool for producing SOC2 / SOX audit documentation.

```
+---------------------------------------------------------------------------------------------------+
|  [Conflict Matrix]   [Violation Scanner]   [Break-Glass Exceptions]   [Exception Audit]            |
+---------------------------------------------------------------------------------------------------+
| COMPLETED EXCEPTIONS AWAITING ATTESTATION (1 Pending Review)                                      |
| Exception ID | User        | Duration           | Queries Executed | High-Risk Actions | Status   |
| -------------+-------------+--------------------+------------------+-------------------+--------- |
| EX-9921      | MARY_FINANCE| 4h (Expired 2h ago)| 47 queries       | 1 Payout Approval | PENDING  |
| EX-9910      | JOHN_DEV    | 2h (Expired 1d ago)| 12 queries       | None              | ATTESTED |
+---------------------------------------------------------------------------------------------------+
| ACTIVITY TELEMETRY & TOXIC PATTERN ANALYZER (Selected: EX-9921 - MARY_FINANCE)                    |
| Active Period: 2026-08-03 16:00 to 2026-08-03 20:00 BST                                           |
| Total Queries Executed: 47 | Invoices Prepared: 45 | Invoices Approved: 2                           |
|                                                                                                   |
| TOXIC EXECUTION DETECTOR FINDINGS:                                                                |
| [!] FLAG: User prepared Invoice #INV-9021 AND approved Invoice #INV-9021 within 14 minutes.        |
|                                                                                                   |
| Executed Query Log (Filtered to Toxic Actions):                                                   |
| Timestamp           | Role Used      | SQL Text Executed                                          |
| --------------------+----------------+----------------------------------------------------------- |
| 2026-08-03 16:12:01 | INVOICE_PREP   | INSERT INTO FIN_DB.PAYOUTS.INVOICES VALUES ('INV-9021').. |
| 2026-08-03 16:26:44 | INVOICE_APPROV | UPDATE FIN_DB.PAYOUTS.INVOICES SET STATUS='APPROVED'...   |
+---------------------------------------------------------------------------------------------------+
| POST-MORTEM ATTESTATION SIGN-OFF                                                                  |
| Reviewer Notes: [ Invoice #INV-9021 verified against supervisor approval email. No fraud found. ] |
| [ ATTEST & CLOSE AUDIT RECORD ] [ ESCALATE TO COMPLIANCE INVESTIGATION ]                          |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Targeted Telemetry & Query Stream Capture

* Continuously ingests query execution telemetry from Snowflake `SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY` filtered specifically to the target user and exception time window.
* Captures exact SQL text, executing role, warehouse used, rows affected, and compilation errors.

### 3.2 Automated Toxic Execution Pattern Detection

Correlates queries across the user's conflicting roles during the exception window to flag potential misuse:

* **Self-Approval Correlation:** Flags instances where the same user executed a `CREATE`/`INSERT` statement under Role A and subsequently executed an `UPDATE`/`APPROVE` statement on the exact same record ID under Role B.
* **Bulk Data Exfiltration Checks:** Flags abnormal `SELECT` volume or `COPY INTO @stage` commands executed while holding administrative or auditor exception access.

### 3.3 Post-Mortem Attestation Workflow

* Requires compliance leads or internal auditors to complete a formal attestation review for every expired exception.
* Options:
* **Attest & Sign-Off:** Confirming activity was legitimate and within business scope.
* **Escalate for Security Review:** Freezing user privileges and raising a formal security incident.



### 3.4 1-Click Auditor Compliance Package

* Produces comprehensive, cryptographic audit evidence packages formatted for external auditors (SOX, SOC2, HIPAA).
* Includes:
* Original exception request form & ticket reference.
* Dual-approval timestamps and digital signatures.
* Full execution query log captured during the exception window.
* Post-mortem auditor sign-off record.



---

## 4. Multi-Database Abstraction Layer

| Governance Concept | Snowflake Metric Source | Databricks Metric Source | BigQuery Metric Source |
| --- | --- | --- | --- |
| **Activity Telemetry** | `ACCOUNT_USAGE.QUERY_HISTORY` | Unity Catalog System Audit Logs | BigQuery `INFORMATION_SCHEMA.JOBS` |
| **Data Access History** | `ACCOUNT_USAGE.ACCESS_HISTORY` | System Lineage / Table Access Logs | Cloud Audit Logs |

---

## 5. REST API & Data Schema

### Exception Audit Record Schema (`JSON`)

```json
{
  "audit_record_id": "aud-9921",
  "exception_id": "EX-9921",
  "user_id": "MARY_FINANCE",
  "total_queries_executed": 47,
  "toxic_execution_detected": true,
  "flags": [
    {
      "flag_id": "FLG-102",
      "severity": "HIGH",
      "type": "SELF_APPROVAL_DETECTED",
      "description": "User created and approved Invoice INV-9021 within 14 minutes.",
      "record_identifier": "INV-9021"
    }
  ],
  "attestation": {
    "status": "ATTESTED",
    "reviewed_by": "compliance_lead@company.com",
    "review_timestamp": "2026-08-04T09:15:00Z",
    "notes": "Invoice #INV-9021 verified against supervisor approval email."
  }
}

```

---

## 6. Edge Cases & Exception Handling

* **Query History Ingestion Lag:** Snowflake `ACCOUNT_USAGE.QUERY_HISTORY` can experience up to 45 minutes of latency. The tab alerts auditors if telemetry ingestion is still pending before allowing final attestation sign-off.
* **Encrypted / Obfuscated Queries:** Identifies parameterized queries or stored procedure calls and resolves underlying target tables via Snowflake `ACCESS_HISTORY` object tracking.
