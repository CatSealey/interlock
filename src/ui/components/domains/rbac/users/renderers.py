"""User rendering layer - abstractions for different render strategies (OCP + DIP)."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union, Literal
import streamlit as st
from src.domain.contracts.user import UserDTO, AuthPolicyDTO


class TableRenderer(ABC):
    """Abstract renderer for tables."""

    @abstractmethod
    def render_table(self, data: List[Dict[str, str]]) -> None:
        """Render table with data."""
        pass


class StreamlitTableRenderer(TableRenderer):
    """Render tables using Streamlit."""

    def __init__(self, use_container_width: bool = True) -> None:
        self.width: Literal["stretch", "content"] = "stretch" if use_container_width else "content"

    def render_table(self, data: List[Dict[str, str]]) -> None:
        """Render table using st.dataframe."""
        st.dataframe(
            data=data,
            width=self.width,
            hide_index=True,
        )


class DetailRenderer(ABC):
    """Abstract renderer for detail views."""

    @abstractmethod
    def render_detail(self, item: Union[UserDTO, AuthPolicyDTO]) -> None:
        """Render detail view for an item."""
        pass


class UserDetailRenderer(DetailRenderer):
    """Render user detail views."""

    def render_detail(self, item: Union[UserDTO, AuthPolicyDTO]) -> None:
        """Render user details."""
        if not isinstance(item, UserDTO):
            st.warning("Expected UserDTO for user detail view")
            return

        st.subheader(f"👤 {item.user_name}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Email", item.email or "—")
        with col2:
            st.metric("Type", item.user_type.replace("_", " "))
        with col3:
            st.metric("Status", "Active" if item.is_enabled else "Inactive")

        col1, col2 = st.columns(2)
        with col1:
            if item.display_name:
                st.metric("Display Name", item.display_name)
        with col2:
            if item.last_login:
                st.metric("Last Login", item.last_login)

        if item.description:
            st.markdown(f"**Description:** {item.description}")

        if item.must_change_password:
            st.warning("User must change password on next login")


class AuthPolicyDetailRenderer(DetailRenderer):
    """Render authentication policy detail views."""

    def render_detail(self, item: Union[UserDTO, AuthPolicyDTO]) -> None:
        """Render authentication policy details."""
        if not isinstance(item, AuthPolicyDTO):
            st.warning("Expected AuthPolicyDTO for policy detail view")
            return

        st.subheader(f"🔐 Policy for {item.user_name}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Policy Type", item.policy_type.replace("_", " "))
        with col2:
            st.metric("Status", "Active" if item.is_active else "Inactive")
        with col3:
            st.metric("MFA Required", "Yes" if item.requires_mfa else "No")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("SSO Required", "Yes" if item.requires_sso else "No")
        with col2:
            st.metric("IP Restricted", "Yes" if item.ip_restricted else "No")
        with col3:
            pass

        if item.description:
            st.markdown(f"**Description:** {item.description}")

        if item.ip_restricted and item.allowed_ips:
            st.markdown("**Allowed IPs:**")
            for ip in item.allowed_ips:
                st.code(ip)


class FormRenderer(ABC):
    """Abstract renderer for forms."""

    @abstractmethod
    def render_form(self, **kwargs) -> Optional[Dict[str, Any]]:
        """Render form and return submitted data."""
        pass


class UserCreatorFormRenderer(FormRenderer):
    """Render user creation form."""

    def render_form(self, **kwargs) -> Optional[Dict[str, Any]]:
        """Render user creation form fields."""
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("User Details")

            user_name = st.text_input(
                "User Name",
                placeholder="john.doe",
                help="Unique identifier for the user",
                key=kwargs.get("user_name_key", "user_name"),
            )

            user_type = st.selectbox(
                "User Type",
                options=["STANDARD_USER", "SERVICE_PRINCIPAL", "ADMIN_USER", "EMAIL_ONLY_USER", "PARTNER_CONTRACTOR"],
                help="Category of user account",
                key=kwargs.get("user_type_key", "user_type"),
            )

            email = st.text_input(
                "Email",
                placeholder="john.doe@company.com",
                help="User's email address",
                key=kwargs.get("email_key", "email"),
            )

        with col2:
            st.subheader("Additional Info")

            display_name = st.text_input(
                "Display Name",
                placeholder="John Doe",
                help="Full name for display",
                key=kwargs.get("display_name_key", "display_name"),
            )

            description = st.text_area(
                "Description",
                placeholder="User role and purpose",
                height=80,
                key=kwargs.get("description_key", "description"),
            )

        return {
            "user_name": user_name,
            "user_type": user_type,
            "email": email,
            "display_name": display_name,
            "description": description,
        }


class AuthPolicyFormRenderer(FormRenderer):
    """Render authentication policy assignment form."""

    def render_form(self, available_users: Optional[List[str]] = None, **kwargs) -> Optional[Dict[str, Any]]:
        """Render policy assignment form fields."""
        available_users = available_users or []

        st.subheader("Assign Authentication Policy")

        col1, col2 = st.columns(2)

        with col1:
            if not available_users:
                st.warning("No users available. Create users first.")
                return None

            user_name = st.selectbox(
                "User",
                options=available_users,
                key=kwargs.get("user_name_key", "user_name"),
            )

            policy_type = st.selectbox(
                "Policy Type",
                options=["HUMAN_STANDARD", "HUMAN_ADMIN", "SERVICE_PRINCIPALS", "SERVICE_PRINCIPALS_LEGACY"],
                key=kwargs.get("policy_type_key", "policy_type"),
            )

            requires_mfa = st.checkbox(
                "Require MFA",
                value=True,
                key=kwargs.get("requires_mfa_key", "requires_mfa"),
            )

            requires_sso = st.checkbox(
                "Require SSO",
                value=True,
                key=kwargs.get("requires_sso_key", "requires_sso"),
            )

        with col2:
            ip_restricted = st.checkbox(
                "IP Restricted",
                value=False,
                key=kwargs.get("ip_restricted_key", "ip_restricted"),
            )

            allowed_ips: Optional[List[str]] = None
            if ip_restricted:
                ips_input = st.text_area(
                    "Allowed IPs (one per line)",
                    placeholder="192.168.1.0/24\n10.0.0.0/8",
                    height=120,
                    key=kwargs.get("allowed_ips_key", "allowed_ips"),
                )
                if ips_input:
                    allowed_ips = [ip.strip() for ip in ips_input.split("\n") if ip.strip()]

            description = st.text_input(
                "Policy Description",
                placeholder="Purpose of this policy",
                key=kwargs.get("description_key", "description"),
            )

        return {
            "user_name": user_name,
            "policy_type": policy_type,
            "requires_mfa": requires_mfa,
            "requires_sso": requires_sso,
            "ip_restricted": ip_restricted,
            "allowed_ips": allowed_ips,
            "description": description,
        }
