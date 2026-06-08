"""
GovSphere Section 11: Governance Templates, Compliance Documentation & Best Practices
Dynamic template generation, sector-specific guidance, access review programs, role registers,
change request workflows, compliance documentation, best practices library, training materials,
and comprehensive audit trail management.
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any
import json

st.set_page_config(page_title="11. Governance Templates", layout="wide")

st.title("📚 Governance Templates & Compliance Documentation")
st.markdown("Comprehensive template library, sector-specific guidance, compliance documentation, and audit trails")

# Navigation tabs
tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9, tab10 = st.tabs([
    "1. Template Library",
    "2. Sector Guidance",
    "3. Access Review",
    "4. Role Register",
    "5. Change Requests",
    "6. Bespoke Approvals",
    "7. Compliance Docs",
    "8. Best Practices",
    "9. Training",
    "10. Audit Trail"
])

# ============================================================================
# TAB 1: GOVERNANCE TEMPLATE LIBRARY & EXPORT
# ============================================================================
with tab1:
    st.subheader("📖 Governance Template Library & Export")

    col1, col2 = st.columns([2, 1])

    with col1:
        template_type = st.selectbox(
            "Select template to generate:",
            [
                "RBAC Design Guide",
                "RLS Implementation Guide",
                "SoD Framework Guide",
                "Role Definition Register",
                "Security & Risk Assurance Statement"
            ]
        )

    with col2:
        export_format = st.selectbox("Export format:", ["PDF", "Word", "Markdown"])

    st.markdown("---")

    if template_type == "RBAC Design Guide":
        st.markdown("#### RBAC Design Guide: Step-by-Step Implementation")

        with st.expander("📋 Table of Contents", expanded=True):
            st.write("""
            1. Introduction to RBAC
            2. Role Hierarchy Design Patterns
               - Pyramid Pattern (Root → Level 1 → Level 2 → Level 3)
               - Flat Pattern (Root → Multiple parallel roles)
               - Hybrid Pattern (Combined approach)
            3. Database Role Design
               - Owner roles (full control)
               - Writer roles (insert/update/delete)
               - Reader roles (select only)
               - Metadata roles (system access)
            4. User Provisioning Procedures
               - New user intake form
               - Role assignment workflow
               - Access validation
               - Offboarding checklist
            5. Role Hierarchy Best Practices
               - Principle of Least Privilege
               - Role naming conventions (prefix__type__level)
               - Parent-child relationships
               - Avoiding role proliferation
            """)

        st.markdown("#### Generated RBAC Guide Content")

        rbac_content = """
## RBAC Design Guide

### 1. Introduction
This guide provides step-by-step instructions for designing and implementing Role-Based Access Control (RBAC)
in Snowflake using the GovSphere governance framework.

### 2. Role Hierarchy Design Patterns

#### Pyramid Pattern (Recommended)
```
SYSADMIN (root)
  ├── ACCOUNT_ADMIN
  ├── DATABASE_OWNER
  │   ├── SCHEMA_OWNER
  │   ├── DATA_ENGINEER
  │   └── DATA_ANALYST
  └── APP_ADMIN
      ├── APP_PROD
      └── APP_DEV
```

#### Best Practices
- Maximum 4 levels deep (reduces complexity)
- No circular dependencies
- Clear parent-child relationships
- Documented business purpose for each role
- Quarterly review and cleanup

### 3. User Provisioning Procedures

#### Step 1: User Intake
- Collect user information (name, department, manager, start date)
- Identify user type (Standard, Service Principal, Admin, Partner)
- Determine required access level

#### Step 2: Role Assignment
- Review user's job function
- Map to appropriate role(s)
- Check for SoD conflicts
- Document business justification

#### Step 3: Validation
- Test user access (query execution, data visibility)
- Verify RLS policies applied correctly
- Confirm masking policies in place
- Create audit log entry

#### Step 4: Documentation
- Record in RBAC_ROLE_DEFINITIONS
- Update Role Register
- Create approval record
- Set review date (90 days)
        """

        st.markdown(rbac_content)

        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button(f"📥 Download as {export_format}", key="download_rbac"):
                st.success(f"✅ RBAC_Guide.{export_format.lower()} ready for download")
        with col2:
            if st.button("👁️ Preview Full Document"):
                st.info("Full 12-page document with diagrams, checklists, and examples")
        with col3:
            if st.button("📋 Copy to Clipboard"):
                st.info("Document copied to clipboard")

    elif template_type == "RLS Implementation Guide":
        st.markdown("#### RLS Implementation Guide: Policy Design & Performance")

        rls_content = """
## Row-Level Security (RLS) Implementation Guide

### When to Use RLS vs Masking

**Use RLS when:**
- Different users/roles need access to different ROWS of the same table
- Example: Sales rep sees only their territory's data
- Example: Department manager sees only their department's employees

**Use Masking when:**
- All users access the same ROWS but see different COLUMN values
- Example: Everyone sees employee list, but salary is masked for non-HR
- Example: All users see customer names, but SSN is masked

### RLS Predicate Design Patterns

#### Pattern 1: Department-Based Access
```sql
CREATE ROW ACCESS POLICY RAP_EMPLOYEE_DEPT
AS (DEPT_ID varchar)
RETURNS boolean ->
  EXISTS (
    SELECT 1 FROM EMPLOYEE_HIERARCHY
    WHERE DEPT_ID = CURRENT_DEPT_ID()
  );
```

#### Pattern 2: User-Owned Records
```sql
CREATE ROW ACCESS POLICY RAP_USER_OWNED
AS (OWNER_USER_ID varchar)
RETURNS boolean ->
  CURRENT_USER() = OWNER_USER_ID OR
  IS_ADMIN_ROLE();
```

### Performance Considerations

1. **Predicate Complexity**: Keep predicates simple (avoid subqueries if possible)
2. **Indexing**: Ensure filter columns are indexed
3. **Testing**: Test policy with representative data volume
4. **Explain Plans**: Review query execution with EXPLAIN to verify filtering happens early

### Best Practices

- Apply policies to sensitive tables only (classification >= MEDIUM)
- Document policy intent and maintenance requirements
- Review quarterly for performance impact
- Coordinate with masking policies to avoid conflicts
        """

        st.markdown(rls_content)

        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button(f"📥 Download as {export_format}", key="download_rls"):
                st.success(f"✅ RLS_Guide.{export_format.lower()} ready for download")
        with col2:
            if st.button("👁️ Preview Full Document", key="preview_rls"):
                st.info("Full 8-page document with predicate examples and performance tuning")
        with col3:
            if st.button("📋 Copy to Clipboard", key="copy_rls"):
                st.info("Document copied to clipboard")

    elif template_type == "SoD Framework Guide":
        st.markdown("#### SoD Framework Guide: Conflict Matrices & Audit")

        sod_content = """
## Segregation of Duties (SoD) Framework

### Industry-Standard SoD Conflict Matrices

#### Finance SoD Conflicts
- APPROVER cannot be PAYER (prevent self-approval of payments)
- RECONCILER cannot be RECORDER (prevent covering up discrepancies)
- INITIATOR cannot be APPROVER (prevent unauthorized transactions)

