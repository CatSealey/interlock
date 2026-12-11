# Specification: SoD Conflict Matrix & Rule Definition Tab

## 1. Executive Overview & Management Pain Points
Segregation of Duties (SoD) is a foundational risk management discipline designed to prevent fraud, operational errors, and unauthorized transactions by ensuring incompatible duties are not assigned to a single identity. When managing enterprise data platforms like Snowflake, governance teams face major operational pain points:
- **Role Hierarchy & Inheritance Complexity:** Snowflake supports deep, arbitrary role hierarchies (`GRANT ROLE A TO ROLE B`). A user may not appear to have conflicting roles directly, but indirect inheritance creates invisible toxic combinations.
- **Coarse vs. Fine-Grained Conflicts:** Defining conflicts purely at the role level fails when roles are overly broad. Governance teams need the ability to define conflicts down to specific object privileges (e.g., `CREATE TABLE` vs `DROP TABLE`, or writing to payment tables vs approving payments).
- **Static vs. Dynamic Role Evaluation:** Inability to evaluate conflict rules dynamically as user roles or warehouse access privileges change over time.
- **Vendor & Database Lock-In:** Conflict definitions tied strictly to Snowflake role syntax (`ACCOUNTADMIN`, `SECURITYADMIN`), preventing re-use across multi-database environments like Databricks or BigQuery.

This specification details the **SoD Conflict Matrix Tab**, providing a centralized control plane for defining, risk-tiering, and managing toxic role/privilege combinations across single and multi-database architectures.

---

## 2. Tab Architecture & UI Layout

The Conflict Matrix Tab consists of 4 main operational zones:
1. **Interactive Conflict Grid / Matrix View**: Visual N x N matrix showing defined toxic role pairs.
2. **Rule Definition & Attribute-Based Builder**: Visual builder for defining privilege-level and role-level incompatibilities.
3. **Risk Tiering & Remediation Policy Manager**: Setting severity levels (Critical, High, Medium, Low) and enforcement actions.
4. **Sector Template & Catalog Library**: Pre-built rule templates (SOX, HIPAA, PCI-DSS, FedRAMP).


```

+---------------------------------------------------------------------------------------------------+
|  [Conflict Matrix]   [Violation Scanner]   [Break-Glass Exceptions]   [Exception Audit]            |
+---------------------------------------------------------------------------------------------------+
| RULE CATALOG & MATRIX VIEW                                                                        |
| Target Engine: [ Snowflake (v1) ]   Industry Template: [ Financial Services (SOX) v ]             |
| Search Rule: [               ]      Filter Severity: [ All Severities v ]                         |
|                                                                                                   |
| Rule ID    | Incompatible Role A  | Incompatible Role B  | Risk Level  | Enforcement Action       |
| -----------+----------------------+----------------------+-------------+------------------------- |
| SOD-FIN-01 | TRADER               | TRADE_APPROVER       | CRITICAL    | Block Assignment         |
| SOD-FIN-02 | INVOICE_PREPARER     | INVOICE_APPROVER     | HIGH        | Require Dual Approval    |
| SOD-SYS-01 | ACCOUNTADMIN         | SECURITYADMIN        | CRITICAL    | Block & Alert            |
| SOD-DAT-01 | DATA_ANALYST         | DATA_AUDITOR         | MEDIUM      | Monitor & Log            |
+---------------------------------------------------------------------------------------------------+
| RULE EDITOR (Selected: SOD-FIN-01 - TRADER vs TRADE_APPROVER)                                     |
| Rule Name  : Toxic Pair: Trading Execution & Approval                                            |
| Risk Level : [ CRITICAL v ] (Critical = Absolute Violation, No Permanent Exception)                |
| Definition Type: [ Role-Based (RBAC) v ] [ Fine-Grained Privilege Pair ]                          |
|                                                                                                   |
| Role A (Execution) : ROLE_FINANCE_TRADER (or Privileges: INSERT/UPDATE on TRADES table)          |
| Role B (Approval)  : ROLE_FINANCE_APPROVER (or Privileges: UPDATE STATUS on TRADES_APPROVAL)      |
|                                                                                                   |
| Mitigation Control Requirements:                                                                  |
| [X] Mandate business justification on attempt                                                     |
| [X] Block assignment automatically in Snowflake via webhook                                       |
|                                                                                                   |
| [ SAVE RULE ] [ DUPLICATE RULE ] [ TEST RULE AGAINST CURRENT WAREHOUSE ]                          |
+---------------------------------------------------------------------------------------------------+

```

