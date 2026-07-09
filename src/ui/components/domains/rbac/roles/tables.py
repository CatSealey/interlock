"""RBAC roles table components (SOLID-compliant refactor)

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
from src.ui.components.domains.rbac.roles.transformers import (
    TableDataTransformer,
    RoleTransformer,
    RoleBindingTransformer,
)
from src.ui.components.domains.rbac.roles.renderers import (
    TableRenderer,
    DetailRenderer,
    StreamlitTableRenderer,
    RoleDetailRenderer,
    RoleBindingDetailRenderer,
)
from src.domain.contracts.rbac import RoleDefinitionDTO, RoleBindingDTO


class RoleTable(BaseComponent):
    """Display RBAC roles - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "role_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or RoleTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or RoleDetailRenderer()

    def _get_filtered_roles(
        self,
        roles: List[RoleDefinitionDTO],
        search: str = "",
        scope_filter: Optional[List[str]] = None,
        show_disabled: bool = False,
    ) -> List[RoleDefinitionDTO]:
        """Filter roles based on criteria."""
        if scope_filter is None:
            scope_filter = ["ACCOUNT", "DATABASE", "SCHEMA"]

        return [
            r
            for r in roles
            if (not search or search.lower() in r.role_name.lower())
            and r.role_scope in scope_filter
            and (show_disabled or r.is_enabled)
        ]

    def render(self, roles: Optional[List[RoleDefinitionDTO]] = None) -> None:
        """Render table of RBAC roles."""
        if not roles:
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

        # Filter and transform
        filtered_roles = self._get_filtered_roles(roles, search, scope_filter, show_disabled)

        if not filtered_roles:
            st.warning("No roles match filters")
            return

        table_data = self.transformer.transform(filtered_roles)
        self.table_renderer.render_table(table_data)

    def render_detailed(self, role: RoleDefinitionDTO) -> None:
        """Render detailed view of role."""
        self.detail_renderer.render_detail(role)


class RoleBindingTable(BaseComponent):
    """Display RBAC role bindings - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "role_binding_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or RoleBindingTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or RoleBindingDetailRenderer()

    def _get_filtered_bindings(
        self,
        bindings: List[RoleBindingDTO],
        role_filter: str = "",
        grantee_filter: str = "",
        type_filter: Optional[List[str]] = None,
    ) -> List[RoleBindingDTO]:
        """Filter bindings based on criteria."""
        if type_filter is None:
            type_filter = ["USER", "ROLE"]

        return [
            b
            for b in bindings
            if (not role_filter or role_filter.lower() in b.role_name.lower())
            and (not grantee_filter or grantee_filter.lower() in b.grantee_name.lower())
            and b.grantee_type in type_filter
        ]

    def render(self, bindings: Optional[List[RoleBindingDTO]] = None) -> None:
        """Render table of role bindings."""
        if not bindings:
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

        # Filter and transform
        filtered_bindings = self._get_filtered_bindings(
            bindings, role_filter, grantee_filter, type_filter
        )

        if not filtered_bindings:
            st.warning("No bindings match filters")
            return

        table_data = self.transformer.transform(filtered_bindings)
        self.table_renderer.render_table(table_data)

    def render_detailed(self, binding: RoleBindingDTO) -> None:
        """Render detailed view of role binding."""
        self.detail_renderer.render_detail(binding)