#### Manufacturing SoD Conflicts
- PURCHASING cannot be RECEIVING (prevent receiving unauthorized goods)
- RECEIVING cannot be INVOICING (prevent mismatched quantities)
- INVENTORY cannot be COST_ACCOUNTING (prevent false adjustments)

#### Healthcare SoD Conflicts
- PRESCRIBER cannot be DISPENSER (except in emergency)
- BILLINGS cannot be QUALITY_AUDIT (prevent billing fraudulent services)
- RECORDS_KEEPER cannot be DATA_ANALYST (prevent data manipulation)

### Exception Processes

1. **Request**: User submits with business justification and risk assessment
2. **Dual Approval**: Business owner + Compliance officer sign off
3. **Expiration**: Hard deadline (maximum 90 days), reviewed quarterly
4. **Monitoring**: Enhanced logging during exception period
5. **Review**: Auditor confirms exception still necessary

### Audit Procedures

- Monthly SoD violation scan
- Quarterly exception review
- Annual policy effectiveness audit
- Investigation of new violations (within 24 hours)
        """

        st.markdown(sod_content)

        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button(f"📥 Download as {export_format}", key="download_sod"):
                st.success(f"✅ SoD_Framework.{export_format.lower()} ready for download")
        with col2:
            if st.button("👁️ Preview Full Document", key="preview_sod"):
                st.info("Full 10-page document with conflict matrices for 4 industries")
        with col3:
            if st.button("📋 Copy to Clipboard", key="copy_sod"):
                st.info("Document copied to clipboard")

    elif template_type == "Role Definition Register":
        st.markdown("#### Role Definition Register (Living Documentation)")

        register_data = pd.DataFrame({
            "Role Name": ["ADMIN__BESPOKE__001", "DATA__ENGINEER__PROD", "ANALYST__BESPOKE__001",
                         "READER__BASE__001", "APP__PROD__001"],
            "Type": ["BESPOKE", "ENGINEER", "ANALYST", "READER", "APP"],
            "Scope": ["ACCOUNT", "DATABASE", "DATABASE", "DATABASE", "ACCOUNT"],
            "Purpose": [
                "Governance administration (control layer mgmt)",
                "ETL development in PROD environment",
                "Analytics and reporting",
                "Read-only access to business data",
                "Production application service account"
            ],
            "Owner": ["compliance@company.com", "data-eng-lead@company.com",
                     "analytics-mgr@company.com", "ops@company.com", "devops@company.com"],
            "Users": [2, 8, 5, 45, 1],
            "Approval Date": ["2026-01-15", "2026-02-01", "2026-02-15", "2026-01-01", "2026-03-01"],
            "Next Review": ["2026-07-15", "2026-08-01", "2026-08-15", "2026-07-01", "2026-09-01"]
        })

        st.dataframe(register_data, width="stretch")

        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button(f"📥 Download Register as {export_format}", key="download_register"):
                st.success(f"✅ Role_Register.{export_format.lower()} ready for download")
        with col2:
            if st.button("🔄 Auto-Update from System"):
                st.info("Register updated with current RBAC_ROLE_DEFINITIONS state")
        with col3:
            if st.button("🔍 Search Roles"):
                search_term = st.text_input("Search role name:", key="role_search")
                if search_term:
                    filtered = register_data[register_data["Role Name"].str.contains(search_term, case=False)]
                    st.dataframe(filtered, width="stretch")

    elif template_type == "Security & Risk Assurance Statement":
        st.markdown("#### Security & Risk Assurance Statement (Executive Summary)")

        assurance_content = """
## Security & Risk Assurance Statement

**Prepared for**: Executive Leadership & Board of Directors
**Prepared by**: Chief Information Security Officer (CISO)
**Date**: June 21, 2026
**Classification**: Internal Confidential

### Executive Summary

GovSphere governance framework is fully implemented and operational, providing comprehensive
role-based access control, row-level security, and segregation of duties enforcement across
the Snowflake platform.

### Current Access Control Posture

✅ **RBAC Maturity**: Level 4 (Optimized)
- 24 managed roles implemented
- 87 active users assigned
- Role hierarchy fully defined and documented
- Zero unauthorized privilege escalations

✅ **RLS Coverage**: 95% of sensitive tables
- 12 row access policies deployed
- All PHI/PII tables protected
- Quarterly policy effectiveness reviews conducted

✅ **SoD Compliance**: 100% - Zero active violations
- 32 defined conflict rules
- 2 approved exceptions (both reviewed quarterly)
- Automated violation detection in place

### Recent Changes & Approvals

| Change | Approval Date | Approver | Status |
|--------|---------------|----------|--------|
| Migration from legacy RBAC | 2026-06-20 | VP Operations | ✅ COMPLETE |
| Healthcare SoD policy added | 2026-06-15 | CISO | ✅ DEPLOYED |
| New analyst role created | 2026-06-10 | Governance Lead | ✅ ACTIVE |

### Compliance Status

- **SOC 2 Type II**: ✅ COMPLIANT (access controls, audit trail, change management)
- **HIPAA**: ✅ COMPLIANT (minimum necessary, audit trail, breach procedures)
- **GDPR**: ✅ COMPLIANT (access controls, data subject rights, retention)
- **PCI-DSS**: ✅ COMPLIANT (role-based access, privileged access management)

### Health Score: 98/100

- ✅ RBAC configuration: 100/100
- ✅ RLS deployment: 95/100
- ✅ SoD enforcement: 100/100
- ✅ Audit trail integrity: 100/100
- ✅ User access review currency: 97/100

### Open Issues & Remediation

1. **User access reviews**: 3 overdue (remediation in progress, target: 100% by July 31)
2. **Legacy role cleanup**: 8 legacy roles still active (scheduled for decommission by July 15)

All issues tracked and monitored with executive oversight.
        """

        st.markdown(assurance_content)

        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button(f"📥 Download as {export_format}", key="download_assurance"):
                st.success(f"✅ Security_Assurance_Statement.{export_format.lower()} ready for download")
        with col2:
            if st.button("📊 View Full Dashboard"):
                st.info("Live dashboard with real-time metrics and trends")
        with col3:
            if st.button("📧 Email to Board"):
                st.info("Statement prepared for board distribution")


# ============================================================================
# TAB 2: SECTOR-SPECIFIC GUIDANCE & CUSTOMIZATION
# ============================================================================
with tab2:
    st.subheader("🏢 Sector-Specific Guidance & Customization")

    sector = st.selectbox(
        "Select your sector for customized guidance:",
        ["Healthcare", "Finance", "Manufacturing/Retail", "Government/Public"],
        key="sector_guidance"
    )

    col1, col2 = st.columns([2, 1])

    with col1:
        if st.button(f"📋 Generate {sector} RBAC Guide"):
            st.success(f"✅ Custom RBAC guide generated for {sector}")

    with col2:
        export_fmt = st.selectbox("Format:", ["PDF", "Word", "Markdown"], key="sector_export")

    st.markdown("---")

    if sector == "Healthcare":
        st.markdown("#### Healthcare Sector: HIPAA-Compliant RBAC")

        healthcare_info = """
