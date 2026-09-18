"""User Provisioning tab component"""

import logging
from datetime import datetime
from typing import Any
from uuid import uuid4

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.presentation.views.user_management.shared import USER_TYPES
from src.infrastructure.provider_config import provider_display_name
from src.domain.core.exceptions import AppError

PROVIDER_NAME = provider_display_name()

logger = logging.getLogger(__name__)


class UserProvisioningTab(StreamlitComponent):
    """Component for user provisioning across different user types"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the User Provisioning tab"""
        user_service = self.container.get("user_service")
        is_scim_enabled = user_service.is_scim_enabled() if user_service else False

        st.markdown("#### User Provisioning & SCIM Monitoring")

        if is_scim_enabled:
            st.info(
                "ℹ️ **SCIM is enabled for this environment.** Native Identity "
                "Provisioning (e.g. Azure AD) is the authoritative source for "
                "user lifecycle management."
            )
            st.caption(
                "Standard users and groups should be managed in your Identity "
                "Provider. InterLock provides 'Break-Glass' local provisioning "
                "for emergency use."
            )

        tabs = st.tabs(["Manual Provisioning", "SCIM Activity Monitor"])

        with tabs[0]:
            user_type = st.selectbox(
                "User Type",
                options=list(USER_TYPES.keys()),
                format_func=lambda x: f"{x} - {USER_TYPES[x]}",
                key="provisioning_user_type_select",
            )

            col1, col2 = st.columns(2)

            if user_type == "Standard User":
                self._render_standard_user(col1, col2)
            elif user_type == "Service Principal":
                self._render_service_principal(col1, col2)
            elif user_type == "Admin User":
                self._render_admin_user(col1, col2)
            elif user_type == "Email-only User":
                self._render_email_only_user(col1, col2)
            elif user_type == "Partner/Contractor":
                self._render_partner_contractor(col1, col2)

        with tabs[1]:
            self._render_scim_monitor()

    def _render_scim_monitor(self) -> None:
        """Execute the render scim monitor operation."""
        st.markdown("##### SCIM Provisioning Logs")
        st.caption(
            "Real-time feed from external Identity Providers (Okta, Azure AD, OneLogin)"
        )

        user_service = self.container.get("user_service")
        result = user_service.get_scim_activity(limit=20)

        if result.success and result.value:
            for log in result.value:
                # Determine status icon
                icon = (
                    "🟢"
                    if log.status.upper() == "SUCCESS"
                    else "🔴"
                    if log.status.upper() == "FAILED"
                    else "🟡"
                )

                # Format the log entry
                st.write(
                    f"{icon} `{log.timestamp}` | **{log.event_type}** | "
                    f"`{log.user_name}` | *Source: {log.source}*"
                )
                if log.details:
                    with st.expander("View Details"):
                        st.code(log.details, language="json")
        else:
            st.info("No SCIM activity logs found or error retrieving them.")
            if not result.success:
                st.error(f"Error: {result.errors[0]}")

        if st.button("🔄 Refresh Activity Feed"):
            st.rerun()

        st.button("📥 Export SCIM Audit Log")

    def _render_standard_user(self, col1: Any, col2: Any) -> None:
        """Render standard user provisioning form"""
        user_service = self.container.get("user_service")
        is_scim_enabled = user_service.is_scim_enabled() if user_service else False

        with col1:
            st.markdown("#### Standard User (SSO)")

            # Bound up front so the preview panel renders in both branches
            email = ""
            department = ""

            if is_scim_enabled:
                st.warning(
                    f"⚠️ **Managed by SCIM.** Direct provisioning in {PROVIDER_NAME} "
                    "may cause configuration drift."
                )
                action_mode = st.radio(
                    "Provisioning Mode",
                    ["Identity Provider (Recommended)", "Break-Glass (Manual)"],
                    key="standard_provisioning_mode",
                )
            else:
                action_mode = "Break-Glass (Manual)"

            if is_scim_enabled and action_mode == "Identity Provider (Recommended)":
                st.markdown("""
                **Instructions:**
                1. Log into your Identity Provider (Azure AD / Okta).
                2. Add the user to the appropriate Security Group.
                3. The user will be automatically provisioned in Snowflake within 40 minutes.
                """)
                if st.button("🔗 Open Identity Provider Portal", key="open_idp_btn"):
                    st.info("Directing to IdP Portal... (Placeholder API Call)")
            else:
                email = st.text_input(
                    "Email Address",
                    placeholder="john.doe@company.com",
                    key="standard_email_input",
                )
                first_name = st.text_input(
                    "First Name", placeholder="John", key="standard_first_name_input"
                )
                last_name = st.text_input(
                    "Last Name", placeholder="Doe", key="standard_last_name_input"
                )
                department = st.text_input(
                    "Department", placeholder="Analytics", key="standard_dept_input"
                )
                manager_email = st.text_input(
                    "Manager Email",
                    placeholder="jane.smith@company.com",
                    key="standard_manager_input",
                )
                start_date = st.date_input(
                    "Start Date", value=datetime.now(), key="standard_start_date_input"
                )

                btn_label = (
                    "🚨 Provision Manual User"
                    if is_scim_enabled
                    else "✅ Provision Standard User"
                )
                if st.button(btn_label, key="provision_standard_btn"):
                    self._provision_standard_user(
                        email,
                        first_name,
                        last_name,
                        department,
                        manager_email,
                        datetime.combine(start_date, datetime.min.time()),
                    )

        with col2:
            st.markdown("#### Preview")
            st.info(
                f"""
                **User Type**: Standard User
                **Email**: {email if email else "(pending)"}
                **Department**: {department if department else "(pending)"}
                **Auth Policy**: Human Standard (SSO + MFA)
                **Network Policy**: Corporate Network
                **Status**: 🟢 Active
                """
            )

    def _provision_standard_user(
        self,
        email: str,
        first_name: str,
        last_name: str,
        department: str,
        manager_email: str,
        start_date: datetime,
    ) -> None:
        """Execute standard user provisioning"""
        try:
            if not all([email, first_name, last_name, department]):
                st.error("❌ Email, first name, last name, and department are required")
                return

            user_service = self.container.get("user_service")
            is_scim_enabled = user_service.is_scim_enabled() if user_service else False

            if is_scim_enabled:
                st.warning(
                    "🚨 **BREAK-GLASS ACTION:** Manually provisioning a user "
                    "while SCIM is enabled."
                )
                # Placeholder for IdP API Call
                # self._trigger_idp_provisioning(email, department)

            _ = str(uuid4())
            # In production, this would use the actual database connection
            st.success(
                f"✅ User {email} provisioned in {PROVIDER_NAME}; "
                f"manager: {manager_email or 'not specified'}, "
                f"start date: {start_date.date().isoformat()}"
            )
            if is_scim_enabled:
                st.info(
                    "💡 Note: Ensure this user is also added to the Identity "
                    "Provider to prevent sync issues."
                )
            logger.info(
                "Provisioned standard user: %s (department: %s, manager: %s, "
                "start date: %s, SCIM enabled: %s)",
                email,
                department,
                manager_email or "not specified",
                start_date.date().isoformat(),
                is_scim_enabled,
            )

        except AppError as e:
            st.error(f"❌ Error provisioning user: {str(e)}")
            logger.exception("Standard user provisioning error")

    def _trigger_idp_provisioning(self, email: str, group: str) -> bool:
        """
        PLACEHOLDER: Trigger provisioning via Identity Provider API (e.g. Microsoft Graph API)

        Example implementation would call:
        POST https://graph.microsoft.com/v1.0/groups/{groupId}/members/$ref
        """
        logger.info("Triggering IdP provisioning for %s in group %s", email, group)
        return True

    def _render_service_principal(self, col1: Any, col2: Any) -> None:
        """Render service principal provisioning form"""
        with col1:
            st.markdown("#### Service Principal")
            app_name = st.text_input(
                "Application Name", placeholder="dbt-scheduler", key="sp_app_name_input"
            )
            client_id = st.text_input(
                "Client ID", placeholder="app-12345", key="sp_client_id_input"
            )
            service_type = st.selectbox(
                "Service Account Type",
                ["Data Pipeline", "BI Tool", "Integration", "Custom"],
                key="sp_service_type_select",
            )
            rotation_policy = st.selectbox(
                "Rotation Policy",
                ["30 days", "60 days", "90 days", "Manual"],
                key="sp_rotation_policy_select",
            )

            if st.button("✅ Provision Service Principal", key="provision_sp_btn"):
                self._provision_service_principal(
                    app_name, client_id, service_type, rotation_policy
                )

        with col2:
            st.markdown("#### Preview")
            st.info(
                f"""
                **User Type**: Service Principal
                **App Name**: {app_name if app_name else "(pending)"}
                **Client ID**: {client_id if client_id else "(pending)"}
                **Service Type**: {service_type if "service_type" in locals() else "(pending)"}
                **Auth Policy**: Service Principals (OAuth 2.0)
                **Status**: 🟢 Active
                """
            )

    def _provision_service_principal(
        self, app_name: str, client_id: str, service_type: str, rotation_policy: str
    ) -> None:
        """Execute service principal provisioning"""
        try:
            if not all([app_name, client_id]):
                st.error("❌ App name and client ID are required")
                return

            _ = str(uuid4())
            st.success(
                f"✅ Service Principal {app_name} provisioned; "
                f"type: {service_type}, rotation: {rotation_policy}"
            )
            logger.info(
                "Provisioned service principal: %s (type: %s, rotation: %s)",
                app_name,
                service_type,
                rotation_policy,
            )

        except AppError as e:
            st.error(f"❌ Error provisioning service principal: {str(e)}")
            logger.exception("Service principal provisioning error")

    def _render_admin_user(self, col1: Any, col2: Any) -> None:
        """Render admin user provisioning form"""
        with col1:
            st.markdown("#### Break-Glass Admin Account")
            email = st.text_input(
                "Admin Email", placeholder="admin@company.com", key="admin_email_input"
            )
            reason = st.text_area(
                "Reason for Admin Access",
                placeholder="Emergency database access",
                key="admin_reason_input",
            )
            approval_chain = st.text_input(
                "Approval Chain", placeholder="CTO, CISO", key="admin_approval_input"
            )
            emergency_only = st.checkbox(
                "Emergency-Only Flag", value=True, key="admin_emergency_check"
            )

            if st.button("✅ Provision Admin User", key="provision_admin_btn"):
                self._provision_admin_user(
                    email, reason, approval_chain, emergency_only
                )

        with col2:
            st.markdown("#### Preview")
            st.warning(
                f"""
                ⚠️ **BREAK-GLASS ACCOUNT**
                **Email**: {email if email else "(pending)"}
                **Reason**: {reason[:50] if reason else "(pending)"}...
                **Approval**: {approval_chain if approval_chain else "(pending)"}
                **Emergency-Only**: {"Yes" if emergency_only else "No"}
                **Status**: 🔴 Requires Approval
                """
            )

    def _provision_admin_user(
        self, email: str, reason: str, approval_chain: str, emergency_only: bool
    ) -> None:
        """Execute admin user provisioning"""
        try:
            if not all([email, reason, approval_chain]):
                st.error("❌ Email, reason, and approval chain are required")
                return

            _ = str(uuid4())
            mode = "emergency-only" if emergency_only else "standard admin"
            st.warning(
                f"⚠️ Admin user {email} requires approval before activation ({mode})"
            )
            logger.warning(
                "Admin user provisioning requested: %s (mode: %s)", email, mode
            )

        except AppError as e:
            st.error(f"❌ Error provisioning admin user: {str(e)}")
            logger.exception("Admin user provisioning error")

    def _render_email_only_user(self, col1: Any, col2: Any) -> None:
        """Render email-only user provisioning form"""
        with col1:
            st.markdown("#### Email-Only User (Temporary Access)")
            email = st.text_input(
                "Email Address",
                placeholder="contractor@external.com",
                key="email_only_email_input",
            )
            purpose = st.selectbox(
                "Purpose",
                ["Contractor", "Auditor", "Vendor", "Partner", "Other"],
                key="email_only_purpose_select",
            )
            expiration_days = st.number_input(
                "Expiration (days)",
                min_value=1,
                max_value=365,
                value=90,
                key="email_only_expiration_input",
            )

            if st.button(
                "✅ Provision Email-Only User", key="provision_email_only_btn"
            ):
                self._provision_email_only_user(email, purpose, expiration_days)

        with col2:
            st.markdown("#### Preview")
            st.info(
                f"""
                **User Type**: Email-Only (Temporary)
                **Email**: {email if email else "(pending)"}
                **Purpose**: {purpose if "purpose" in locals() else "(pending)"}
                **Expires**: {expiration_days} days
                **Auto-Revoke**: Yes
                **Status**: 🟡 Pending Approval
                """
            )

    def _provision_email_only_user(
        self, email: str, purpose: str, expiration_days: int
    ) -> None:
        """Execute email-only user provisioning"""
        try:
            if not email:
                st.error("❌ Email address is required")
                return

            st.success(
                f"✅ Email-only user {email} provisioned with {expiration_days}-day "
                f"expiration for {purpose.lower()} access"
            )
            logger.info(
                "Provisioned email-only user: %s (purpose: %s, expiration: %s days)",
                email,
                purpose,
                expiration_days,
            )

        except AppError as e:
            st.error(f"❌ Error provisioning user: {str(e)}")
            logger.exception("Email-only user provisioning error")

    def _render_partner_contractor(self, col1: Any, col2: Any) -> None:
        """Render partner/contractor provisioning form"""
        with col1:
            st.markdown("#### Partner/Contractor Access")
            company_name = st.text_input(
                "Company Name", placeholder="Acme Corp", key="partner_company_input"
            )
            contact_email = st.text_input(
                "Contact Email",
                placeholder="contact@acme.com",
                key="partner_contact_input",
            )
            access_level = st.selectbox(
                "Access Level",
                ["Read-Only", "Read-Write", "Admin", "Custom"],
                key="partner_access_select",
            )
            contract_end_date = st.date_input(
                "Contract End Date", value=datetime.now(), key="partner_end_date_input"
            )
            auto_revoke = st.checkbox(
                "Auto-Revoke at Contract End",
                value=True,
                key="partner_auto_revoke_check",
            )

            if st.button("✅ Provision Partner Access", key="provision_partner_btn"):
                self._provision_partner_contractor(
                    company_name,
                    contact_email,
                    access_level,
                    datetime.combine(contract_end_date, datetime.min.time()),
                )

        with col2:
            st.markdown("#### Preview")
            st.info(
                f"""
                **User Type**: Partner/Contractor
                **Company**: {company_name if company_name else "(pending)"}
                **Contact**: {contact_email if contact_email else "(pending)"}
                **Access Level**: {access_level if "access_level" in locals() else "(pending)"}
                **Contract End**: {contract_end_date}
                **Auto-Revoke**: {"Enabled" if auto_revoke else "Disabled"}
                **Status**: 🟢 Active
                """
            )

    def _provision_partner_contractor(
        self,
        company_name: str,
        contact_email: str,
        access_level: str,
        contract_end_date: datetime,
    ) -> None:
        """Execute partner/contractor provisioning"""
        try:
            if not all([company_name, contact_email]):
                st.error("❌ Company name and contact email are required")
                return

            st.success(
                f"✅ Partner access for {company_name} provisioned; "
                f"level: {access_level}, contract ends: {contract_end_date.date().isoformat()}"
            )
            logger.info(
                "Provisioned partner access: %s (contact: %s, level: %s, "
                "contract ends: %s)",
                company_name,
                contact_email,
                access_level,
                contract_end_date.date().isoformat(),
            )

        except AppError as e:
            st.error(f"❌ Error provisioning partner access: {str(e)}")
            logger.exception("Partner provisioning error")
