"""User management form components"""

from typing import Optional, List
import streamlit as st
from src.ui.components.base import BaseForm
from src.domain.contracts.user import UserDTO, AuthPolicyDTO
from src.domain.user.models import UserType, AuthPolicyType


class UserCreatorForm(BaseForm):
    """Form for creating new users"""

    def __init__(self, key_prefix: str = "user_creator"):
        super().__init__(key_prefix)

    def _render_fields(self) -> Optional[UserDTO]:
        """Render form fields for user creation"""
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("User Details")

            user_name = st.text_input(
                "User Name",
                placeholder="john.doe",
                help="Unique identifier for the user",
                key=self._get_key("name"),
            )

            user_type = st.selectbox(
                "User Type",
                options=[e.value for e in UserType],
                help="Category of user account",
                key=self._get_key("type"),
            )

            email = st.text_input(
                "Email",
                placeholder="john.doe@company.com",
                help="User's email address",
                key=self._get_key("email"),
            )

        with col2:
            st.subheader("Additional Info")

            display_name = st.text_input(
                "Display Name",
                placeholder="John Doe",
                help="Full name for display",
                key=self._get_key("display_name"),
            )

            description = st.text_area(
                "Description",
                placeholder="User role and purpose",
                height=80,
                key=self._get_key("description"),
            )

        # Buttons
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("✅ Create User", use_container_width=True)
        with col2:
            st.form_submit_button("❌ Cancel", use_container_width=True)

        if submitted:
            return UserDTO(
                user_name=user_name,
                user_type=user_type,
                email=email,
                display_name=display_name if display_name else None,
                description=description if description else None,
            )

        return None

    def render(self) -> Optional[UserDTO]:
        """Render complete form"""
        return self.render_form(f"{self.key_prefix}_form")


class AuthPolicyForm(BaseForm):
    """Form for assigning authentication policies"""

    def __init__(self, available_users: List[str] = None, key_prefix: str = "auth_policy"):
        super().__init__(key_prefix)
        self.available_users = available_users or []

    def _render_fields(self) -> Optional[dict]:
        """Render form fields for policy assignment"""
        st.subheader("Assign Authentication Policy")

        col1, col2 = st.columns(2)

        with col1:
            if not self.available_users:
                st.warning("No users available. Create users first.")
                return None

            user_name = st.selectbox(
                "User",
                options=self.available_users,
                key=self._get_key("user"),
            )

            policy_type = st.selectbox(
                "Policy Type",
                options=[e.value for e in AuthPolicyType],
                key=self._get_key("type"),
            )

            requires_mfa = st.checkbox(
                "Require MFA",
                value=True,
                key=self._get_key("mfa"),
            )

            requires_sso = st.checkbox(
                "Require SSO",
                value=True,
                key=self._get_key("sso"),
            )

        with col2:
            ip_restricted = st.checkbox(
                "🔒 IP Restricted",
                value=False,
                key=self._get_key("ip_restricted"),
            )

            allowed_ips = None
            if ip_restricted:
                ips_input = st.text_area(
                    "Allowed IPs (one per line)",
                    placeholder="192.168.1.0/24\n10.0.0.0/8",
                    height=120,
                    key=self._get_key("ips"),
                )
                if ips_input:
                    allowed_ips = [ip.strip() for ip in ips_input.split("\n") if ip.strip()]

            description = st.text_input(
                "Policy Description",
                placeholder="Purpose of this policy",
                key=self._get_key("description"),
            )

        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("✅ Assign Policy", use_container_width=True)
        with col2:
            st.form_submit_button("❌ Cancel", use_container_width=True)

        if submitted:
            return {
                "user_name": user_name,
                "policy_type": policy_type,
                "requires_mfa": requires_mfa,
                "requires_sso": requires_sso,
                "ip_restricted": ip_restricted,
                "allowed_ips": allowed_ips,
                "description": description if description else None,
            }

        return None

    def render(self) -> Optional[dict]:
        """Render complete form"""
        return self.render_form(f"{self.key_prefix}_form")