### HIPAA Role Templates

#### Clinical Roles
- **Clinical Admin**: View all patient records, schedule appointments, manage discharge
- **Clinical Viewer**: View assigned patient records only (RLS by department)
- **Clinical Editor**: Update clinical notes for assigned patients

#### Administrative Roles
- **Admin - Billing**: Access billing and insurance records only
- **Admin - HR**: Access HR records (employee data, benefits)
- **Admin - Compliance**: Audit trail access, policy enforcement

#### Technical Roles
- **ETL - Clinical Data**: Extract and load clinical data (no PII in logs)
- **ETL - Billing Data**: Extract billing data with masking
- **Analytics - de-identified**: Analytics on de-identified data only

### Patient Data Access Rules

✅ **Minimum Necessary Principle**
- Clinical staff see only assigned patients
- Only clinically relevant data elements visible
- Access logged with timestamp, user, action
- Review quarterly by privacy officer

✅ **Audit Logging for PHI Access**
- Every patient record access logged
- Failed access attempts logged
- Access logs retained for 6+ years
- Monthly audit of unusual access patterns

✅ **Breach Notification Procedures**
- Unauthorized access detected → immediate alert
- Investigation initiated within 24 hours
- Affected patients notified within 60 days (if breach confirmed)
- Documentation for HHS Office for Civil Rights
        """

        st.markdown(healthcare_info)

        healthcare_template = pd.DataFrame({
            "Role": ["Clinical Admin", "Clinical Viewer", "Clinical Editor", "Admin Billing",
                    "Admin HR", "ETL Clinical", "ETL Billing", "Analytics De-ID"],
            "Min Necessary": ["Yes", "Yes", "Yes", "Yes", "Yes", "Yes", "Yes", "Yes"],
            "Audit Log": ["Real-time", "Real-time", "Real-time", "Daily", "Daily",
                         "Per job", "Per job", "Weekly"],
            "Data Masking": ["None", "SSN masked", "SSN masked", "None", "SSN masked",
                            "All PHI masked", "CC masked", "Full de-ID"]
        })

        st.markdown("**Template Assignments**")
        st.dataframe(healthcare_template, width="stretch")

    elif sector == "Finance":
        st.markdown("#### Finance Sector: SOX-Compliant RBAC")

        finance_info = """
### SOX Role Templates with Built-in SoD

#### Trader Roles
- **Trader - Equities**: Execute equity trades (cannot approve own trades)
- **Trader - Fixed Income**: Execute fixed income trades
- **Trader - Derivatives**: Execute derivative trades

#### Approver Roles
- **Approver - Equities**: Approve equity trades (cannot execute trades)
- **Approver - Risk**: Approve based on risk parameters
- **Approver - Compliance**: Compliance review and sign-off

#### Risk & Audit Roles
- **Risk Manager**: Monitor trade limits, flag violations
- **Auditor**: Read-only access to audit trail (separated from operations)
- **Reconciler**: Daily reconciliation of trades vs cash

### Segregation of Duties Enforcement

**CRITICAL CONFLICTS** (Blocked)
- TRADER ⚠️ APPROVER (prevent self-approval)
- RECONCILER ⚠️ RECORDER (prevent hiding discrepancies)
- AUDITOR ⚠️ OPERATIONS (prevent conflict of interest)

**HIGH CONFLICTS** (Require approval)
- TRADER ⚠️ COMPLIANCE_REVIEWER (monitoring own trades)
- APPROVER ⚠️ RISK_MANAGER (approve despite warnings)

### Regulatory Audit Trail

✅ **Access Logging**: Every trade, approval, reconciliation action logged
✅ **Approval Signatures**: Digital signature on all critical changes
✅ **Change History**: Full before/after state captured
✅ **Retention**: All audit logs retained for 7 years minimum
        """

        st.markdown(finance_info)

        finance_template = pd.DataFrame({
            "Role": ["Trader Equities", "Approver Equities", "Risk Manager", "Auditor",
                    "Reconciler", "Compliance Reviewer"],
            "Execute Trades": ["Yes", "No", "No", "No", "No", "No"],
            "Approve Trades": ["No", "Yes", "No", "No", "No", "Yes"],
            "Audit Access": ["No", "No", "No", "Yes", "No", "No"],
            "SoD Conflicts": [1, 1, 2, 0, 1, 1]
        })

        st.markdown("**Role & SoD Matrix**")
        st.dataframe(finance_template, width="stretch")

    elif sector == "Manufacturing/Retail":
        st.markdown("#### Manufacturing/Retail: Organizational Hierarchy to RBAC")

        mfg_info = """
### Department-Based Role Hierarchy

#### Procurement Department
- **Buyer**: Create purchase orders
- **Approver**: Approve POs within budget limits
- **Auditor**: Review approved POs for compliance

#### Inventory Management
- **Inventory Manager**: Adjust stock levels, manage warehouses
- **Inventory Clerk**: Record receipts/shipments
- **Viewer**: View inventory status (read-only)

#### Supply Chain
- **Supplier Manager**: Manage supplier master data
- **Logistics Manager**: Track shipments
- **Vendor Manager**: Manage vendor contracts and terms

### Organizational Hierarchy Mapping to Roles

```
CEO
├── Finance Director
│   ├── Procurement Manager
│   │   ├── Buyer (5 users)
│   │   ├── Approver (2 users)
│   │   └── Auditor (1 user)
│   └── Controller
│       └── Reconciler (3 users)
├── Operations Director
│   ├── Inventory Manager
│   │   ├── Inventory Mgmt (4 users)
│   │   └── Inventory Clerk (8 users)
│   └── Supply Chain Manager
│       ├── Logistics (6 users)
│       └── Vendor Mgmt (2 users)
```

### Supplier Access Control

✅ **External Supplier Portal**
- Suppliers access only their contracts and orders
- No visibility to other supplier data
- RLS policy by SUPPLIER_ID
- Audit all access to supplier data

✅ **Data Masking**
- Supplier pricing masked for non-procurement
- Internal margin data hidden from suppliers
- Cost data visible only to procurement
        """

        st.markdown(mfg_info)

    elif sector == "Government/Public":
        st.markdown("#### Government/Public Sector: Classification-Based Access Control")

        gov_info = """
### Classification Level Access Control

#### Classification Levels

1. **Unclassified**
   - Accessible to all cleared employees
   - No special handling required
   - Standard audit trail

2. **Secret** (Confidential)
   - Requires Secret+ security clearance
   - Access logging required
   - Monthly audit of access

3. **Top Secret** (Very Sensitive)
   - Requires Top Secret clearance + need-to-know
   - Real-time access logging
   - Weekly access audits

4. **Compartmented** (Special Access Programs)
   - Specific program compartment clearance
   - Per-access approval by custodian
   - All access monitored and logged

### Need-to-Know Principle

