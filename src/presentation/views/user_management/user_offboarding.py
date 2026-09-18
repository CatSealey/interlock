"""User Offboarding tab component"""

import logging
from typing import Any

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.infrastructure.provider_config import provider_display_name
from src.domain.core.exceptions import AppError

PROVIDER_NAME = provider_display_name()

logger = logging.getLogger(__name__)


class UserOffboardingTab(StreamlitComponent):
    """Component for user offboarding and deprovisioning"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the User Offboarding tab"""
        st.markdown("#### User Offboarding & Deprovisioning")
        st.markdown("One-click offboarding with automated role revocation and access cleanup")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Select User to Offboard")
            try:
                user_service = self.container.get("user_service")
                result = user_service.get_all_users() if user_service else None
                users: list[Any] = result.value if result and result.success else []

                # In a real scenario, we'd want to know if the user is SCIM-managed
                # We can check the 'owner' attribute if it's available in the DTO

                user_names: list[str] = [u.user_name for u in users] if users else []

                if user_names:
                    selected_user_name = st.selectbox(
                        "User to Offboard",
                        options=user_names,
                        key="offboarding_user_select",
                    )

                    selected_user = next(
                        (u for u in users if u.user_name == selected_user_name), None)
                    is_scim_managed = False
                    if selected_user and hasattr(selected_user, 'owner'):
                        is_scim_managed = selected_user.owner in [
                            'AAD_PROVISIONER', 'OKTA_PROVISIONER', 'GENERIC_SCIM_PROVISIONER']

                    if is_scim_managed:
                        st.warning(
                            "🔒 **SCIM Managed User.** This user is managed by an external " \
                            "Identity Provider.")
                        offboard_mode = st.radio(
                            "Offboarding Path",
                            ["Identity Provider (Permanent)", "Emergency Lock (Snowflake Only)"],
                            key="offboarding_mode_select"
                        )
                    else:
                        offboard_mode = "Manual"

                    if is_scim_managed and offboard_mode == "Identity Provider (Permanent)":
                        st.info(
                            f"Instructions: Offboard this user in Azure AD / Okta. "
                            f"SCIM will automatically disable the user in {PROVIDER_NAME}.")
                        if st.button("🔗 Open IdP Portal", key="open_idp_offboard_btn"):
                            st.info("Directing to IdP portal... (Placeholder API Call)")
                    else:
                        offboarding_date = st.date_input(
                            "Offboarding Date",
                            key="offboarding_date_input",
                        )

                        reason = st.selectbox(
                            "Reason for Offboarding",
                            ["Resignation", "Termination", "Transfer", "Retirement", "Other"],
                            key="offboarding_reason_select",
                        )

                        btn_label = "🚨 Emergency Lock User" if is_scim_managed else \
                            "🗑️ Initiate Offboarding"
                        if st.button(btn_label, key="initiate_offboarding_btn"):
                            if selected_user_name and reason:
                                self._execute_offboarding(
                                    selected_user_name, offboarding_date, reason, is_scim_managed)
                else:
                    st.info("No users available.")

            except AppError as e:
                st.warning(f"Could not load users: {str(e)}")
                logger.exception("User loading error")

        with col2:
            st.markdown("#### Offboarding Checklist")
            st.checkbox("✅ Revoke all role assignments", key="revoke_roles_check")
            st.checkbox("✅ Disable database account", key="disable_account_check")
            st.checkbox("✅ Revoke authentication tokens", key="revoke_tokens_check")
            st.checkbox("✅ Remove network policies", key="remove_network_check")
            st.checkbox("✅ Audit log all actions", key="audit_log_check")
            st.checkbox("✅ Notify team members", key="notify_team_check")

    def _execute_offboarding(
            self, user_name: str, offboarding_date: Any, reason: str,
            is_scim_managed: bool = False) -> None:
        """Execute user offboarding"""
        try:
            user_service = self.container.get("user_service")

            with st.spinner(f"Offboarding {user_name}..."):
                if is_scim_managed:
                    # Placeholder for IdP API call to disable user at source
                    st.warning(f"🚨 **EMERGENCY ACTION:** Disabling SCIM-managed "
                               f"user directly in {PROVIDER_NAME}.")
                    # self._trigger_idp_offboard(user_name)

                result = user_service.offboard_user(user_name, offboarding_date, reason)

                if result.success:
                    action = "locked" if is_scim_managed else "offboarded"
                    st.success(f"✅ User {user_name} {action} successfully")
                    st.markdown("**Offboarding Actions Completed:**")
                    st.write(f"  ✓ Account disabled in {PROVIDER_NAME}")
                    if not is_scim_managed:
                        st.write("  ✓ All roles revoked")
                        st.write("  ✓ Authentication tokens revoked")
                        st.write("  ✓ Network policies removed")
                    else:
                        st.info("💡 **Note:** To prevent SCIM from re-enabling this user, " \
                        "you MUST also disable them in your Identity Provider.")

                    st.rerun()
                else:

                    st.error(f"❌ Offboarding failed: {result.error_message}")
        except AppError as e:
            logger.exception("User offboarding error")
            st.error(f"❌ Error offboarding user: {str(e)}")

    def _trigger_idp_offboard(self, user_name: str) -> bool:
        """
        PLACEHOLDER: Trigger offboarding via Identity Provider API (e.g. Microsoft Graph API)

        Example implementation would call:
        PATCH https://graph.microsoft.com/v1.0/users/{userId}
        { "accountEnabled": false }
        """
        logger.info('Triggering IdP offboarding for %s', user_name)
        return True
