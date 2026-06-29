"""Role data table components"""

from typing import List, Optional
import streamlit as st
import pandas as pd
from src.ui.components.base import BaseTable
from src.domain.contracts.rbac import RoleDefinitionDTO, RoleBindingDTO


class RoleTable(BaseTable):
    """Reusable table for displaying roles"""

    def __init__(
        self,
        roles: List[RoleDefinitionDTO],
        key_prefix: str = "role_table",
        selectable: bool = False,
    ):
        super().__init__(key_prefix)
        self.roles = roles
        self.selectable = selectable

    def _render_table(self) -> None:
        """Render role table with filtering and sorting"""
        if not self.roles:
            st.info("No roles defined yet")
            return

        col1, col2, col3 = st.columns([2, 2, 1])

        with col1:
            search = st.text_input(
                "Search roles",
                placeholder="Filter by name...",
                key=self._get_key("search"),
            )

        with col2:
            scope_filter = st.multiselect(
                "Filter by scope",
                options=["ACCOUNT", "DATABASE", "SCHEMA"],
                default=["ACCOUNT", "DATABASE", "SCHEMA"],
                key=self._get_key("scope"),
            )

        with col3:
            show_disabled = st.checkbox(
                "Show disabled",
                value=False,
                key=self._get_key("disabled"),
            )

        # Filter roles
        filtered_roles = [
            r
            for r in self.roles
            if (not search or search.lower() in r.role_name.lower())
            and r.role_scope in scope_filter
            and (show_disabled or r.is_enabled)
        ]

        if not filtered_roles:
            st.warning("No roles match filters")
            return

        # Create DataFrame
        data = []
        for role in filtered_roles:
            data.append({
                "Role Name": role.role_name,
                "Scope": role.role_scope,
                "Type": "🚨 Bespoke" if role.is_bespoke else "✅ Managed",
                "Owner": role.business_owner or "—",
                "Status": "✅ Enabled" if role.is_enabled else "❌ Disabled",
                "Parent": role.parent_role_name or "—",
            })

        df = pd.DataFrame(data)

        # Display table
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )

    def render(self) -> None:
        """Render the table"""
        self._render_table()


class RoleBindingTable(BaseTable):
    """Reusable table for displaying role bindings"""

    def __init__(
        self,
        bindings: List[RoleBindingDTO],
        key_prefix: str = "binding_table",
    ):
        super().__init__(key_prefix)
        self.bindings = bindings

    def _render_table(self) -> None:
        """Render role binding table"""
        if not self.bindings:
            st.info("No role bindings yet")
            return

        col1, col2, col3 = st.columns([2, 2, 1])

        with col1:
            role_filter = st.text_input(
                "Filter by role",
                placeholder="Search role name...",
                key=self._get_key("role"),
            )

        with col2:
            grantee_filter = st.text_input(
                "Filter by grantee",
                placeholder="Search grantee name...",
                key=self._get_key("grantee"),
            )

        with col3:
            type_filter = st.multiselect(
                "Type",
                options=["USER", "ROLE"],
                default=["USER", "ROLE"],
                key=self._get_key("type"),
            )

        # Filter bindings
        filtered = [
            b
            for b in self.bindings
            if (not role_filter or role_filter.lower() in b.role_name.lower())
            and (not grantee_filter or grantee_filter.lower() in b.grantee_name.lower())
            and b.grantee_type in type_filter
        ]

        if not filtered:
            st.warning("No bindings match filters")
            return

        # Create DataFrame
        data = []
        for binding in filtered:
            data.append({
                "Role": binding.role_name,
                "Grantee": binding.grantee_name,
                "Type": binding.grantee_type,
                "Reason": binding.binding_reason or "—",
                "Status": "🚨 Exception" if binding.is_exception else "✅ Standard",
                "Approved By": binding.approved_by or "—",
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
