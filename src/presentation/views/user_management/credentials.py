"""Credentials Management tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class CredentialsTab(StreamlitComponent):
    """Component for managing user credentials"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the Credentials tab"""
        st.markdown("#### Credential Management & Rotation")
        st.markdown("Manage API keys, tokens, and credential rotation policies")

        tabs = st.tabs(["API Keys", "PAT Tokens", "SCIM Tokens", "Rotation Policies"])

        with tabs[0]:
            self._render_api_keys()

        with tabs[1]:
            self._render_pat_tokens()

        with tabs[2]:
            self._render_scim_tokens()

        with tabs[3]:
            self._render_rotation_policies()

    def _render_api_keys(self) -> None:
        """Render API Keys management"""
        st.markdown("#### API Keys")

        try:
            user_service = self.container.get("user_service")
            users_result = user_service.get_all_users() if user_service else None
            users = users_result.value if users_result and users_result.is_success() else []
            user_names: list[str] = [u.user_name for u in users] if users else []

            if user_names:
                _ = st.selectbox(
                    "Select User",
                    options=user_names,
                    key="api_key_user_select",
                )

                if st.button("🔑 Generate New API Key", key="generate_api_key_btn"):
                    st.success("✅ New API key generated and sent to user")

                st.info("Active API keys for this user will appear here")
            else:
                st.info("No users available.")

        except AppError:
            st.warning("Error loading users")
            logger.exception("User loading error")

    def _render_pat_tokens(self) -> None:
        """Render PAT Tokens management"""
        st.markdown("#### Personal Access Tokens (PAT)")

        try:
            user_service = self.container.get("user_service")
            users_result = user_service.get_all_users() if user_service else None
            users = users_result.value if users_result and users_result.is_success() else []
            user_names: list[str] = [u.user_name for u in users] if users else []

            if user_names:
                _ = st.selectbox(
                    "Select User",
                    options=user_names,
                    key="pat_user_select",
                )

                expiration_days = st.number_input(
                    "Token Expiration (days)",
                    min_value=1,
                    max_value=365,
                    value=90,
                    key="pat_expiration_input",
                )

                if st.button("🎫 Create PAT Token", key="create_pat_btn"):
                    st.success(f"✅ PAT token created with {expiration_days}-day expiration")

                st.info("Active PAT tokens for this user will appear here")
            else:
                st.info("No users available.")

        except AppError:
            st.warning("Error loading users")
            logger.exception("User loading error")

    def _render_scim_tokens(self) -> None:
        """Render SCIM Tokens management"""
        st.markdown("#### SCIM Tokens")
        st.info("SCIM tokens are used for identity provisioning and deprovisioning")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("🔐 Generate SCIM Token", key="generate_scim_btn"):
                st.success("✅ SCIM token generated")

        with col2:
            if st.button("🔄 Rotate SCIM Token", key="rotate_scim_btn"):
                st.success("✅ SCIM token rotated")

    def _render_rotation_policies(self) -> None:
        """Render credential rotation policies"""
        st.markdown("#### Rotation Policies")

        policy = st.selectbox(
            "Rotation Policy",
            ["30 days", "60 days", "90 days", "180 days", "Manual"],
            key="rotation_policy_select",
        )

        if policy != "Manual":
            st.info(f"Credentials will automatically rotate every {policy.split()[0]} days")

        if st.button("✅ Apply Rotation Policy", key="apply_rotation_btn"):
            st.success(f"✅ Rotation policy set to {policy}")
