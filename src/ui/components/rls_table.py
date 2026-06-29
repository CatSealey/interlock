"""RLS policy and assignment table components"""

from typing import List, Optional
import streamlit as st
import pandas as pd
from src.ui.components.base import BaseTable
from src.domain.contracts.rls import RLSPolicyDTO, RLSAssignmentDTO


class RLSPolicyTable(BaseTable):
    """Table for displaying RLS policies"""

    def __init__(
        self,
        policies: List[RLSPolicyDTO],
        key_prefix: str = "rls_policy_table",
    ):
        super().__init__(key_prefix)
        self.policies = policies

    def _render_table(self) -> None:
        """Render policy table with filtering"""
        if not self.policies:
            st.info("No RLS policies defined yet")
            return

        col1, col2, col3 = st.columns([2, 2, 1])

        with col1:
            search = st.text_input(
                "Search policies",
                placeholder="Filter by name...",
                key=self._get_key("search"),
            )

        with col2:
            type_filter = st.multiselect(
                "Filter by type",
                options=["MASKING", "ROW_ACCESS"],
                default=["MASKING", "ROW_ACCESS"],
                key=self._get_key("type"),
            )

        with col3:
            show_disabled = st.checkbox(
                "Show disabled",
                value=False,
                key=self._get_key("disabled"),
            )

        # Filter policies
        filtered_policies = [
            p
            for p in self.policies
            if (not search or search.lower() in p.policy_name.lower())
            and p.policy_type in type_filter
            and (show_disabled or p.is_enabled)
        ]

        if not filtered_policies:
            st.warning("No policies match filters")
            return

        # Create DataFrame
        data = []
        for policy in filtered_policies:
            data.append({
                "Policy Name": policy.policy_name,
                "Table": policy.table_name,
                "Type": f"🔒 {policy.policy_type}",
                "Database": policy.database_name or "—",
                "Schema": policy.schema_name or "—",
                "Status": "✅ Enabled" if policy.is_enabled else "❌ Disabled",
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


class RLSAssignmentTable(BaseTable):
    """Table for displaying RLS assignments"""

    def __init__(
        self,
        assignments: List[RLSAssignmentDTO],
        key_prefix: str = "rls_assignment_table",
    ):
        super().__init__(key_prefix)
        self.assignments = assignments

    def _render_table(self) -> None:
        """Render assignment table"""
        if not self.assignments:
            st.info("No RLS assignments yet")
            return

        col1, col2, col3 = st.columns([2, 2, 1])

        with col1:
            policy_filter = st.text_input(
                "Filter by policy",
                placeholder="Search policy name...",
                key=self._get_key("policy"),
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

        # Filter assignments
        filtered = [
            a
            for a in self.assignments
            if (not policy_filter or policy_filter.lower() in a.policy_name.lower())
            and (not grantee_filter or grantee_filter.lower() in a.grantee_name.lower())
            and a.grantee_type in type_filter
        ]

        if not filtered:
            st.warning("No assignments match filters")
            return

        # Create DataFrame
        data = []
        for assignment in filtered:
            data.append({
                "Policy": assignment.policy_name,
                "Grantee": assignment.grantee_name,
                "Type": assignment.grantee_type,
                "Reason": assignment.assignment_reason or "—",
                "Status": "🚨 Exception" if assignment.is_exception else "✅ Standard",
                "Approved By": assignment.approved_by or "—",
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
