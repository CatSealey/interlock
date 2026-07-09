"""RLS policy and assignment table components (SOLID-compliant refactor)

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
from src.ui.components.domains.rbac.rls.transformers import (
    TableDataTransformer,
    RLSPolicyTransformer,
    RLSAssignmentTransformer,
)
from src.ui.components.domains.rbac.rls.renderers import (
    TableRenderer,
    DetailRenderer,
    StreamlitTableRenderer,
    RLSPolicyDetailRenderer,
    RLSAssignmentDetailRenderer,
)
from src.domain.contracts.rls import RLSPolicyDTO, RLSAssignmentDTO


class RLSPolicyTable(BaseComponent):
    """Display RLS policies - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "rls_policy_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or RLSPolicyTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or RLSPolicyDetailRenderer()

    def _get_filtered_policies(
        self,
        policies: List[RLSPolicyDTO],
        search: str = "",
        type_filter: Optional[List[str]] = None,
        show_disabled: bool = False,
    ) -> List[RLSPolicyDTO]:
        """Filter policies based on criteria."""
        if type_filter is None:
            type_filter = ["MASKING", "ROW_ACCESS"]

        return [
            p
            for p in policies
            if (not search or search.lower() in p.policy_name.lower())
            and p.policy_type in type_filter
            and (show_disabled or p.is_enabled)
        ]

    def render(self, policies: Optional[List[RLSPolicyDTO]] = None) -> None:
        """Render table of RLS policies."""
        if not policies:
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

        # Filter and transform
        filtered_policies = self._get_filtered_policies(
            policies, search, type_filter, show_disabled
        )

        if not filtered_policies:
            st.warning("No policies match filters")
            return

        table_data = self.transformer.transform(filtered_policies)
        self.table_renderer.render_table(table_data)

    def render_detailed(self, policy: RLSPolicyDTO) -> None:
        """Render detailed view of RLS policy."""
        self.detail_renderer.render_detail(policy)


class RLSAssignmentTable(BaseComponent):
    """Display RLS assignments - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "rls_assignment_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or RLSAssignmentTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or RLSAssignmentDetailRenderer()

    def _get_filtered_assignments(
        self,
        assignments: List[RLSAssignmentDTO],
        policy_filter: str = "",
        grantee_filter: str = "",
        type_filter: Optional[List[str]] = None,
    ) -> List[RLSAssignmentDTO]:
        """Filter assignments based on criteria."""
        if type_filter is None:
            type_filter = ["USER", "ROLE"]

        return [
            a
            for a in assignments
            if (not policy_filter or policy_filter.lower() in a.policy_name.lower())
            and (not grantee_filter or grantee_filter.lower() in a.grantee_name.lower())
            and a.grantee_type in type_filter
        ]

    def render(self, assignments: Optional[List[RLSAssignmentDTO]] = None) -> None:
        """Render table of RLS assignments."""
        if not assignments:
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

        # Filter and transform
        filtered_assignments = self._get_filtered_assignments(
            assignments, policy_filter, grantee_filter, type_filter
        )

        if not filtered_assignments:
            st.warning("No assignments match filters")
            return

        table_data = self.transformer.transform(filtered_assignments)
        self.table_renderer.render_table(table_data)

    def render_detailed(self, assignment: RLSAssignmentDTO) -> None:
        """Render detailed view of RLS assignment."""
        self.detail_renderer.render_detail(assignment)
