"""SoD constraint and violation table components"""

from typing import List
import streamlit as st
import pandas as pd
from src.ui.components.base import BaseTable
from src.domain.contracts.sod import SoDConstraintDTO, SoDViolationDTO


class SoDConstraintTable(BaseTable):
    """Table for displaying SoD constraints"""

    def __init__(
        self,
        constraints: List[SoDConstraintDTO],
        key_prefix: str = "sod_constraint_table",
    ):
        super().__init__(key_prefix)
        self.constraints = constraints

    def _render_table(self) -> None:
        """Render constraint table with filtering"""
        if not self.constraints:
            st.info("No SoD constraints defined yet")
            return

        col1, col2, col3 = st.columns([2, 2, 1])

        with col1:
            search = st.text_input(
                "Search constraints",
                placeholder="Filter by name...",
                key=self._get_key("search"),
            )

        with col2:
            severity_filter = st.multiselect(
                "Filter by severity",
                options=["LOW", "MEDIUM", "HIGH", "CRITICAL"],
                default=["LOW", "MEDIUM", "HIGH", "CRITICAL"],
                key=self._get_key("severity"),
            )

        with col3:
            show_disabled = st.checkbox(
                "Show disabled",
                value=False,
                key=self._get_key("disabled"),
            )

        # Filter constraints
        filtered = [
            c
            for c in self.constraints
            if (not search or search.lower() in c.constraint_name.lower())
            and c.severity in severity_filter
            and (show_disabled or c.is_enabled)
        ]

        if not filtered:
            st.warning("No constraints match filters")
            return

        # Create DataFrame
        data = []
        severity_colors = {
            "LOW": "🟡",
            "MEDIUM": "🟠",
            "HIGH": "🔴",
            "CRITICAL": "🚨",
        }

        for constraint in filtered:
            severity_emoji = severity_colors.get(constraint.severity, "❓")
            data.append({
                "Constraint Name": constraint.constraint_name,
                "Type": constraint.constraint_type.replace("_", " "),
                "Role/Function A": constraint.role_or_function_a,
                "Role/Function B": constraint.role_or_function_b,
                "Severity": f"{severity_emoji} {constraint.severity}",
                "Status": "✅ Enabled" if constraint.is_enabled else "❌ Disabled",
                "Enforced On": constraint.enforced_on or "—",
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


class SoDViolationTable(BaseTable):
    """Table for displaying SoD violations"""

    def __init__(
        self,
        violations: List[SoDViolationDTO],
        key_prefix: str = "sod_violation_table",
    ):
        super().__init__(key_prefix)
        self.violations = violations

    def _render_table(self) -> None:
        """Render violation table"""
        if not self.violations:
            st.info("No SoD violations reported yet")
            return

        col1, col2, col3 = st.columns([2, 2, 1])

        with col1:
            constraint_filter = st.text_input(
                "Filter by constraint",
                placeholder="Search constraint name...",
                key=self._get_key("constraint"),
            )

        with col2:
            status_filter = st.multiselect(
                "Status",
                options=["Active", "Resolved"],
                default=["Active", "Resolved"],
                key=self._get_key("status"),
            )

        with col3:
            severity_filter = st.multiselect(
                "Severity",
                options=["LOW", "MEDIUM", "HIGH", "CRITICAL"],
                default=["LOW", "MEDIUM", "HIGH", "CRITICAL"],
                key=self._get_key("severity"),
            )

        # Filter violations
        filtered = [
            v
            for v in self.violations
            if (not constraint_filter or constraint_filter.lower() in v.constraint_name.lower())
            and (("Active" in status_filter and not v.is_resolved) or ("Resolved" in status_filter and v.is_resolved))
            and v.severity in severity_filter
        ]

        if not filtered:
            st.warning("No violations match filters")
            return

        # Create DataFrame
        data = []
        severity_colors = {
            "LOW": "🟡",
            "MEDIUM": "🟠",
            "HIGH": "🔴",
            "CRITICAL": "🚨",
        }

        for violation in filtered:
            severity_emoji = severity_colors.get(violation.severity, "❓")
            status = "✅ Resolved" if violation.is_resolved else "⚠️ Active"
            data.append({
                "Constraint": violation.constraint_name,
                "User/Role": violation.user_or_role,
                "Type": violation.violation_type,
                "Roles": f"{violation.role_a} + {violation.role_b}",
                "Severity": f"{severity_emoji} {violation.severity}",
                "Status": status,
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
