"""User Offboarding tab component"""

import logging
from typing import Any

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class UserOffboardingTab(StreamlitComponent):
    """Component for user offboarding and deprovisioning"""

    def __init__(self, container: ContainerProtocol) -> None:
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
                user_names: list[str] = [u.user_name for u in users] if users else []

                if user_names:
                    selected_user = st.selectbox(
                        "User to Offboard",
                        options=user_names,
                        key="offboarding_user_select",
                    )

                    offboarding_date = st.date_input(
                        "Offboarding Date",
                        key="offboarding_date_input",
                    )

                    reason = st.selectbox(
                        "Reason for Offboarding",
                        ["Resignation", "Termination", "Transfer", "Retirement", "Other"],
                        key="offboarding_reason_select",
                    )

                    if st.button("🗑️ Initiate Offboarding", key="initiate_offboarding_btn"):
                        if selected_user and reason:
                            self._execute_offboarding(selected_user, offboarding_date, reason)
                else:
                    st.info("No users available.")

            except Exception as e:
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

    def _execute_offboarding(self, user_name: str, offboarding_date: Any, reason: str) -> None:
        """Execute user offboarding"""
        try:
            user_service = self.container.get("user_service")

            with st.spinner(f"Offboarding {user_name}..."):
                result = user_service.offboard_user(user_name, offboarding_date, reason)

                if result.success:
                    st.success(f"✅ User {user_name} offboarded successfully")
                    st.markdown("**Offboarding Actions Completed:**")
                    st.write("  ✓ All roles revoked")
                    st.write("  ✓ Account disabled")
                    st.write("  ✓ Authentication tokens revoked")
                    st.write("  ✓ Network policies removed")
                    st.rerun()
                else:
                    st.error(f"❌ Offboarding failed: {result.error_message}")

        except Exception as e:
            st.error(f"❌ Error offboarding user: {str(e)}")
            logger.exception("User offboarding error")