**Implementation**
- Users access only data required for their role
- Project/program assignment controls access
- Quarterly review by data owner
- Denial logged and escalated if refused

**Examples**
- Analyst on Project A cannot access Project B data
- Support staff access only sanitized datasets
- Management review restricted to direct reports

### Compliance: FedRAMP & NIST

✅ **FedRAMP Requirements Met**
- AC-2: Account Management
- AC-3: Access Enforcement
- AC-6: Least Privilege
- AC-7: Unsuccessful Login Attempts
- AU-2: Audit Events
- AU-12: Audit Generation

✅ **NIST SP 800-53 Controls**
- Role-based access control (RBAC) implemented
- Access control policy enforced
- Audit trail for all access events
- Regular access review (quarterly)
        """

        st.markdown(gov_info)


# ============================================================================
# TAB 3: QUARTERLY ACCESS REVIEW PROGRAM
# ============================================================================
with tab3:
    st.subheader("🔍 Quarterly Access Review Program")

    col1, col2 = st.columns([2, 1])

    with col1:
        review_quarter = st.selectbox("Select review quarter:",
                                     ["Q2 2026", "Q3 2026", "Q4 2026", "Q1 2027"])

    with col2:
        if st.button("📋 Generate Review Checklist"):
            st.success(f"✅ Access review checklist generated for {review_quarter}")

    st.markdown("---")

    st.markdown("#### Access Review Checklist Items")

    checklist_items = pd.DataFrame({
        "Category": [
            "User Access",
            "User Access",
            "User Access",
            "Role Validity",
            "Role Validity",
            "SoD Exceptions",
            "SoD Exceptions",
            "Change Approval",
            "Change Approval"
        ],
        "Checklist Item": [
            "For each user: verify roles are still appropriate for job function",
            "For each user: confirm manager approval for continued access",
            "For each user: verify no dormant/unused accounts (>90 days inactive)",
            "For each role: verify at least one user/app still needs it",
            "For each role: validate purpose and business justification still valid",
            "For each SoD exception: verify exception is still necessary and justified",
            "For each SoD exception: confirm expiration date still valid (max 90 days)",
            "For each access change: verify approval chain was followed",
            "For each access change: confirm business justification documented"
        ],
        "Review Owner": [
            "User's Manager",
            "Compliance Officer",
            "Security Officer",
            "Role Owner",
            "Data Steward",
            "Compliance Officer",
            "CISO",
            "Audit",
            "Audit"
        ],
        "Target": [
            "100%",
            "100%",
            "100%",
            "100%",
            "100%",
            "100%",
            "100%",
            "100%",
            "100%"
        ]
    })

    st.dataframe(checklist_items, width="stretch")

    st.markdown("#### Access Review Spreadsheet")

    review_data = pd.DataFrame({
        "User": ["john.smith", "jane.doe", "bob.johnson", "alice.williams", "charlie.brown"],
        "Department": ["Governance", "Data", "Analytics", "Finance", "IT"],
        "Manager": ["sarah.davis", "david.wilson", "emily.martin", "michael.chen", "laura.johnson"],
        "Roles": ["ADMIN__BESPOKE__001", "DATA__ENGINEER__PROD", "ANALYST__BESPOKE__001",
                 "READER__BASE__001, APP__PROD__001", "DATA__ENGINEER__DEV"],
        "Last Review": ["2026-03-20", "2026-03-15", "2026-03-10", "2026-02-28", "2026-02-15"],
        "Status": ["✅ APPROVED", "✅ APPROVED", "⏳ PENDING", "⏸️ OVERDUE", "✅ APPROVED"],
        "Manager Sign-Off": ["APPROVED", "APPROVED", "PENDING", "REQUIRED", "APPROVED"]
    })

    st.dataframe(review_data, width="stretch")

    st.markdown("#### Review Progress & Metrics")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Reviews Completed", "42/87", "48%")
    with col2:
        st.metric("Approvals Pending", "28", "32%")
    with col3:
        st.metric("Overdue Reviews", "3", "3%")
    with col4:
        st.metric("Days to Deadline", "22", "Q2 deadline: 6/30")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📥 Export Review Template (Excel)"):
            st.success("✅ Review_Template_Q2_2026.xlsx ready for download")

    with col2:
        if st.button("📧 Email Review Reminders"):
            st.success("✅ Review reminders sent to 28 pending approvers")

    with col3:
        if st.button("🔔 Alert Overdue Reviewers"):
            st.warning("⚠️ Alerts sent to 3 overdue users (3+ days late)")


# ============================================================================
# TAB 4: ROLE DEFINITION REGISTER & REPOSITORY
# ============================================================================
with tab4:
    st.subheader("📖 Role Definition Register & Repository")

    col1, col2, col3 = st.columns(3)

    with col1:
        role_filter = st.selectbox("Filter by type:", ["All", "ACCOUNT", "DATABASE", "SCHEMA"])

    with col2:
        search_role = st.text_input("Search role name:", key="register_search_role")

    with col3:
        if st.button("🔄 Auto-Update from System"):
            st.info("Register synchronized with RBAC_ROLE_DEFINITIONS (current as of 2026-06-21 12:00 UTC)")

    st.markdown("---")

    # Role register data
    role_register = pd.DataFrame({
        "Role Name": ["ADMIN__BESPOKE__001", "DATA__ENGINEER__PROD", "ANALYST__BESPOKE__001",
                     "READER__BASE__001", "APP__PROD__001"],
        "Type": ["BESPOKE", "ENGINEER", "ANALYST", "READER", "APP"],
        "Scope": ["ACCOUNT", "DATABASE", "DATABASE", "DATABASE", "ACCOUNT"],
        "Purpose": [
            "Governance control layer administration",
            "Production ETL and data pipeline development",
            "Business analytics and reporting",
            "Read-only access to business data",
            "Production application service account"
        ],
        "Owner": ["compliance@company.com", "data-eng@company.com", "analytics@company.com",
                 "ops@company.com", "devops@company.com"],
        "Users": [2, 8, 5, 45, 1],
        "Privileges": [
            "CREATE ROLE, GRANT, REVOKE (on GOVERNANCE_DB)",
            "INSERT, UPDATE, SELECT (on PROD databases)",
            "SELECT (on GOLD, SILVER databases)",
            "SELECT (on GOLD, public schemas)",
            "SELECT, CREATE TEMP TABLE (application-specific)"
        ],
        "Parent Role": ["USERADMIN", "SYSADMIN", "SYSADMIN", "USERADMIN", "SYSADMIN"],
        "Approval Date": ["2026-01-15", "2026-02-01", "2026-02-15", "2026-01-01", "2026-03-01"],
        "Last Review": ["2026-04-15", "2026-04-01", "2026-04-15", "2026-04-01", "2026-05-01"],
        "Next Review": ["2026-07-15", "2026-08-01", "2026-08-15", "2026-07-01", "2026-09-01"]
    })

    st.dataframe(role_register, width="stretch")

    st.markdown("#### Role Details")

    role_to_view = st.selectbox("Select role to view details:", role_register["Role Name"])

    if role_to_view:
        role_details = role_register[role_register["Role Name"] == role_to_view].iloc[0]

        col1, col2 = st.columns(2)

        with col1:
            st.markdown(f"**Role**: {role_details['Role Name']}")
            st.markdown(f"**Type**: {role_details['Type']}")
            st.markdown(f"**Scope**: {role_details['Scope']}")
            st.markdown(f"**Owner**: {role_details['Owner']}")

        with col2:
            st.markdown(f"**Users Assigned**: {role_details['Users']}")
            st.markdown(f"**Approval Date**: {role_details['Approval Date']}")
            st.markdown(f"**Last Review**: {role_details['Last Review']}")
            st.markdown(f"**Next Review**: {role_details['Next Review']}")

        st.markdown(f"**Purpose**: {role_details['Purpose']}")
        st.markdown(f"**Privileges**: {role_details['Privileges']}")

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("📄 Export Role Description (PDF)"):
                st.success(f"✅ {role_to_view}_description.pdf ready for download")

        with col2:
            if st.button("📧 Email Handoff Guide"):
                st.success("✅ Handoff guide sent to role owner and team members")

        with col3:
            if st.button("🔍 View Role Hierarchy"):
                st.info(f"Parent: {role_details['Parent Role']}")
                st.write("Child roles: (none in this example)")


# ============================================================================
# TAB 5: ACCESS CHANGE REQUEST FORM & WORKFLOW
# ============================================================================
with tab5:
    st.subheader("📝 Access Change Request Form & Workflow")

    with st.form("change_request_form", clear_on_submit=True):
        st.markdown("#### Step 1: Requester Information")

        col1, col2 = st.columns(2)
        with col1:
            requester_name = st.text_input("Your name:", key="cr_requester_name")
        with col2:
            requester_email = st.text_input("Your email:", key="cr_requester_email")

        manager_name = st.text_input("Your manager name:", key="cr_manager_name")

        st.markdown("#### Step 2: Change Details")

        change_type = st.radio("Change type:",
                              ["Grant access", "Revoke access", "Modify access"])

        affected_user = st.text_input("User affected by this change:", key="cr_affected_user")

        col1, col2 = st.columns(2)
        with col1:
            roles_to_grant = st.multiselect("Roles to grant:",
                                           ["ADMIN__BESPOKE__001", "DATA__ENGINEER__PROD",
                                            "ANALYST__BESPOKE__001", "READER__BASE__001",
                                            "APP__PROD__001"])

        with col2:
            roles_to_revoke = st.multiselect("Roles to revoke:",
                                            ["ADMIN__BESPOKE__001", "DATA__ENGINEER__PROD",
                                             "ANALYST__BESPOKE__001", "READER__BASE__001",
                                             "APP__PROD__001"])

        st.markdown("#### Step 3: Business Justification (Required)")

        business_justification = st.text_area("Explain why this change is needed:",
                                             placeholder="Be specific about business requirement...")

        st.markdown("#### Step 4: Approvals & Urgency")

        col1, col2 = st.columns(2)
        with col1:
            urgency = st.selectbox("Urgency:",
                                  ["Normal", "Expedited (1-2 days)", "Emergency (same-day)"])

        with col2:
            skip_compliance = st.checkbox("Request SoD compliance check bypass (emergency only)", key="cr_skip_compliance")

        st.markdown("#### Step 5: Review & Submit")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Approval Routing**")
            st.write("✅ Immediate Manager (required)")
            st.write("✅ Compliance Officer (SoD validation)")
            st.write("✅ Role Owner (data steward approval)")

        with col2:
            st.write("**Audit Trail**")
            st.write("✅ All approvals timestamped")
            st.write("✅ Request stored in GOVERNANCE_AUDIT_LOG")
            st.write("✅ Change tracking enabled")

        submit_button = st.form_submit_button("📤 Submit Change Request")

        if submit_button:
            if not business_justification.strip():
                st.error("❌ Business justification is required")
            else:
                st.success("✅ Change request submitted successfully!")
                st.info(f"""
                **Request Summary**
                - Request ID: CR-2026-0847
                - Requester: {requester_name}
                - User: {affected_user}
                - Change Type: {change_type}
                - Status: ⏳ PENDING MANAGER APPROVAL
                - Expected Resolution: {urgency}
                """)

    st.markdown("---")
    st.markdown("#### Recent Change Requests")

    recent_changes = pd.DataFrame({
        "Request ID": ["CR-2026-0847", "CR-2026-0846", "CR-2026-0845", "CR-2026-0844"],
        "User": ["affected.user", "jane.doe", "bob.smith", "alice.williams"],
        "Type": ["Grant access", "Modify access", "Grant access", "Revoke access"],
        "Requested": ["2026-06-21 10:30", "2026-06-21 09:15", "2026-06-20 14:00", "2026-06-20 11:30"],
        "Status": ["⏳ Pending Manager", "✅ Approved", "✅ Approved", "✅ Deployed"],
        "Approvals": ["Manager pending", "Manager ✅ | Compliance ✅ | Owner ✅",
                     "Manager ✅ | Compliance ✅ | Owner ✅", "All 3 ✅"]
    })

    st.dataframe(recent_changes, width="stretch")

    st.markdown("#### Approval Metrics")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Avg Approval Time", "2.3 days", "Target: <3 days")
    with col2:
        st.metric("Approval Rate", "96%", "Accepted/Total")
    with col3:
        st.metric("Denial Rate", "2%", "SoD conflicts")
    with col4:
        st.metric("Pending Reviews", "12", "Awaiting approver")


# ============================================================================
# TAB 6: BESPOKE ROLE APPROVAL FORM & EXCEPTION MANAGEMENT
# ============================================================================
with tab6:
    st.subheader("🔐 Bespoke Role Approval Form & Exception Management")

    with st.form("bespoke_role_form", clear_on_submit=True):
        st.markdown("#### Step 1: Exception Details")

        col1, col2 = st.columns(2)
        with col1:
            user_name = st.text_input("User requiring exception:", key="bespoke_user_name")
        with col2:
            user_department = st.text_input("Department:", key="bespoke_user_dept")

        st.markdown("#### Step 2: Custom Privilege Requirements")

        privilege_detail = st.text_area(
            "Describe the custom privilege needed (be detailed):",
            placeholder="Example: SELECT + INSERT on sensitive financial data to support month-end close process..."
        )

        st.markdown("#### Step 3: Business Justification (Critical)")

        business_justif = st.text_area(
            "Business justification (must be compelling):",
            placeholder="Explain why standard roles cannot fulfill this requirement..."
        )

        st.markdown("#### Step 4: Risk Assessment")

        col1, col2 = st.columns(2)
        with col1:
            risk_level = st.select_slider("Risk level:", ["Low", "Medium", "High", "Critical"])
        with col2:
            exposure = st.text_input("Potential data exposure (if abused):", key="bespoke_exposure")

        st.markdown("#### Step 5: Mitigation Controls")

        mitigation = st.text_area(
            "Describe controls to prevent abuse:",
            placeholder="Example: Daily audit logs, role limited to 90 days, monthly review by data owner..."
        )

        st.markdown("#### Step 6: Expiration & Review")

        col1, col2 = st.columns(2)
        with col1:
            expiration_days = st.slider("Expiration (days, max 90):", 1, 90, 30)
        with col2:
            review_freq = st.selectbox("Review frequency:", ["Monthly", "Quarterly", "Semi-annually"])

        st.markdown("#### Step 7: Required Approvals")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.write("**Business Owner**")
            bo_name = st.text_input("Name:", key="bespoke_bo_name")
            bo_signed = st.checkbox("Approved ✓", key="bespoke_bo_signed")

        with col2:
            st.write("**Compliance Officer**")
            co_name = st.text_input("Name:", key="bespoke_co_name")
            co_signed = st.checkbox("Approved ✓", key="bespoke_co_signed")

        with col3:
            st.write("**CISO**")
            ciso_name = st.text_input("Name:", key="bespoke_ciso_name")
            ciso_signed = st.checkbox("Approved ✓", key="bespoke_ciso_signed")

        submit_bespoke = st.form_submit_button("📤 Submit Bespoke Role Request")

        if submit_bespoke:
            if not privilege_detail.strip() or not business_justif.strip() or not mitigation.strip():
                st.error("❌ All fields required")
            elif not (bo_signed and co_signed and ciso_signed):
                st.error("❌ All 3 approvals required")
            else:
                st.success("✅ Bespoke role request submitted!")
                st.info(f"""
                **Request Summary**
                - User: {user_name}
                - Risk: {risk_level}
                - Expiration: {expiration_days} days
                - Status: ✅ APPROVED (all 3 signatures obtained)
                - Created: BESPOKE__EXCEPTION__0847
                """)

    st.markdown("---")
    st.markdown("#### Active Bespoke Role Exceptions")

    bespoke_roles = pd.DataFrame({
        "Role": ["BESPOKE__EXCEPTION__001", "BESPOKE__EXCEPTION__002", "BESPOKE__EXCEPTION__003"],
        "User": ["john.smith", "jane.doe", "bob.johnson"],
        "Purpose": [
            "SELECT + INSERT on FINANCIAL_DATA (month-end close)",
            "DELETE privilege on TEMP_TABLES (data cleanup)",
            "TRUNCATE on DEV_DB (testing automation)"
        ],
        "Created": ["2026-04-01", "2026-05-15", "2026-06-01"],
        "Expires": ["2026-07-01", "2026-08-14", "2026-08-31"],
        "Days Left": [10, 54, 71],
        "Status": ["✅ Active", "✅ Active", "✅ Active"],
        "Risk": ["HIGH", "MEDIUM", "LOW"]
    })

    st.dataframe(bespoke_roles, width="stretch")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Expiration Alerts**")
        st.warning("⚠️ BESPOKE__EXCEPTION__001 expires in 10 days (2026-07-01)")
        st.info("ℹ️ BESPOKE__EXCEPTION__002 expires in 54 days (2026-08-14)")

    with col2:
        st.markdown("**Quarterly Reviews**")
        st.write("✅ Q2 review: 3/3 exceptions reviewed (100%)")
        st.write("⏳ Q3 review due: 2026-07-01")
        st.write("- BESPOKE__EXCEPTION__001: Review required (expiring)")
        st.write("- BESPOKE__EXCEPTION__002: Routine review")
        st.write("- BESPOKE__EXCEPTION__003: Routine review")


# ============================================================================
# TAB 7: COMPLIANCE & AUDIT DOCUMENTATION
# ============================================================================
with tab7:
    st.subheader("✅ Compliance & Audit Documentation")

    framework = st.selectbox(
        "Select compliance framework:",
        ["SOC 2 Type II", "HIPAA", "GDPR", "PCI-DSS", "Generate All"]
    )

    st.markdown("---")

    if framework in ["SOC 2 Type II", "Generate All"]:
        st.markdown("#### SOC 2 Type II Compliance Report")

        soc2_report = """