---

## 3. Core Features & Functional Requirements

### 3.1 N x N Visual Conflict Matrix
- Interactive grid mapping Role A (rows) against Role B (columns).
- Color-coded severity cells (Red = Critical, Orange = High, Yellow = Medium, Blue = Low).
- Clicking any cell opens the detailed rule editor or initiates a quick-creation workflow.

### 3.2 Fine-Grained Privilege & Role Rule Engine
- **Role-Level Rules:** Bansi pairs like `ROLE_A` + `ROLE_B`.
- **Privilege-Level Rules (Deep Granularity):** Defines incompatibilities based on explicit SQL permissions (e.g., `GRANT INSERT ON TABLE PAYOUTS` combined with `GRANT UPDATE ON TABLE PAYOUT_APPROVALS`).
- **Inheritance Awareness:** Evaluation engine recursively expands role-hierarchy trees in Snowflake (`SHOW GRANTS TO ROLE ...`) to resolve effective privileges before applying toxic pair checks.

### 3.3 Risk Tiering & Automated Enforcement Actions
- **CRITICAL:** Absolute prohibition. Assignment attempts are automatically blocked via InterLock hooks/webhooks; no permanent exceptions permitted.
- **HIGH:** Assignment blocked by default; requires dual-approval workflow (Business Owner + Compliance Lead) with mandatory expiration.
- **MEDIUM / LOW:** Allowed with automated warning, logged for quarterly attestation, triggers enhanced audit logging during active usage.

### 3.4 Pre-Built Regulatory Rule Catalog
- Includes out-of-the-box rule sets tailored for key compliance frameworks:
  - **SOX / Financial:** Separation of payment creation, approval, and reconciliation.
  - **Healthcare (HIPAA):** Separation of patient record creation, treatment authorization, and billing.
  - **Data Governance:** Separation of data stewardship, data auditing, and administrative access (`ACCOUNTADMIN`).

---

## 4. Multi-Database Abstraction Layer

| Governance Concept | Snowflake Native | Databricks Unity Catalog | PostgreSQL / Redshift |
| :--- | :--- | :--- | :--- |
| **Identity Object** | `ROLE`, `USER` | `Group`, `Service Principal`, `User` | `ROLE`, `USER` |
| **Privilege Model** | Explicit Grants + Role Trees | Account / Workspace Groups | Grant Tables / Schema Privileges |
| **Policy Enforcement** | InterLock Webhook / Direct Revoke | Databricks REST API Entitlements | SQL DDL Hook / Security Extension |

---

## 5. REST API & Data Schema

### Conflict Rule Definition Schema (`JSON`)
```json
{
  "rule_id": "SOD-FIN-01",
  "rule_name": "TRADER_VS_TRADE_APPROVER",
  "description": "Prevents the same identity from executing trades and approving them.",
  "risk_level": "CRITICAL",
  "industry_framework": "SOX",
  "incompatible_pair": {
    "side_a": {
      "type": "ROLE",
      "identifier": "ROLE_FINANCE_TRADER",
      "required_privileges": ["INSERT ON TABLE TRADES"]
    },
    "side_b": {
      "type": "ROLE",
      "identifier": "ROLE_FINANCE_APPROVER",
      "required_privileges": ["UPDATE ON TABLE TRADE_APPROVALS"]
    }
  },
  "enforcement_action": "BLOCK_ASSIGNMENT",
  "exception_allowed": false,
  "created_by": "compliance_admin@company.com",
  "last_updated": "2026-08-01T10:00:00Z"
}

```

---

## 6. Edge Cases & Exception Handling

* **Circular Role Grants:** Handles infinite loops in nested Snowflake role inheritance (e.g., Role A -> Role B -> Role C -> Role A) during evaluation using directed acyclic graph (DAG) traversal algorithms.
* **Future Grants in Snowflake:** Detects when Snowflake `GRANT ... ON FUTURE TABLES` inadvertently grants toxic privilege combinations to lower-tier roles.
* **Multi-Role Active Sessions:** Evaluates conflicts in Snowflake session contexts where secondary roles are activated (`USE SECONDARY ROLES ALL`).
