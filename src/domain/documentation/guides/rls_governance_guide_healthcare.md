# Row-Level Security Governance Implementation Guide

**Multi-Platform Edition:** SQL Server · Power BI · Snowflake · Azure Synapse  
**Version 2.2** | For Internal & Client Use  
**Prepared by** Cat Sealey – InterWorks – May 2026

---

## What is Row-Level Security?

Row-Level Security (RLS) is a database and data platform feature that restricts which rows of data a user can read or write, based on their identity, role, or attributes — without requiring separate tables or views for each user group.

Unlike Role-Based Access Control (RBAC), which determines whether a user can access a table or report at all, RLS operates *inside* a data object and filters the results a user sees based on a predicate or policy evaluated at query time.

### The Key Distinction

| Question | Answer | Determined By |
|---|---|---|
| **Can this user access this table?** | Yes/No | RBAC |
| **Which rows can they see?** | Filtered subset | RLS |

**Both controls are necessary:**
- RLS without RBAC is unenforceable
- RBAC without RLS exposes all rows to anyone granted table-level access

### Why RLS Matters in Healthcare

Healthcare data estates are among the most sensitive environments RLS is applied to. The nature of healthcare data means that row-level filtering is not just a convenience — it is often a legal and regulatory requirement.

**Real-world scenarios:**

| Scenario | Without RLS | With RLS |
|---|---|---|
| Clinician queries patient table | Returns all patients across all wards, sites, and care pathways | Returns only patients under that clinician's care or within their registered service |
| Finance analyst runs payroll report | Returns salary data for all staff across all departments | Returns only the departments/cost centres authorized to view |
| Ward manager views bed occupancy | Returns occupancy for all wards across all sites | Returns only the wards within that manager's operational scope |
| Auditor queries prescribing data | Full prescribing history across all clinicians/drugs | Filtered to the audit scope defined in the RLS policy |
| Power BI report shared broadly | Every recipient sees all rows | Each recipient sees only rows their RLS role permits |

---

## Section 1: Core RLS Concepts

The building blocks your governance model must address.

### 1.1 Predicate-Based Filtering

RLS works by attaching a filter predicate to a table or dataset. Every query against that object automatically has the predicate applied — the user cannot bypass it by writing a different query.

The predicate is a Boolean expression that evaluates to:
- **TRUE** for rows the current user is permitted to see
- **FALSE** or **NULL** for rows they are not

Rows returning FALSE are silently excluded — the user never knows they exist.

**Example: SQL Server RLS filter predicate**

```sql
CREATE FUNCTION dbo.rls_patient_filter(@ward_code AS NVARCHAR(10))
RETURNS TABLE WITH SCHEMABINDING AS
RETURN SELECT 1 AS result
       WHERE @ward_code IN (
           SELECT ward_code FROM dbo.user_ward_assignments
           WHERE username = USER_NAME()
       );

-- Attach to the patient table
CREATE SECURITY POLICY PatientRowFilter
ADD FILTER PREDICATE dbo.rls_patient_filter(ward_code) ON dbo.patients
WITH (STATE = ON);
```

### 1.2 Filter vs Block Predicates

| Predicate Type | Applies To | Behaviour |
|---|---|---|
| **Filter predicate** | SELECT queries | Silently removes rows the user cannot see. User gets a result set as if those rows don't exist. |
| **Block predicate (AFTER INSERT)** | INSERT operations | Prevents users from inserting rows they would not be able to read back — prevents data injection. |
| **Block predicate (AFTER UPDATE)** | UPDATE operations | Prevents updating a row such that it moves outside the user's visible scope — prevents data exfiltration. |
| **Block predicate (BEFORE UPDATE/DELETE)** | UPDATE / DELETE | Prevents modifying or deleting rows the user cannot see — prevents blind deletion attacks. |

### 1.3 RLS Implementation Patterns

There are three main architectural patterns for implementing RLS:

| Pattern | How It Works | Best For | Governance Consideration |
|---|---|---|---|
| **Session Context / User Identity** | Predicate evaluates current database user or session context variable set at login | Systems where each user has their own database login or app passes identity securely | Must verify that application cannot spoof the identity passed to the predicate |
| **Attribute-Based (Lookup Table)** | Predicate joins to a mapping table that assigns users to the rows they can see (e.g. user → ward → patients) | Complex, role-driven access with many-to-many user/data relationships | The mapping table becomes a critical governance asset — requires its own access controls and audit trail |
| **Claim / Token-Based (Power BI, Snowflake)** | Predicate evaluates a claim or attribute embedded in user's authentication token or session | SaaS platforms and embedded analytics where database-level users are not practical | Token integrity and claim accuracy are critical — misconfigured claims expose all data |

---

## Section 2: Data Classification & RLS Tiers

### Mapping Sensitivity to Enforcement Level

RLS governance must align with data sensitivity. Higher sensitivity data requires stricter enforcement.

#### Tier 1: Public / Internal Only
- **Data Characteristics:** Aggregated, anonymized, or non-sensitive internal data
- **RLS Requirement:** Optional. RLS may not be necessary if data is already anonymized at source.
- **Example:** Annual department headcount summary

#### Tier 2: Confidential
- **Data Characteristics:** Sensitive operational data requiring role-based filtering
- **RLS Requirement:** Required. RLS policies must filter by role or organizational unit.
- **Example:** Department budget data (finance team sees their departments only)

