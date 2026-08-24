"""Compliance and MFA management tab component"""

import logging

import pandas as pd
import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)

MFA_METHODS = ["Email OTP", "TOTP (Google Authenticator)", "U2F (Hardware Key)", "Biometric"]


class ComplianceTab(StreamlitComponent):
    """Component for compliance tracking and MFA management"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        tabs = st.tabs(["📊 Compliance Dashboard", "📱 MFA Management"])

        with tabs[0]:
            self._render_compliance_dashboard()

        with tabs[1]:
            self._render_mfa_management()

    def _render_compliance_dashboard(self) -> None:
        """Render compliance & migration workflows"""
        st.markdown("#### Compliance & Migration Workflows")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Compliance Dashboard")

            compliance_score = 88
            st.metric("Overall Compliance Score", f"{compliance_score}%", "+5% ⬆️")

            st.divider()

            compliance_df: pd.DataFrame = pd.DataFrame({
                "Policy Type": [
                    "Human Standard", "Human Admin", "Service Principals", "Legacy OAuth"],
                "Users": [150, 5, 12, 8],
                "Compliance": ["✅ 100%", "✅ 100%", "✅ 100%", "🔴 DEPRECATED"],
                "Status": ["Current", "Current", "Current", "Migrate"]
            })

            st.dataframe(compliance_df, width="stretch", hide_index=True)

        with col2:
            st.markdown("#### Migration Workflow")

            st.warning("🔴 **8 users on deprecated Legacy OAuth** - Requires migration")

            if st.button("📋 Start Migration Workflow", key="start_migration", width="stretch"):
                with st.spinner("Preparing migration..."):
                    st.info("📧 Step 1: Notify affected users (8 users)")
                    st.info("🧪 Step 2: Test migration on sample users (2 users)")
                    st.info("✅ Step 3: Approve migration")
                    st.info("🚀 Step 4: Execute migration (6 remaining users)")
                    st.info("📊 Step 5: Verify success and rollback if needed")

        st.divider()
        st.markdown("#### Migration History")

        migration_df: pd.DataFrame = pd.DataFrame({
            "FROM_POLICY": ["Legacy OAuth", "Old SAML", "API Key Auth"],
            "TO_POLICY": ["Service Principals", "Human Standard", "Human Standard"],
            "USERS_MIGRATED": [8, 12, 5],
            "COMPLETION_DATE": ["2026-06-05", "2026-05-28", "2026-05-15"],
            "STATUS": ["✅ Complete", "✅ Complete", "✅ Complete"]
        })

        st.dataframe(migration_df, width="stretch", hide_index=True)

    def _render_mfa_management(self) -> None:
        """Render MFA management and enforcement"""
        st.markdown("#### MFA Management & Enforcement")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### MFA Enrollment")

            user_email = st.text_input(
                "User Email",
                placeholder="john.doe@company.com",
                key="mfa_user"
            )

            mfa_method_select = st.selectbox(
                "MFA Method",
                options=MFA_METHODS,
                key="mfa_method",
                label_visibility="collapsed"
            )

            if st.button("📱 Enroll User in MFA", key="enroll_mfa", width="stretch"):
                if user_email:
                    st.success(f"✅ {user_email} enrolled in {mfa_method_select}")
                    st.info("📧 Enrollment confirmation sent to user")
                else:
                    st.error("❌ Email required")

        with col2:
            st.markdown("#### MFA Compliance Status")

            st.metric("MFA Compliance", "92%", "+2% ⬆️")
            st.metric("Users Enrolled", "287 / 312")
            st.metric("High-Risk Users (No MFA)", 25)

        st.divider()
        st.markdown("#### MFA Status & Management")

        mfa_df: pd.DataFrame = pd.DataFrame({
            "USER_EMAIL": [
                "john.doe@company.com", "jane.smith@company.com", "bob.jones@company.com"],
            "MFA_METHOD": ["TOTP", "U2F Hardware Key", "Email OTP"],
            "ENROLLED_DATE": ["2026-05-01", "2026-04-15", "2026-06-01"],
            "LAST_VERIFIED": ["2026-06-05", "2026-06-04", "2026-06-05"],
            "STATUS": ["✅ Active", "✅ Active", "✅ Active"],
            "ACTION": ["Reset", "Reset", "Reset"]
        })

        st.dataframe(mfa_df, width="stretch", hide_index=True)
