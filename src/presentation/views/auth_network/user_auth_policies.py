"""User Authentication Policies tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.presentation.views.user_management.shared import AUTH_POLICIES
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class UserAuthPoliciesTab(StreamlitComponent):
    """Component for managing user authentication policies"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the User Authentication Policies tab"""
        st.markdown("#### User Authentication Policy Assignment")
        st.markdown("Configure authentication policies for different user types")

        col1, col2 = st.columns([0.5, 0.5])

        with col1:
            st.markdown("#### Policy Types")
            for policy_name, description in AUTH_POLICIES.items():
                with st.expander(policy_name):
                    st.write(description)

        with col2:
            st.markdown("#### Assign Policy to User")
            try:
                user_service = self.container.get("user_service")
                users_result = user_service.get_all_users() if user_service else None
                users = users_result.value if users_result and users_result.is_success() else []
                user_names: list[str] = [u.user_name for u in users] if users else []

                if user_names:
                    selected_user = st.selectbox(
                        "User",
                        options=user_names,
                        key="user_auth_policy_user_select",
                    )

                    policy = st.selectbox(
                        "Authentication Policy",
                        options=list(AUTH_POLICIES.keys()),
                        key="user_auth_policy_select",
                    )

                    if st.button("✅ Apply Policy", key="apply_user_auth_policy_btn"):
                        if selected_user:
                            self._apply_policy(selected_user, policy)
                else:
                    st.info("No users available.")

            except AppError:
                st.warning("Error loading users")
                logger.exception("User loading error")

    def _apply_policy(self, user_name: str, policy: str) -> None:
        """Apply authentication policy to user"""
        try:
            user_service = self.container.get("user_service")
            result = user_service.assign_auth_policy(user_name, policy)

            if result.success:
                st.success(f"✅ Policy {policy} assigned to {user_name}")
                st.rerun()
            else:

                st.error(f"❌ Error: {result.error_message}")
        except AppError as e:
            logger.exception("Auth policy assignment error")
            st.error(f"❌ Error assigning policy: {str(e)}")
