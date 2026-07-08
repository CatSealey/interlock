"""User and authentication policy form components (SOLID-compliant refactor)

Architecture:
- Renderers: Render form fields (SRP)
- Components: Orchestrate renderers + validation (DIP)

Benefits:
- ✓ Single responsibility: form rendering separate from validation
- ✓ Dependency injection: renderers are injectable
- ✓ Testable: can mock renderers without Streamlit
"""

from typing import Any, Optional, List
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
                    user_name=str(form_data["user_name"]) if form_data["user_name"] else "",
                    user_type=str(form_data["user_type"]) if form_data["user_type"] else "",
                    email=str(form_data["email"]) if form_data["email"] else "",
                    display_name=str(form_data["display_name"]) if isinstance(form_data["display_name"], str) else None,
                    description=str(form_data["description"]) if isinstance(form_data["description"], str) else None,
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
                user_name_val = str(form_data["user_name"]) if form_data["user_name"] else ""
                policy_type_val = str(form_data["policy_type"]) if form_data["policy_type"] else ""
                return AuthPolicyDTO(
                    policy_id=f"{user_name_val}_{policy_type_val}",
                    user_name=user_name_val,
                    policy_type=policy_type_val,
                    requires_mfa=bool(form_data["requires_mfa"]) if isinstance(form_data["requires_mfa"], bool) else False,
                    requires_sso=bool(form_data["requires_sso"]) if isinstance(form_data["requires_sso"], bool) else False,
                    ip_restricted=bool(form_data["ip_restricted"]) if isinstance(form_data["ip_restricted"], bool) else False,
                    allowed_ips=str(form_data["allowed_ips"]).split(',') if isinstance(form_data["allowed_ips"], str) else None,
                    description=str(form_data["description"]) if isinstance(form_data["description"], str) else None,
                )

        return None
