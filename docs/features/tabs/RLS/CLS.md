# Specification: Column-Level Security (CLS) Governance Tab

## 1. Executive Overview & Management Pain Points

Column-Level Security (CLS) controls visibility into sensitive data columns (e.g., PII, PHI, PCI, salaries) by applying masking policies that redact, hash, tokenize, or partially obfuscate column values based on user entitlements. Key enterprise challenges include:

* **Breaking Downstream Applications:** Hard masking on join keys or aggregated columns causes SQL queries in Tableau/Looker or backend microservices to fail or yield incorrect groupings.
* **Inconsistent Masking Rules:** Same field (e.g., `SSN`) masked as `XXX-XX-1234` in one table and `HASH_SHA256()` in another.
* **Lack of Impact Analysis:** High fear among security admins of applying masking because they don't know which analytics dashboards or downstream ETL models will break.
* **Role Hierarchy Leakage:** Inherited roles receiving unmasked privileges accidentally through nested role assignments.

This specification details the **CLS Governance Tab**, providing end-to-end administration, masking transformation library management, downstream dependency tracking, and dynamic policy execution.

---

## 2. Tab Architecture & UI Layout

The CLS Tab consists of 4 main operational zones:

1. **Direct Column Policy Assignment**: Binding masking definitions to specific table columns.
2. **Masking Transformation Library**: Catalog of reusable obfuscation functions.
3. **Downstream Lineage & Impact Predictor**: Visual graph showing impacted BI reports & SQL views.
4. **Conditional & Differential Access Matrix**: Role/Attribute-based visibility rules.

```
+---------------------------------------------------------------------------------------------------+
|  [RLS Governance]   [CLS Governance]   [Tag-based DDM]   [Policy Review]   [Coverage Dashboard]   |
+---------------------------------------------------------------------------------------------------+
| TARGET TABLE: FINANCIAL_DB.PAYROLL.EMPLOYEE_SALARIES                                             |
|                                                                                                   |
| COLUMN LISTING & MASKING STATUS:                                                                  |
| [Search Column...]                                                                                |
| Column Name    | Data Type   | Sensitivity | Current Policy Applied       | Status             |
| ---------------+-------------+-------------+------------------------------+------------------- |
| EMP_ID         | VARCHAR(32) | Public      | None                         | Unprotected        |
| SSN            | VARCHAR(11) | PII / High  | MASK_SSN_PARTIAL_REDACT      | [ Active ]         |
| BASE_SALARY    | NUMBER(12,2)| Confidential| MASK_NUMERIC_ROUND_THOUSAND  | [ Draft Pending ]  |
| IBAN           | VARCHAR(34) | PCI         | MASK_FULL_REDACTION          | [ Active ]         |
+---------------------------------------------------------------------------------------------------+
| MASKING RULE CONFIGURATOR (Selected: BASE_SALARY)                                                 |
| Transformation Type: [ Partial Mask / Rounding v ]                                               |
| - Unmasked Roles : FINANCIAL_CONTROLLER, HR_ADMIN                                                 |
| - Partial Mask   : REGIONAL_MGR (Rounds to nearest $10,000)                                     |
| - Full Mask      : ALL_OTHER_ROLES (Returns NULL)                                                |
|                                                                                                   |
| IMPACT ANALYSIS: 14 Downstream Views, 2 Looker Dashboards depend on BASE_SALARY                   |
| [ PREVIEW TRANSFORMED OUTPUT ] [ APPLY MASKING POLICY ]                                           |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Masking Transformation Library

Provides standard and custom obfuscation patterns:

* **Full Redaction:** Returns `NULL`, `'***MASKED***'`, or `0`.
* **Partial Redaction:** Formats like `XXX-XX-6789` for SSN or `4111-XXXX-XXXX-1111` for Credit Cards.
* **Hashing / One-Way Tokenization:** `SHA256(val || salt)` for anonymized analytics joins.
* **Format-Preserving Encryption (FPE):** Replaces digits with synthetic digits maintaining valid string lengths and regex formats.
* **Differential / Noise Addition:** Adds random noise to numeric aggregate values (e.g., salaries) for generalized analytics without revealing exact figures.

### 3.2 Downstream Lineage & Impact Analysis

* Integrates with Snowflake `ACCOUNT_USAGE.OBJECT_DEPENDENCIES` and parsing ASTs to identify views, materialized views, and BI tools consuming the targeted column.
* **Breaking Change Warning System:**
* Flags if a column is used in `GROUP BY`, `JOIN ON`, or primary key constraints.
* Warns: *"Applying Hash Masking to SSN will break View `V_MONTHLY_PAYROLL_JOIN` because it performs a string length check."*



### 3.3 Conditional & Multi-Valued Masking

* Supports evaluating multiple input columns inside the masking expression (e.g., mask `DIAGNOSIS_CODE` only if `PATIENT_CONSENT_GIVEN = FALSE`).
* Dynamic DataType preservation ensures Snowflake compiler compatibility (e.g., a `DATE` column must return a masked `DATE` such as `1900-01-01`, not a `VARCHAR`).

---

## 4. Multi-Database Abstraction Layer

| Concept | Snowflake Native | Databricks Unity Catalog | PostgreSQL |
| --- | --- | --- | --- |
| **Object Type** | `MASKING POLICY` | `COLUMN MASK` | Custom View / Extension |
| **Binding Mechanism** | `ALTER TABLE ... MODIFY COLUMN ... SET MASKING POLICY` | `ALTER TABLE ... ALTER COLUMN ... SET MASK` | View definition or Postgres Anonymizer |
| **Data Type Strictness** | Strict return type match required | Strict return type match required | Dynamic |

---

## 5. REST API & Data Schema

### CLS Policy Schema (`JSON`)

```json
{
  "cls_policy_id": "cls-pol-44012",
  "policy_name": "MASK_SSN_PARTIAL_REDACT",
  "return_type": "VARCHAR",
  "signature_type": "VARCHAR",
  "transformation_logic": "CASE WHEN IS_ROLE_IN_SESSION('HR_PAYROLL') THEN val WHEN IS_ROLE_IN_SESSION('AUDITOR') THEN CONCAT('XXX-XX-', RIGHT(val, 4)) ELSE 'XXX-XX-XXXX' END",
  "applied_targets": [
    {
      "database": "FINANCIAL_DB",
      "schema": "PAYROLL",
      "table": "EMPLOYEE_SALARIES",
      "column": "SSN"
    }
  ]
}

```

---

## 6. Edge Cases & Exception Handling

* **Type Coercion Failures:** Ensures numeric masking expressions return `NUMBER` types and timestamps return `TIMESTAMP` to prevent runtime query execution errors.
* **Unmasking in Materialized Views:** Restricts applying masking on columns used in materialized views where Snowflake limits non-deterministic functions.
* **Nested JSON / Variant Columns:** Provides specific JSON path masking functions (e.g., `OBJECT_INSERT(payload, 'ssn', 'MASKED')`) for semi-structured Snowflake `VARIANT` data.
