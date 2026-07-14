"""SoD constraint and violation table components (SOLID-compliant refactor)

Architecture:
- Transformers: Convert DTOs → display format (SRP)
- Renderers: Render display format → UI (OCP/DIP)
- Components: Orchestrate transformers + renderers (LSP)

Benefits:
- ✓ Single responsibility: each class has one reason to change
- ✓ Open for extension: new renderers don't modify existing code
- ✓ Liskov compliant: all render() methods consistent
- ✓ No interface bloat: interfaces focused on actual needs
- ✓ Testable: can mock renderers without Streamlit
"""

from typing import Optional, Any, List
import streamlit as st
from src.ui.components.core.base import BaseComponent
from src.ui.components.domains.rbac.sod.transformers import (
    TableDataTransformer,
    SoDConstraintTransformer,
    SoDViolationTransformer,
)
from src.ui.components.domains.rbac.sod.renderers import (
    TableRenderer,
    DetailRenderer,
    StreamlitTableRenderer,
    SoDConstraintDetailRenderer,
    SoDViolationDetailRenderer,
)
from src.domain.contracts.sod import SoDConstraintDTO, SoDViolationDTO


class SoDConstraintTable(BaseComponent):
    """Display SoD constraints - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "sod_constraint_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or SoDConstraintTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or SoDConstraintDetailRenderer()

    def _get_filtered_constraints(
        self,
        constraints: List[SoDConstraintDTO],
        search: str = "",
        type_filter: Optional[List[str]] = None,
        severity_filter: Optional[List[str]] = None,
        show_disabled: bool = False,
    ) -> List[SoDConstraintDTO]:
        """Filter constraints based on criteria."""
        if type_filter is None:
            type_filter = ["MUTUAL_EXCLUSION", "BUSINESS_RULE"]
        if severity_filter is None:
            severity_filter = ["CRITICAL", "HIGH", "MEDIUM", "LOW"]

        return [
            c
            for c in constraints
            if (not search or search.lower() in c.constraint_name.lower())
            and c.constraint_type in type_filter
            and c.severity in severity_filter
            and (show_disabled or c.is_enabled)
        ]

    def render(self, constraints: Optional[List[SoDConstraintDTO]] = None) -> None:
        """Render table of SoD constraints."""
        if not constraints:
            st.info("No SoD constraints defined yet")
            return

        col1, col2, col3, col4 = st.columns([2, 2, 2, 1])

        with col1:
            search = st.text_input(
                "Search constraints",
                placeholder="Filter by name...",
                key=self._get_key("search"),
            )

        with col2:
            type_filter = st.multiselect(
                "Filter by type",
                options=["MUTUAL_EXCLUSION", "BUSINESS_RULE"],
                default=["MUTUAL_EXCLUSION", "BUSINESS_RULE"],
                key=self._get_key("type"),
            )

        with col3:
            severity_filter = st.multiselect(
                "Filter by severity",
                options=["CRITICAL", "HIGH", "MEDIUM", "LOW"],
                default=["CRITICAL", "HIGH", "MEDIUM", "LOW"],
                key=self._get_key("severity"),
            )

        with col4:
            show_disabled = st.checkbox(
                "Show disabled",
                value=False,
                key=self._get_key("disabled"),
            )

        # Filter and transform
        filtered_constraints = self._get_filtered_constraints(
            constraints, search, type_filter, severity_filter, show_disabled
        )

        if not filtered_constraints:
            st.warning("No constraints match filters")
            return

        table_data = self.transformer.transform(filtered_constraints)
        self.table_renderer.render_table(table_data)

    def render_detailed(self, constraint: SoDConstraintDTO) -> None:
        """Render detailed view of SoD constraint."""
        self.detail_renderer.render_detail(constraint)


class SoDViolationTable(BaseComponent):
    """Display SoD violations - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "sod_violation_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or SoDViolationTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or SoDViolationDetailRenderer()

    def _get_filtered_violations(
        self,
        violations: List[SoDViolationDTO],
        constraint_filter: str = "",
        user_filter: str = "",
        severity_filter: Optional[List[str]] = None,
        show_resolved: bool = False,
    ) -> List[SoDViolationDTO]:
        """Filter violations based on criteria."""
        if severity_filter is None:
            severity_filter = ["CRITICAL", "HIGH", "MEDIUM", "LOW"]

        return [
            v
            for v in violations
            if (not constraint_filter or constraint_filter.lower() in v.constraint_name.lower())
            and (not user_filter or user_filter.lower() in v.user_or_role.lower())
            and v.severity in severity_filter
            and (show_resolved or not v.is_resolved)
        ]

    def render(self, violations: Optional[List[SoDViolationDTO]] = None) -> None:
        """Render table of SoD violations."""
        if not violations:
            st.info("No SoD violations detected")
            return

        col1, col2, col3, col4 = st.columns([2, 2, 2, 1])

        with col1:
            constraint_filter = st.text_input(
                "Filter by constraint",
                placeholder="Search constraint name...",
                key=self._get_key("constraint"),
            )

        with col2:
            user_filter = st.text_input(
                "Filter by user/role",
                placeholder="Search user or role...",
                key=self._get_key("user"),
            )

        with col3:
            severity_filter = st.multiselect(
                "Filter by severity",
                options=["CRITICAL", "HIGH", "MEDIUM", "LOW"],
                default=["CRITICAL", "HIGH", "MEDIUM", "LOW"],
                key=self._get_key("severity"),
            )

        with col4:
            show_resolved = st.checkbox(
                "Show resolved",
                value=False,
                key=self._get_key("resolved"),
            )

        # Filter and transform
        filtered_violations = self._get_filtered_violations(
            violations, constraint_filter, user_filter, severity_filter, show_resolved
        )

        if not filtered_violations:
            st.warning("No violations match filters")
            return

        table_data = self.transformer.transform(filtered_violations)
        self.table_renderer.render_table(table_data)

    def render_detailed(self, violation: SoDViolationDTO) -> None:
        """Render detailed view of SoD violation."""
        self.detail_renderer.render_detail(violation)
