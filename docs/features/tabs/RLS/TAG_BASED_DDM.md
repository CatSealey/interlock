# Specification: Tag-Based Dynamic Data Masking (DDM) Governance Tab

## 1. Executive Overview & Management Pain Points

Column-by-column security policy application scales poorly in enterprise data platforms with thousands of tables. Tag-Based Dynamic Data Masking (DDM) solves this by decoupling policy creation from table schemas: policies are attached to **Tags** (e.g., `TAG_CONFIDENTIALITY = 'PII'`), and any column tagged automatically inherits the masking rule. Pain points include:

* **Untagged Asset Blind Spots:** New tables created by data engineers bypass security because tags were not applied at creation.
* **Tag Collision & Conflicts:** A column assigned two distinct tags (e.g., `PII_SSN` and `PCI_CARD`) with competing masking policies causing silent policy override or execution errors.
* **Propagation Drops:** Tags on underlying physical tables failing to propagate to downstream database views or secure views.
* **Taxonomy Drift:** Uncontrolled proliferation of custom, unstandardized tag names across departments (e.g., `PII`, `pii_data`, `Sensitive_Info`).

This specification details the **Tag-Based DDM Governance Tab**, offering tag taxonomy management, automated discovery rules, conflict resolution, and central policy binding.

---

## 2. Tab Architecture & UI Layout

The Tag-Based DDM Tab is divided into 4 primary functional areas:

1. **Tag Taxonomy & Hierarchy Manager**: Central dictionary of enterprise compliance tags.
2. **Policy-to-Tag Binding Engine**: Linking masking policies directly to tag key-value pairs.
3. **Auto-Tagging & Propagation Rules**: Pattern-based auto-assignment engine.
4. **Tag Conflict & Override Matrix**: Hierarchy resolution for multi-tagged assets.

```
+---------------------------------------------------------------------------------------------------+
|  [RLS Governance]   [CLS Governance]   [Tag-based DDM]   [Policy Review]   [Coverage Dashboard]   |
+---------------------------------------------------------------------------------------------------+
| TAG TAXONOMY CATALOG                                                                              |
| Tag Key               | Allowed Values           | Assigned Policy          | Tagged Columns      |
| ----------------------+--------------------------+--------------------------+-------------------- |
| GOV.CONFIDENTIALITY   | PUBLIC, INTERNAL, PII    | MASK_GENERIC_STRING      | 1,420 columns       |
| GOV.PII_TYPE          | SSN, EMAIL, PHONE, IBAN  | [Policy per Value v]     | 850 columns         |
| GOV.FINANCIAL_RESTRICT| HIGH_SENSITIVE, GENERAL  | MASK_NUMERIC_CURRENCY    | 310 columns         |
+---------------------------------------------------------------------------------------------------+
| POLICY-TO-TAG BINDING (Selected Tag Value: GOV.PII_TYPE = 'SSN')                                  |
| Bound Masking Policy: MASK_SSN_PARTIAL_REDACT                                                     |
| Enforcement Level    : [ Strict Global Enforcement ]                                              |
| Engine Translation   : APPLY MASKING POLICY MASK_SSN_PARTIAL_REDACT ON TAG GOV.PII_TYPE            |
|                                                                                                   |
| CONFLICT RESOLUTION RULES                                                                         |
| If Column has multiple tags, Priority Order:                                                      |
| 1. GOV.PCI_TYPE (Priority 100)  2. GOV.PII_TYPE (Priority 80)  3. GOV.CONFIDENTIALITY (Priority 20) |
| [ AUTO-DISCOVER & TAG UNPROTECTED COLUMNS ] [ COMMIT TAG BINDINGS ]                               |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 Tag Taxonomy & Hierarchy Control

* Centralized dictionary enforcing allowed values (e.g., `GOV.PII_TYPE` can ONLY be set to `EMAIL`, `SSN`, `PHONE`, `PASSPORT`).
* Prevents creation of arbitrary, non-compliant free-text tags by database users.

### 3.2 Automated Tag Discovery & Pattern Matching

* **Regex & Column Name Scanners:** Automatically flags untagged columns matching pattern rules (e.g., `.*ssn.*`, `.*tax_id.*`, `.*email.*`, `.*credit_card.*`).
* **Data Profiling Triggers:** Scans sample row contents using regex patterns to detect unflagged PII (e.g., detecting valid credit card numbers in a generic `NOTES` text column).

### 3.3 Tag-to-Policy Binding & Multi-Value Binding

* Binds a single Snowflake masking policy directly to a tag key or specific tag value pair:
* `APPLY MASKING POLICY mask_email_policy ON TAG gov.pii_type ALLOWING 'EMAIL';`


* Automatically updates all attached columns instantly across the entire data warehouse without running individual table DDL statements.

### 3.4 Conflict Detection & Priority Matrix

* Resolves scenarios where a column inherits multiple tags with attached masking policies.
* **Priority Scoring System:** Each tag is assigned a numeric priority weight. The engine enforces the policy attached to the higher priority tag and alerts the administrator of the conflict.

---

## 4. Multi-Database Abstraction Layer

| Concept | Snowflake Native | Databricks Unity Catalog | BigQuery |
| --- | --- | --- | --- |
| **Tag Object** | `CREATE TAG <name>` | Unity Catalog Tags | Policy Tags / Taxonomy |
| **Tag Masking Syntax** | `APPLY MASKING POLICY ... ON TAG` | Attribute-based Access Control (ABAC) | Data Catalog Policy Tag Binding |
| **Inheritance** | Automatic Table -> Column | Automatic Table -> Column | Dynamic Hierarchy |

---

## 5. REST API & Data Schema

### Tag-Policy Binding Schema (`JSON`)

```json
{
  "tag_binding_id": "tpb-99201",
  "tag_database": "GOVERNANCE_DB",
  "tag_schema": "TAGS",
  "tag_name": "PII_TYPE",
  "tag_value": "EMAIL",
  "bound_masking_policy": "GOVERNANCE_DB.POLICIES.MASK_EMAIL_PARTIAL",
  "priority_score": 90,
  "auto_apply_on_creation": true,
  "enforced_engines": ["SNOWFLAKE", "DATABRICKS"]
}

```

---

## 6. Edge Cases & Exception Handling

* **Tag Removal Cascades:** Removing a tag instantly unmasks columns. System requires double-confirmation and records a high-severity event in the audit log.
* **View Tag Propagation Loss:** Detects when a view created over a tagged table column loses its tag association in Snowflake and automatically re-applies tag lineage.
