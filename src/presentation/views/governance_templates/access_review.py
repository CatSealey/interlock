"""Quarterly access review program component"""

import pandas as pd
import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent


class AccessReviewTab(StreamlitComponent):
    """Component for quarterly access review program"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 🔍 Quarterly Access Review Program")

        col1, col2 = st.columns([2, 1])

        with col1:
            review_quarter = st.selectbox("Select review quarter:",
                                         ["Q2 2026", "Q3 2026", "Q4 2026", "Q1 2027"])

        with col2:
            if st.button("📋 Generate Review Checklist"):
                st.success(f"✅ Access review checklist generated for {review_quarter}")

        st.markdown("---")

        st.markdown("#### Access Review Checklist Items")

        checklist_items: pd.DataFrame = pd.DataFrame({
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

        review_data: pd.DataFrame = pd.DataFrame({
            "User": ["john.smith", "jane.doe", "bob.johnson", "alice.williams", "charlie.brown"],
            "Department": ["Governance", "Data", "Analytics", "Finance", "IT"],
            "Manager": [
                "sarah.davis", "david.wilson", "emily.martin", "michael.chen", "laura.johnson"],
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
