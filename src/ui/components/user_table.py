"""User management table components"""

from typing import List
import streamlit as st
import pandas as pd
from src.ui.components.base import BaseTable
from src.domain.contracts.user import UserDTO, AuthPolicyDTO


class UserTable(BaseTable):
    """Table for displaying users"""

    def __init__(
        self,
        users: List[UserDTO],
        key_prefix: str = "user_table",
    ):
        super().__init__(key_prefix)
        self.users = users

    def _render_table(self) -> None:
        """Render user table with filtering"""
        if not self.users:
            st.info("No users defined yet")
            return

        col1, col2, col3 = st.columns([2, 2, 1])

        with col1:
            search = st.text_input(
                "Search users",
                placeholder="Filter by name or email...",
                key=self._get_key("search"),
            )

        with col2:
            type_filter = st.multiselect(
                "Filter by type",
                options=["STANDARD_USER", "SERVICE_PRINCIPAL", "ADMIN_USER", "EMAIL_ONLY_USER", "PARTNER_CONTRACTOR"],
                default=["STANDARD_USER", "SERVICE_PRINCIPAL", "ADMIN_USER", "EMAIL_ONLY_USER", "PARTNER_CONTRACTOR"],
                key=self._get_key("type"),
            )

        with col3:
            show_disabled = st.checkbox(
                "Show disabled",
                value=False,
                key=self._get_key("disabled"),
            )

        # Filter users
        filtered_users = [
            u
            for u in self.users
            if (not search or search.lower() in u.user_name.lower() or search.lower() in u.email.lower())
            and u.user_type in type_filter
            and (show_disabled or u.is_enabled)
        ]

        if not filtered_users:
            st.warning("No users match filters")
            return

        # Create DataFrame
        data = []
        for user in filtered_users:
            data.append({
                "User Name": user.user_name,
                "Email": user.email,
                "Type": user.user_type.replace("_", " "),
                "Display Name": user.display_name or "—",
                "Status": "✅ Enabled" if user.is_enabled else "❌ Disabled",
                "Last Login": user.last_login or "—",
            })

        df = pd.DataFrame(data)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )

    def render(self) -> None:
        """Render the table"""
        self._render_table()


class AuthPolicyTable(BaseTable):
    """Table for displaying authentication policies"""

    def __init__(
        self,
        policies: List[AuthPolicyDTO],
        key_prefix: str = "policy_table",
    ):
        super().__init__(key_prefix)
        self.policies = policies

    def _render_table(self) -> None:
        """Render policy table"""
        if not self.policies:
            st.info("No authentication policies assigned yet")
            return

        col1, col2, col3 = st.columns([2, 2, 1])

        with col1:
            user_filter = st.text_input(
                "Filter by user",
                placeholder="Search user name...",
                key=self._get_key("user"),
            )

        with col2:
            type_filter = st.multiselect(
                "Filter by type",
                options=["HUMAN_STANDARD", "HUMAN_ADMIN", "SERVICE_PRINCIPALS", "SERVICE_PRINCIPALS_LEGACY"],
                default=["HUMAN_STANDARD", "HUMAN_ADMIN", "SERVICE_PRINCIPALS"],
                key=self._get_key("type"),
            )

        with col3:
            show_inactive = st.checkbox(
                "Show inactive",
                value=False,
                key=self._get_key("inactive"),
            )

        # Filter policies
        filtered = [
            p
            for p in self.policies
            if (not user_filter or user_filter.lower() in p.user_name.lower())
            and p.policy_type in type_filter
            and (show_inactive or p.is_active)
        ]

        if not filtered:
            st.warning("No policies match filters")
            return

        # Create DataFrame
        data = []
        for policy in filtered:
            security = []
            if policy.requires_mfa:
                security.append("MFA")
            if policy.requires_sso:
                security.append("SSO")
            if policy.ip_restricted:
                security.append("IP-Restricted")

            data.append({
                "User": policy.user_name,
                "Policy Type": policy.policy_type.replace("_", " "),
                "Security": ", ".join(security) if security else "—",
                "Status": "✅ Active" if policy.is_active else "❌ Inactive",
                "Description": policy.description or "—",
            })

        df = pd.DataFrame(data)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )

    def render(self) -> None:
        """Render the table"""
        self._render_table()
