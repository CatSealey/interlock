"""User Network Policies tab component"""

import logging
from typing import Optional

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.presentation.views.user_management.shared import NETWORK_POLICIES
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class UserNetworkPoliciesTab(StreamlitComponent):
    """Component for managing user network policies"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the User Network Policies tab"""
        st.markdown("#### User Network Policy & Access Restriction Management")
        st.markdown("Control which networks and IPs can access specific users")

        col1, col2 = st.columns([0.5, 0.5])

        with col1:
            st.markdown("#### Available Network Policies")
            for policy_name, description in NETWORK_POLICIES.items():
                with st.expander(policy_name):
                    st.write(description)

        with col2:
            st.markdown("#### Assign Network Policy to User")
            try:
                user_service = self.container.get("user_service")
                users_result = user_service.get_all_users() if user_service else None
                users = users_result.value if users_result and users_result.is_success() else []
                user_names: list[str] = [u.user_name for u in users] if users else []

                if user_names:
                    selected_user = st.selectbox(
                        "User",
                        options=user_names,
                        key="user_network_policy_user_select",
                    )

                    policy = st.selectbox(
                        "Network Policy",
                        options=list(NETWORK_POLICIES.keys()),
                        key="user_network_policy_select",
                    )

                    if policy == "Custom":
                        cidr_blocks = st.text_area(
                            "CIDR Blocks (one per line)",
                            placeholder="192.168.1.0/24\n10.0.0.0/8",
                            key="user_custom_cidr_input",
                        )
                    else:
                        cidr_blocks = None

                    if st.button("✅ Apply Network Policy", key="apply_user_network_policy_btn"):
                        if selected_user:
                            self._apply_network_policy(selected_user, policy, cidr_blocks)
                else:
                    st.info("No users available.")

            except AppError:
                st.warning("Error loading users")
                logger.exception("User loading error")

    def _apply_network_policy(
            self, user_name: str, policy: str, cidr_blocks: Optional[str]) -> None:
        """Apply network policy to user"""
        try:
            user_service = self.container.get("user_service")
            result = user_service.assign_network_policy(user_name, policy, cidr_blocks)

            if result.success:
                st.success(f"✅ Network policy {policy} assigned to {user_name}")
                st.rerun()
            else:

                st.error(f"❌ Error: {result.error_message}")
        except AppError as e:
            logger.exception("Network policy assignment error")
            st.error(f"❌ Error applying network policy: {str(e)}")