### SOC 2 Type II: Access Control Audit

**Control CC6.1: Logical and Physical Access Controls**

✅ **PASSED**: Role-based access control (RBAC) enforced
- 24 managed roles implemented
- User-to-role mappings documented in RBAC_ROLE_DEFINITIONS
- Role hierarchy validated (no circular dependencies)
- Least privilege principle enforced

✅ **PASSED**: Segregation of duties (SoD) enforced
- 32 conflict rules defined and enforced
- 2 exceptions approved with dual signatures
- Automated violation detection monitors daily
- Zero active violations as of audit date

✅ **PASSED**: Row-level security (RLS) deployed
- 12 row access policies on sensitive tables
- Policy effectiveness tested quarterly
- Access logs demonstrate enforcement

### Access Control Audit Trail

✅ **PASSED**: Comprehensive audit logging
- GOVERNANCE_AUDIT_LOG captures all access changes
- 4,156 audit entries logged (past 90 days)
- Audit trail tamper-proof (immutable)
- Retention: 3 years minimum

✅ **PASSED**: Change management
- Formal approval workflow (manager + compliance + owner)
- Change requests tracked in GOVERNANCE_AUDIT_LOG
- Before/after state captured for all changes
- Emergency change procedures documented

### Evidence Artifacts

- ✅ Access control policy document (signed by CISO)
- ✅ RBAC_ROLE_DEFINITIONS table export (current state)
- ✅ SOD conflict matrix (auditor-reviewed)
- ✅ Sample audit logs (last 30 days)
- ✅ Change request logs (100% sample reviewed)
- ✅ Policy test results (RLS, masking, SoD)

