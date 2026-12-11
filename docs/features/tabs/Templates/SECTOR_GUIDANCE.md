# Sector Guidance & Data Policy Tab

## 1. Overview & Business Value
The **Sector Guidance** tab translates complex regulatory compliance standards (HIPAA, PCI-DSS, SOX, GDPR, FedRAMP) into enforceable database security policies. It bridges the gap between legal/compliance teams and database engineers by providing industry-specific policy packs, dynamic data masking guidelines, and row-level security (RLS) enforcement models.

---

## 2. Management Difficulties Addressed
* **Regulatory Ambiguity:** Compliance frameworks specify "protect PII/PHI" but do not provide concrete Snowflake/database implementations.
* **Over-Exposed Sensitive Data:** Data engineers accidentally expose SSNs, credit card numbers, or clinical notes to business analysts due to missing dynamic masking.
* **Maintenance Burden of Row Security:** Complex multi-tenant or multi-region data filtering logic written manually in SQL becomes unmaintainable and slow.
* **Audit Failure Risk:** Inability to demonstrate to regulatory auditors how sector-specific controls are configured and verified down to the column level.

---

## 3. Core Governance Features & Controls

### 3.1. Sector Policy Packs
Pre-configured policy rulesets mapped to regulatory frameworks:
* **Healthcare & Life Sciences (HIPAA / HITECH):**
  * Automated identification and tag assignment for 18 HIPAA Safe Harbor identifiers.
  * Mandatory Row-Level Security (RLS) policies based on Patient-Clinician assignment mapping.
* **Financial Services (SOX / PCI-DSS / GLBA):**
  * Segregation of Duties (SoD) enforcement between trading systems and ledger reporting.
  * Dynamic Data Masking (DDM) for Credit Card Numbers (PAN), Bank Account Numbers, and Tax IDs.
* **Retail & E-Commerce (GDPR / CCPA):**
  * Right-to-be-forgotten execution helpers and consent-based row filtering policies.

### 3.2. Dynamic Data Masking (DDM) Orchestrator
* **Attribute-Based Policy Assignment:** Applies masking policies automatically based on column tags (`TAG: SENSITIVITY = HIGH_CONFIDENTIAL`).
* **Masking Visualizer:** UI tool to preview masked vs. unmasked outputs for different user roles (e.g., `FULL_ACCESS`, `PARTIAL_MASK`, `SHA2_HASH`).

### 3.3. Row-Level Security (RLS) Blueprint Engine
* **Determinant Column Mapping:** Configures entitlement tables mapping user session attributes (e.g., `CURRENT_USER()`, `CURRENT_ROLE()`) to row attributes (`REGION`, `DEPARTMENT_ID`, `CLINIC_ID`).
* **Performance-Optimized RLS Generator:** Compiles join-free SQL row access policies to minimize query execution overhead.

### 3.4. Sector Compliance Gap Analyzer
* Continuous background scanner evaluating database schemas against selected sector profiles.
* Generates a **Compliance Score Index (%)** and highlights unmasked PII/PHI columns.

---

## 4. Sector-Specific Control Matrix Example

| Sector | Regulation | Sensitive Data Attribute | Recommended Governance Policy | Implementation Control |
| :--- | :--- | :--- | :--- | :--- |
| **Healthcare** | HIPAA | Patient MRN / PHI | Dynamic Hash Masking + Row Filtering | Masking Policy + Row Access Policy on `PATIENT_ID` |
| **Finance** | PCI-DSS | Credit Card / PAN | Full String Masking (Show Last 4) | Platform DDM: `concat('XXXX-XXXX-XXXX-', right(card,4))` |
| **Retail** | GDPR | Customer Email / Address | Pseudonymization & Access Expiry | Determinant RLS + Session Timeouts |
