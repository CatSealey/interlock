# Audit Trail & Security Ledger Tab

## 1. Overview & Business Value
The **Audit Trail** tab provides a centralized, immutable security ledger of all platform administrative events, privilege modifications, change requests, access reviews, and out-of-band DDL executions. It provides complete, non-repudiable visibility across all connected database engines for security forensics and regulatory compliance reviews.

---

## 2. Management Difficulties Addressed
* **Fragmented Audit Logs:** Audit events split across database system tables (`SNOWFLAKE.ACCOUNT_USAGE`), cloud provider logs (AWS CloudTrail), and IdP logs (Okta/AzureAD).
* **Attribution Blind Spots:** Inability to match a database session executing DDLs back to the actual human identity authenticated via SAML/SSO.
* **Tamper Vulnerability:** Native database logs purged after standard retention periods (e.g., 90 days) or vulnerable to alteration by compromised admin accounts.

---

## 3. Core Governance Features & Controls

### 3.1. Immutable Cross-Database Security Ledger
* Collects and normalizes audit events across Snowflake, Databricks, BigQuery, Redshift, and PostgreSQL into a unified, append-only ledger.
* **Cryptographic Hashing:** Ensures log integrity and tamper-evidence for compliance validation.

### 3.2. Identity Attribution Engine
* Correlates database execution sessions (`CURRENT_USER()`, `CLIENT_IP`) with Identity Provider SSO logs (`Okta User ID`, `AzureAD UPN`, MFA Status).
* Pinpoints exact individual responsible for rogue out-of-band DDL executions or privileged access modifications.

### 3.3. Forensic Investigation & Search Console
* Multi-parameter filter engine to query audit history by:
  * Actor / User ID
  * Event Type (`ROLE_CREATED`, `PRIVILEGE_GRANTED`, `POLICY_ATTACHED`, `LOGIN_FAILED`)
  * Target Object (`DATABASE`, `SCHEMA`, `TABLE`, `COLUMN`)
  * Date Range & Session ID
* **Visual Anomaly Detection:** Highlights unusual activity spikes (e.g., bulk permission grants after business hours).

### 3.4. Automated Storage Archiving & SIEM Integration
* Automated cold-storage pipeline pushing immutable audit logs to S3 / GCS / Azure Blob storage for multi-year retention compliance.
* Native real-time streaming connectors to SIEM platforms (**Splunk, Datadog, Microsoft Sentinel, Elastic**).

---

## 4. Audit Log Event Schema Architecture

```json
{
  "event_id": "evt_987456321",
  "timestamp": "2026-08-07T16:15:00Z",
  "platform": "SNOWFLAKE",
  "account_id": "XY12345",
  "actor": {
    "sso_email": "jane.doe@company.com",
    "db_user": "JDOE",
    "client_ip": "192.0.2.45",
    "mfa_verified": true
  },
  "event_type": "GRANT_PRIVILEGE",
  "details": {
    "privilege": "SELECT",
    "target_object": "PROD_FINANCE.SENSITIVE_LEDS.PAYROLL",
    "granted_to_role": "PROD_FINANCE_ANALYST",
    "change_request_id": "CR-2026-0892"
  },
  "compliance_flags": {
    "is_out_of_band": false,
    "contains_sensitive_data": true
  }
}
```
