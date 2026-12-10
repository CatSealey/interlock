# Sensitivity Labels Tab - Detailed Governance Features

## Overview
The **Sensitivity Labels** tab provides full governance over sensitive data identification, data classification, privacy policy enforcement, and compliance tracking (GDPR, HIPAA, CCPA, SOC2). It automates the discovery of PII/PHI/PCI data and synchronizes dynamic masking and access policies across databases.

---

## 1. Management Difficulties Addressed

* **Undiscovered PII/PHI Creep:** Free-text fields, staging tables, or newly created columns containing sensitive customer information (SSN, credit card numbers, passwords) without security awareness.
* **Manual Tagging Bottlenecks:** Security teams cannot manually inspect thousands of database columns across multiple accounts to apply appropriate classification tags.
* **Policy Enforcement Drift:** Security policies declared in compliance documents are not consistently enforced at the database engine level, leaving raw sensitive data visible to unauthorized roles.
* **Audit Trail Deficits:** Inability to demonstrate to external auditors exactly who accessed PII data, when, and under what business justification.

---

## 2. Core Governance Features & Workflow

### A. Automated Sensitive Data Discovery Engine
* **Regex & Pattern Recognizer:** Scans column data samples and column names against pre-built pattern libraries:
  * **PII:** SSN, Email, Phone Number, Driver's License, Full Name, IP Address.
  * **Financial / PCI:** Credit Card (Luhn algorithm checked), Bank IBAN, Account Numbers.
  * **PHI / Health:** ICD-10 Diagnosis Codes, Patient IDs, Medical Record Numbers (MRN).
* **ML Semantic Classifier:** Uses NLP embedding models to evaluate column context (e.g., recognizing that `usr_addr_ln1` contains street addresses even if the column name is cryptic).
* **Classification Hierarchy:** Standardizes classification levels across the organization:
  * `PUBLIC`
  * `INTERNAL`
  * `CONFIDENTIAL`
  * `RESTRICTED_PII`
  * `RESTRICTED_PHI`
  * `RESTRICTED_FINANCIAL`

### B. Automated Policy Synchronization Engine
* **Snowflake Native Tag Sync:** Automatically applies Snowflake Tags (`ALTER TABLE ... SET TAG governance.sensitivity = 'RESTRICTED_PII'`).
* **Dynamic Data Masking Policy Manager:**
  * Defines central masking policies once in InterLock and deploys native SQL policy objects to Snowflake (`CREATE MASKING POLICY`).
  * Applies appropriate mask functions based on user role (e.g., `Full Hash`, `Partial Redaction: XXX-XX-1234`, `Email Anonymization: a***@domain.com`).
* **Row-Level Security (RLS) & Entitlement Policies:** Maps user entitlement attributes to database row filters (e.g., regional data filtering where `US_ANALYST` only sees `REGION = 'US'`).

### C. Sensitive Data Access Tracking & Audit Trail
* **Access Telemetry Analytics:** Ingests Snowflake `ACCESS_HISTORY` to track every query that read or wrote columns tagged with `RESTRICTED_*` labels.
* **Anomalous Access Detection:** Alerts security teams on unusual behavior (e.g., a user querying 50,000 PII records after hours or exporting large result sets).
* **Auditor-Ready Compliance Reports:** 1-click exportable compliance verification reports for GDPR, HIPAA, and SOC2 audits detailing active tags, enforced masking policies, and access logs.

---

## 3. Step-by-Step UI Workflow & Configuration

```
Data Governance → Sensitivity Labels
 ├── [Tab] Discovery & Classification Inbox (AI/Pattern detected sensitive columns)
 ├── [Tab] Label & Taxonomy Manager (Configure classification levels & tags)
 ├── [Tab] Masking & RLS Policy Studio (Map roles to redaction & filtering rules)
 └── [Tab] Sensitive Access Audit (Audit trail of who accessed sensitive data)
```

1. **Auto-Scan & Discover:** The engine scans database columns and queues prospective matches in the *Classification Inbox*.
2. **Review & Confirm Tags:** Security Stewards accept or adjust the classification label with 1-click actions.
3. **Deploy Masking Policies:** Select a label (`RESTRICTED_PII`) and bind it to a Masking Policy (e.g., Redact for `ANALYST`, Full Access for `COMPLIANCE_OFFICER`).
4. **Audit Access & Enforcement:** View real-time audit graphs showing PII query volumes and verify that masked roles receive redacted query outputs.