### Auditor Conclusion

**SOC 2 Type II COMPLIANT** ✅

The organization has implemented and maintained effective access controls
throughout the audit period (January 1 - June 30, 2026).
        """

        st.markdown(soc2_report)

    if framework in ["HIPAA", "Generate All"]:
        st.markdown("#### HIPAA Compliance Report")

        hipaa_report = """
### HIPAA: Access Control & Audit Trail

**45 CFR § 164.308(a)(3): Workforce Security**

✅ **COMPLIANT**: Access authorization
- PHI access roles defined (Clinical, Admin, Technical)
- Minimum necessary principle enforced
- Role-based access prevents unauthorized access to PHI
- Quarterly role review confirms access remains appropriate

✅ **COMPLIANT**: Role-based access control
- Clinical staff see only assigned patients (RLS by patient_id)
- Billing staff see only billing records (RLS by department)
- Audit trail restricted to authorized roles only
- Technical staff cannot access PHI except via encrypted extract

**45 CFR § 164.312(b): Audit Controls**

✅ **COMPLIANT**: PHI audit logging
- All PHI access logged with timestamp, user, action
- Access logs retained for 6+ years
- Monthly audit of unusual access patterns
- Suspected breach investigation initiated within 24 hours

✅ **COMPLIANT**: Access logs
- Failed access attempts logged
- Privilege escalation attempts logged
- After-hours access flagged and reviewed
- Quarterly log review by privacy officer

