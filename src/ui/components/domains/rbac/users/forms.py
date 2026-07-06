"""User and authentication policy form components (SOLID-compliant refactor)

Architecture:
- Renderers: Render form fields (SRP)
- Components: Orchestrate renderers + validation (DIP)

Benefits:
- ✓ Single responsibility: form rendering separate from validation
- ✓ Dependency injection: renderers are injectable
- ✓ Testable: can mock renderers without Streamlit
"""

from typing import Optional, List
import streamlit as st
from src.ui.components.core.base import BaseComponent
from src.ui.components.domains.rbac.users.renderers import (
    FormRenderer,
    UserCreatorFormRenderer,
    AuthPolicyFormRenderer,
)
from src.domain.contracts.user import UserDTO, AuthPolicyDTO


class UserCreatorForm(BaseComponent):
    """Form for creating users - dependency injection pattern."""

    def __init__(
        self,
        key_prefix: str = "user_creator",
        renderer: Optional[FormRenderer] = None,
    ):
        super().__init__(key_prefix)
        self.renderer = renderer or UserCreatorFormRenderer()

    def render(self) -> Optional[UserDTO]:
        """Render complete form."""
        with st.form(f"{self.key_prefix}_form"):
            form_data = self.renderer.render_form(
                user_name_key=self._get_key("name"),
                user_type_key=self._get_key("type"),
                email_key=self._get_key("email"),
                display_name_key=self._get_key("display_name"),
                description_key=self._get_key("description"),
            )

            col1, col2 = st.columns(2)
            with col1:
                submitted = st.form_submit_button("✅ Create User", use_container_width=True)
            with col2:
                st.form_submit_button("❌ Cancel", use_container_width=True)

            if submitted and form_data:
                return UserDTO(
                    user_name=form_data["user_name"],
                    user_type=form_data["user_type"],
                    email=form_data["email"],
                    display_name=form_data["display_name"] if form_data["display_name"] else None,
                    description=form_data["description"] if form_data["description"] else None,
                )

        return None


class AuthPolicyForm(BaseComponent):
    """Form for assigning authentication policies - dependency injection pattern."""

    def __init__(
        self,
        available_users: Optional[List[str]] = None,
        key_prefix: str = "auth_policy",
        renderer: Optional[FormRenderer] = None,
    ):
        super().__init__(key_prefix)
        self.available_users = available_users or []
        self.renderer = renderer or AuthPolicyFormRenderer()

    def render(self) -> Optional[AuthPolicyDTO]:
        """Render complete form."""
        with st.form(f"{self.key_prefix}_form"):
            form_data = self.renderer.render_form(
                available_users=self.available_users,
                user_name_key=self._get_key("user"),
                policy_type_key=self._get_key("type"),
                requires_mfa_key=self._get_key("mfa"),
                requires_sso_key=self._get_key("sso"),
                ip_restricted_key=self._get_key("ip_restricted"),
                allowed_ips_key=self._get_key("ips"),
                description_key=self._get_key("description"),
            )

            col1, col2 = st.columns(2)
            with col1:
                submitted = st.form_submit_button("✅ Assign Policy", use_container_width=True)
            with col2:
                st.form_submit_button("❌ Cancel", use_container_width=True)

            if submitted and form_data:
                return AuthPolicyDTO(
                    policy_id=f"{form_data['user_name']}_{form_data['policy_type']}",
                    user_name=form_data["user_name"],
                    policy_type=form_data["policy_type"],
                    requires_mfa=form_data["requires_mfa"],
                    requires_sso=form_data["requires_sso"],
                    ip_restricted=form_data["ip_restricted"],
                    allowed_ips=form_data["allowed_ips"],
                    description=form_data["description"] if form_data["description"] else None,
                )

        return None
