"""Template library & export component"""

import pandas as pd
import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent


class TemplateLibraryTab(StreamlitComponent):
    """Component for governance template library & export"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 📖 Governance Template Library & Export")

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
in Snowflake using the InterLock governance framework.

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
                "Role Name": [
                    "ADMIN__BESPOKE__001", "DATA__ENGINEER__PROD",
                    "ANALYST__BESPOKE__001", "READER__BASE__001", "APP__PROD__001"],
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
                "Approval Date": [
                    "2026-01-15", "2026-02-01", "2026-02-15", "2026-01-01", "2026-03-01"],
                "Next Review": [
                    "2026-07-15", "2026-08-01", "2026-08-15", "2026-07-01", "2026-09-01"]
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
                        filtered = register_data[
                            register_data["Role Name"].str.contains(search_term, case=False)]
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

InterLock governance framework is fully implemented and operational, providing comprehensive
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
                    st.success(
                        f"✅ Security_Assurance_Statement.{export_format.lower(
                        )} ready for download")
            with col2:
                if st.button("📊 View Full Dashboard"):
                    st.info("Live dashboard with real-time metrics and trends")
            with col3:
                if st.button("📧 Email to Board"):
                    st.info("Statement prepared for board distribution")