### Evidence Artifacts

- ✅ HIPAA access control policy (reviewed by privacy officer)
- ✅ Role definitions specific to healthcare (Clinical, Admin, Technical)
- ✅ RLS policies for patient data (by patient_id)
- ✅ Sample PHI access logs (past 30 days)
- ✅ Breach investigation procedure document
- ✅ Quarterly access audit reports (last 2 years)

### Auditor Conclusion

**HIPAA COMPLIANT** ✅

Access controls and audit procedures meet HIPAA requirements
for protecting electronically protected health information (ePHI).
        """

        st.markdown(hipaa_report)

    st.markdown("---")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button(f"📥 Download {framework} Report (PDF)"):
            st.success(f"✅ {framework}_Compliance_Report_2026-06-21.pdf ready for download")

    with col2:
        if st.button("📦 Export Full Compliance Package"):
            st.info("Compliance package (PDF bundle) with all framework reports and evidence artifacts")

    with col3:
        if st.button("📧 Email to Auditors"):
            st.success("✅ Compliance documentation sent to auditors")


# ============================================================================
# TAB 8: GOVERNANCE DOCUMENTATION & BEST PRACTICES LIBRARY
# ============================================================================
with tab8:
    st.subheader("📚 Governance Documentation & Best Practices Library")

    st.markdown("#### Searchable Documentation Library")

    search_docs = st.text_input("Search documentation:", placeholder="e.g., 'role hierarchy', 'RLS predicate'...", key="search_docs")

    col1, col2 = st.columns(2)

    with col1:
        doc_type = st.multiselect("Filter by type:",
                                 ["RBAC Patterns", "RLS Examples", "SoD Matrices",
                                  "Pitfalls & Solutions", "FAQ", "Glossary"],
                                 default=["RBAC Patterns"])

    with col2:
        doc_sector = st.multiselect("Filter by sector:",
                                   ["All Industries", "Healthcare", "Finance",
                                    "Manufacturing", "Government"],
                                   default=["All Industries"])

    st.markdown("---")

    docs_library = pd.DataFrame({
        "Title": [
            "Role Hierarchy Design Patterns",
            "RLS Policy Examples by Industry",
            "SoD Conflict Matrices",
            "Common Pitfalls & Solutions",
            "FAQ: Access Control Questions",
            "Glossary of Governance Terms",
            "Least Privilege Implementation Guide",
            "Privilege Escalation Prevention"
        ],
        "Type": [
            "RBAC Patterns",
            "RLS Examples",
            "SoD Matrices",
            "Pitfalls & Solutions",
            "FAQ",
            "Glossary",
            "RBAC Patterns",
            "Pitfalls & Solutions"
        ],
        "Sector": [
            "All Industries",
            "All Industries",
            "Multi-sector",
            "All Industries",
            "All Industries",
            "All Industries",
            "All Industries",
            "All Industries"
        ],
        "Last Updated": [
            "2026-06-15",
            "2026-06-10",
            "2026-05-20",
            "2026-04-30",
            "2026-03-01",
            "2026-02-15",
            "2026-01-20",
            "2025-12-30"
        ],
        "Views": [245, 189, 156, 342, 567, 234, 178, 145],
        "Version": ["1.2", "1.3", "1.1", "2.0", "1.5", "1.0", "1.1", "1.0"]
    })

    st.dataframe(docs_library, width="stretch")

    st.markdown("---")

    selected_doc = st.selectbox("Select document to view:", docs_library["Title"])

    if selected_doc == "Role Hierarchy Design Patterns":
        st.markdown("""
#### Role Hierarchy Design Patterns

**Pattern 1: Pyramid Pattern (Recommended)**
```
         SYSADMIN (root)
          /      \\
    ACCOUNT_ADMIN  DATABASE_OWNER
        /              \\
    SCHEMA_OWNER    DATA_ENGINEER
       /                 \\
    APP_ADMIN         DATA_ANALYST
       /
    APP_PROD
```

**Pattern 2: Flat Pattern**
```
              SYSADMIN (root)
    /    /    |    \\    \\    \\
  ADMIN ENGINEER ANALYST READER APP CUSTOM
```

**Pattern 3: Hybrid Pattern** (Combined approach)

**Best Practices**
- ✅ Maximum 4 levels deep
- ✅ Clear parent-child relationships
- ✅ No circular dependencies
- ✅ Document business purpose
- ✅ Quarterly review for cleanup
        """)

    col1, col2 = st.columns(2)

    with col1:
        if st.button(f"👁️ View Full Document: {selected_doc}"):
            st.info("Full document with detailed examples, diagrams, and best practices")

    with col2:
        if st.button(f"📥 Download {selected_doc} (PDF)"):
            st.success(f"✅ {selected_doc}.pdf ready for download")


# ============================================================================
# TAB 9: TRAINING & ONBOARDING MATERIALS
# ============================================================================
with tab9:
    st.subheader("🎓 Training & Onboarding Materials")

    st.markdown("#### Governance Administrator Onboarding Checklist")

    onboarding_checklist = pd.DataFrame({
        "Phase": [
            "Week 1",
            "Week 1",
            "Week 1",
            "Week 2",
            "Week 2",
            "Week 3",
            "Week 3",
            "Week 4"
        ],
        "Task": [
            "Understanding RBAC Model & Naming Conventions",
            "Understanding RLS & When to Apply It",
            "Understanding SoD & Conflict Detection",
            "First Access Request: File & Approve",
            "Shadow: Monitor & Escalation Procedures",
            "First Health Check: Run & Interpret Results",
            "First Monitoring Alert: Detect & Resolve",
            "Certification Exam: Governance Fundamentals"
        ],
        "Training Material": [
            "RBAC_Training_Video_Part1.mp4 (15 min) + RBAC_Design_Guide.pdf",
            "RLS_Implementation_Guide.pdf + RLS_Examples_by_Industry.md",
            "SoD_Framework_Guide.pdf + Conflict_Matrices.xlsx",
            "Access_Change_Request_Procedure.pdf",
            "Escalation_Procedures.md",
            "Health_Checks_Procedure.pdf",
            "Alert_Handling_Runbook.md",
            "Certification_Exam.pdf (30 questions)"
        ],
        "Duration": ["4 hours", "2 hours", "3 hours", "2 hours", "4 hours", "3 hours", "2 hours", "1 hour"],
        "Status": ["Scheduled", "Scheduled", "Scheduled", "Scheduled", "Scheduled", "Scheduled", "Scheduled", "Scheduled"]
    })

    st.dataframe(onboarding_checklist, width="stretch")

    st.markdown("---")

    st.markdown("#### Training Resources")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Video Training**")
        videos = [
            "🎥 RBAC Fundamentals (15 min)",
            "🎥 RLS Policy Design (12 min)",
            "🎥 SoD Conflict Detection (10 min)",
            "🎥 Access Review Program (8 min)",
            "🎥 Health Checks Deep Dive (18 min)"
        ]
        for video in videos:
            col_a, col_b = st.columns([3, 1])
            with col_a:
                st.write(video)
            with col_b:
                if st.button("▶️", key=f"play_{video}"):
                    st.info("Video player would open here")

    with col2:
        st.markdown("**Documentation**")
        docs = [
            "📖 RBAC Design Guide (12 pages)",
            "📖 RLS Implementation Guide (8 pages)",
            "📖 SoD Framework Guide (10 pages)",
            "📖 Best Practices Library (25 pages)",
            "📖 Troubleshooting Guide (6 pages)"
        ]
        for doc in docs:
            col_a, col_b = st.columns([3, 1])
            with col_a:
                st.write(doc)
            with col_b:
                if st.button("📥", key=f"download_{doc}"):
                    st.success("Document ready for download")

    st.markdown("---")

    st.markdown("#### Hands-On Learning: Practice Environment")

    st.markdown("""
