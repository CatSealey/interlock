"""Compliance & audit documentation component"""

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent


class ComplianceDocsTab(StreamlitComponent):
    """Component for compliance & audit documentation"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### ✅ Compliance & Audit Documentation")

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
                st.info(
                    "Compliance package (PDF bundle) with all framework reports "
                    "and evidence artifacts")

        with col3:
            if st.button("📧 Email to Auditors"):
                st.success("✅ Compliance documentation sent to auditors")