#### Tier 3: Restricted / Highly Sensitive
- **Data Characteristics:** Personal, clinical, financial, or regulated data
- **RLS Requirement:** Mandatory. Multi-layer RLS policies. Requires attribute-based access.
- **Example:** Patient records (clinician sees their patients only), salary data (managers see their teams only)

#### Tier 4: Confidential + Audit-Sensitive
- **Data Characteristics:** Regulated data with audit/forensic requirements
- **RLS Requirement:** Mandatory + enhanced logging. Every row access logged independently.
- **Example:** Prescribing data (GDPR, audit trail required), PHI (HIPAA audit log)

---

## Section 3: Designing an RLS Framework

### 3.1 Step 1: Identify Data Objects Requiring RLS

Conduct a data discovery to identify all tables/datasets that contain sensitive or regulated data.

**For each data object, document:**
- Table/dataset name
- Data sensitivity tier (1-4 above)
- Regulatory drivers (GDPR, HIPAA, etc.)
- Current access pattern (who accesses it today?)
- Desired access pattern (who should access it post-RLS?)

### 3.2 Step 2: Define the Filtering Dimension

RLS filtering is based on a dimension — a grouping variable that determines which rows a user can see.

**Common filtering dimensions in healthcare:**

| Dimension | Example | User Sees |
|---|---|---|
| **Ward/Department** | Ward Code | Only their assigned wards' patients |
| **Clinician/Team** | Clinician ID | Only their patients |
| **Organizational Unit** | Cost Centre | Only their department's staff |
| **Geographic Location** | Site Code | Only their site's data |
| **Care Pathway** | Service Line | Only their service's patients |

**Golden Rule:** The filtering dimension must map 1:1 or M:1 to the user's role. A user cannot see two unrelated care pathways.

### 3.3 Step 3: Define Access Control Mappings

Create a mapping table that associates users/roles to the dimension values they can access.

**Example: User-Ward Mapping (SQL Server)**

```sql
CREATE TABLE dbo.user_ward_assignments (
    user_id INT,
    username NVARCHAR(100),
    ward_code NVARCHAR(10),
    assignment_effective_from DATE,
    assignment_effective_to DATE,
    assigned_by NVARCHAR(100),
    assigned_date DATETIME DEFAULT GETDATE()
);

-- Example data
INSERT INTO dbo.user_ward_assignments VALUES
  (101, 'dr.smith@hospital.org', 'WARD_A1', '2026-01-01', NULL, 'hr_admin', '2026-01-01'),
  (102, 'nurse.jones@hospital.org', 'WARD_A1', '2026-02-01', NULL, 'ward_manager', '2026-02-01'),
  (102, 'nurse.jones@hospital.org', 'WARD_A2', '2026-03-15', NULL, 'ward_manager', '2026-03-15');
```

**Critical governance points:**
- Access mappings are the source of truth for who sees what
- Every access assignment must have a business reason
- Mappings must be auditable (track who assigned, when, why)
- Expired assignments (effective_to < TODAY) must be enforced

### 3.4 Step 4: Test RLS Policies

Before deploying, test that:

1. **Authorized users see their data** — run queries as each role; verify expected rows returned
2. **Unauthorized users see nothing** — run queries as roles without permission; verify empty result set
3. **Cross-boundary isolation** — user A cannot see user B's data
4. **Edge cases** — test users with multiple assignments, transition periods, expired access

---

## Section 4: RLS in Snowflake

Snowflake implements RLS via Dynamic Data Masking and Row Access Policies.

### 4.1 Row Access Policies

```sql
-- Create a mapping table
CREATE TABLE user_data_access (
    username VARCHAR,
    accessible_department VARCHAR
);

-- Create the RLS policy
CREATE ROW ACCESS POLICY patient_rls
AS (current_user_name VARCHAR) RETURNS BOOLEAN ->
  EXISTS (
    SELECT 1 FROM user_data_access
    WHERE username = CURRENT_USER()
    AND accessible_department = CURRENT_DEPARTMENT()
  );

-- Apply to table
ALTER TABLE patients ADD ROW ACCESS POLICY patient_rls
ON (department);
```

### 4.2 Column-Level Masking

```sql
-- Mask SSN for users without privilege
CREATE MASKING POLICY ssn_mask AS (val VARCHAR) RETURNS VARCHAR ->
  CASE
    WHEN CURRENT_ROLE() IN ('COMPLIANCE_AUDITOR', 'ADMIN')
      THEN val
    ELSE 'XXX-XX-' || RIGHT(val, 4)
  END;

-- Apply to column
ALTER TABLE patients MODIFY COLUMN ssn
SET MASKING POLICY ssn_mask;
```

---

## Best Practices

✅ **Principle of Least Privilege** — each user sees minimum rows needed for their role  
✅ **Mapping Table Governance** — access mappings audited, versioned, and reviewed quarterly  
✅ **Test All Scenarios** — authorized access works; unauthorized access fails silently  
✅ **Document Filtering Logic** — every policy must have clear documentation of what it filters and why  
✅ **Monitor RLS Impact** — track query performance; RLS adds filtering overhead  
✅ **Audit Access** — log every row access, especially for Tier 3-4 data  
✅ **Exception Handling** — formal process for temporary access outside normal RLS  
✅ **Regular Validation** — quarterly review confirming access mappings still correct

---

**For questions or implementation support, contact your data governance team.**