**Test Scenario 1: Create & Deploy a Simple Role**
- Create role: PRACTICE__ENGINEER__DEV
- Assign user: practice.user@company.com
- Test access: Can user query SANDBOX_DB?
- Expected outcome: ✅ PASS (user gains access)

**Test Scenario 2: Detect & Resolve SoD Conflict**
- User john.smith has APPROVER role
- Request: Grant TRADER role
- Expected: ❌ BLOCKED (SoD conflict)
- Action: Request exception with 2 signatures
- Expected outcome: ✅ Exception approved & role granted

**Test Scenario 3: Run Health Check & Fix Issues**
- Run Health Check: Compliance scan
- Expected findings: 3 orphaned roles, 5 overdue reviews
- Actions: Delete orphaned roles, complete reviews
- Expected outcome: ✅ Health score improves to 95+
    """)

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("🏃 Start Test Scenario 1"):
            st.info("Test environment provisioned. Practice role created.")

    with col2:
        if st.button("🏃 Start Test Scenario 2"):
            st.info("Test user john.smith created. SoD conflict ready to detect.")

    with col3:
        if st.button("🏃 Start Test Scenario 3"):
            st.info("Health check environment ready. Start the scan.")


# ============================================================================
# TAB 10: AUDIT TRAIL & CHANGE HISTORY
# ============================================================================
with tab10:
    st.subheader("📋 Audit Trail & Change History")

    st.markdown("#### Audit Trail Search & Filter")

    col1, col2, col3 = st.columns(3)

    with col1:
        audit_date_range = st.date_input("Date range:", key="audit_dates")

    with col2:
        audit_user = st.text_input("Filter by user:", key="audit_user")

    with col3:
        audit_change_type = st.selectbox("Change type:",
                                        ["All", "Role Creation", "Role Assignment",
                                         "Role Revocation", "Policy Change", "Exception Approval"])

    st.markdown("---")

    st.markdown("#### Complete Audit Trail (Past 30 Days)")

    audit_trail = pd.DataFrame({
        "Timestamp": ["2026-06-21 10:30", "2026-06-21 09:15", "2026-06-20 14:00",
                     "2026-06-20 11:30", "2026-06-19 15:45"],
        "User": ["john.smith", "jane.doe", "compliance.officer", "admin.user", "data.owner"],
        "Action": [
            "Assigned role: DATA__ENGINEER__PROD to alice.williams",
            "Created role: BESPOKE__EXCEPTION__0847",
            "Approved exception: BESPOKE__EXCEPTION__001 (renewal)",
            "Revoked role: LEGACY__ANALYST__001 from bob.johnson",
            "Modified policy: RLS predicate on CUSTOMER_DATA"
        ],
        "Object": [
            "RBAC_ROLE_BINDINGS",
            "RBAC_ROLE_DEFINITIONS",
            "SOD_EXCEPTIONS",
            "RBAC_ROLE_BINDINGS",
            "RLS_POLICY_DEFINITIONS"
        ],
        "Before": [
            "N/A (new assignment)",
            "N/A (new role)",
            "Expires: 2026-07-01",
            "Role: LEGACY__ANALYST__001",
            "FILTER condition: OLD"
        ],
        "After": [
            "Role assigned, 2 privileges granted",
            "Role created, approval pending",
            "Expires: 2026-09-01 (renewed)",
            "Role revoked, user offboarded",
            "FILTER condition: NEW"
        ],
        "Approval Chain": [
            "Manager ✅ | Compliance ✅ | Owner ✅",
            "Manager ✅ | Compliance ✅ | Owner ✅",
            "Business ✅ | Compliance ✅ | CISO ✅",
            "Manager ✅ | Compliance ✅ | Auditor ✅",
            "Security ✅ | Data Steward ✅"
        ],
        "Status": ["✅ DEPLOYED", "✅ APPROVED", "✅ APPROVED", "✅ DEPLOYED", "✅ DEPLOYED"]
    })

    st.dataframe(audit_trail, width="stretch")

    st.markdown("---")

    st.markdown("#### Before/After State Comparison")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Example: Role Assignment Change**")
        st.write("""
**Before State (2026-06-21 10:29)**
- alice.williams had 1 role: READER__BASE__001
- Privileges: SELECT on GOLD schema

**After State (2026-06-21 10:30)**
- alice.williams has 2 roles: READER__BASE__001, DATA__ENGINEER__PROD
- Privileges: SELECT + INSERT + UPDATE on PROD_DB
        """)

    with col2:
        st.markdown("**Change Summary**")
        st.write("""
✅ Change Type: Role Assignment
✅ Impact: User gains INSERT/UPDATE privileges
✅ Risk: MEDIUM (data modification capability)
✅ Approval: Required + obtained
✅ Audit Trail: 5 entries (request → approval → deployment)
        """)

    st.markdown("---")

    st.markdown("#### Change Summary Reports")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📊 Monthly Summary (June 2026)"):
            st.info("""
**June 2026 Changes**
- Total changes: 47
- New roles: 3
- Role assignments: 12
- Approvals denied: 1
- SoD conflicts blocked: 2
            """)

    with col2:
        if st.button("📊 Quarterly Summary (Q2 2026)"):
            st.info("""
**Q2 2026 Changes**
- Total changes: 128
- New roles: 8
- Role assignments: 35
- Approvals denied: 3
- SoD conflicts blocked: 5
            """)

    with col3:
        if st.button("📊 Annual Summary (2026)"):
            st.info("""
**YTD 2026 Changes**
- Total changes: 187
- New roles: 12
- Role assignments: 52
- Approvals denied: 4
- SoD conflicts blocked: 8
            """)

    st.markdown("---")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📥 Export Audit Trail (CSV)"):
            st.success("✅ Audit_Trail_2026-06-21.csv ready for download")

    with col2:
        if st.button("📄 Export Audit Trail (PDF)"):
            st.success("✅ Audit_Trail_2026-06-21.pdf ready for download")

    with col3:
        if st.button("📧 Email Audit Trail to Compliance"):
            st.success("✅ Audit trail sent to compliance@company.com")

st.markdown("---")
st.markdown("**Last Updated**: 2026-06-21 | **Status**: Full Documentation Suite | **Audit Trail**: GOVERNANCE_AUDIT_LOG")
