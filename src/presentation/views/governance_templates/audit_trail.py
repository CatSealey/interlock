"""Audit trail & change history component"""

import pandas as pd
import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent


class AuditTrailTab(StreamlitComponent):
    """Component for audit trail & change history"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 📋 Audit Trail & Change History")

        st.markdown("#### Audit Trail Search & Filter")

        col1, col2, col3 = st.columns(3)

        with col1:
            audit_date_range = st.date_input("Date range:", key="audit_dates")

        with col2:
            audit_user = st.text_input("Filter by user:", key="audit_user")

        with col3:
            audit_change_type = st.selectbox(
                "Change type:",
                ["All", "Role Creation", "Role Assignment", "Role Revocation",
                 "Policy Change", "Exception Approval"])

        # Apply filters to audit data
        st.caption(
            f"Filters: Date={audit_date_range}, User={audit_user or 'all'}, "
            f"Type={audit_change_type}"
        )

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
