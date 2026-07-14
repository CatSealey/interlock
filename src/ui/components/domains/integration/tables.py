"""Integration management table components (SOLID-compliant refactor)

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
from src.ui.components.domains.integration.transformers import (
    TableDataTransformer,
    IntegrationTransformer,
    IntegrationLogTransformer,
)
from src.ui.components.domains.integration.renderers import (
    TableRenderer,
    DetailRenderer,
    StreamlitTableRenderer,
    IntegrationDetailRenderer,
    IntegrationLogDetailRenderer,
)
from src.domain.contracts.integrations import IntegrationDTO, IntegrationLogDTO


class IntegrationTable(BaseComponent):
    """Display integrations - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "integration_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or IntegrationTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or IntegrationDetailRenderer()

    def _get_filtered_integrations(
        self,
        integrations: List[IntegrationDTO],
        search: str = "",
        type_filter: Optional[List[str]] = None,
        status_filter: Optional[List[str]] = None,
    ) -> List[IntegrationDTO]:
        """Filter integrations based on criteria."""
        result = integrations

        if search:
            result = [i for i in result if search.lower() in i.integration_name.lower()]

        if type_filter:
            result = [i for i in result if i.integration_type in type_filter]

        if status_filter:
            result = [i for i in result if i.status in status_filter]

        return result

    def render(self, integrations: Optional[List[IntegrationDTO]] = None) -> None:
        """Render table of integrations."""
        if not integrations:
            st.info("No integrations defined yet")
            return

        st.subheader("Integrations")

        col1, col2, col3 = st.columns(3)

        with col1:
            search_name = st.text_input(
                "🔍 Search by name",
                placeholder="Filter integrations...",
                key=self._get_key("search"),
            )

        with col2:
            type_filter = st.multiselect(
                "Filter by type",
                options=list(set(i.integration_type for i in integrations)),
                key=self._get_key("type_filter"),
            )

        with col3:
            status_filter = st.multiselect(
                "Filter by status",
                options=list(set(i.status for i in integrations)),
                key=self._get_key("status_filter"),
            )

        # Filter and transform
        filtered_integrations = self._get_filtered_integrations(
            integrations, search_name, type_filter, status_filter
        )

        if not filtered_integrations:
            st.info("No integrations match the current filters")
            return

        table_data = self.transformer.transform(filtered_integrations)
        self.table_renderer.render_table(table_data)

        # Display count
        st.caption(f"Showing {len(filtered_integrations)} of {len(integrations)} integrations")

    def render_detailed(self, integration: IntegrationDTO) -> None:
        """Render detailed view of integration."""
        self.detail_renderer.render_detail(integration)


class IntegrationLogTable(BaseComponent):
    """Display integration logs - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "integration_log_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or IntegrationLogTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or IntegrationLogDetailRenderer()

    def _get_filtered_logs(
        self,
        logs: List[IntegrationLogDTO],
        integration_filter: Optional[List[str]] = None,
        action_filter: Optional[List[str]] = None,
        status_filter: Optional[List[str]] = None,
    ) -> List[IntegrationLogDTO]:
        """Filter logs based on criteria."""
        result = logs

        if integration_filter:
            result = [l for l in result if l.integration_name in integration_filter]

        if action_filter:
            result = [l for l in result if l.action in action_filter]

        if status_filter:
            result = [l for l in result if l.status in status_filter]

        return result

    def render(self, logs: Optional[List[IntegrationLogDTO]] = None) -> None:
        """Render table of logs."""
        if not logs:
            st.info("No activity logs available")
            return

        st.subheader("Activity Log")

        col1, col2, col3 = st.columns(3)

        with col1:
            integration_filter = st.multiselect(
                "Filter by integration",
                options=list(set(l.integration_name for l in logs)),
                key=self._get_key("integration_filter"),
            )

        with col2:
            action_filter = st.multiselect(
                "Filter by action",
                options=list(set(l.action for l in logs)),
                key=self._get_key("action_filter"),
            )

        with col3:
            status_filter = st.multiselect(
                "Filter by status",
                options=list(set(l.status for l in logs)),
                key=self._get_key("status_filter"),
            )

        # Filter and transform
        filtered_logs = self._get_filtered_logs(
            logs,
            integration_filter,
            action_filter,
            status_filter,
        )

        if not filtered_logs:
            st.info("No activity logs match the current filters")
            return

        table_data = self.transformer.transform(filtered_logs)
        self.table_renderer.render_table(table_data)

        # Display count
        st.caption(f"Showing {len(filtered_logs)} of {len(logs)} log entries")

    def render_detailed(self, log: IntegrationLogDTO) -> None:
        """Render detailed view of log entry."""
        self.detail_renderer.render_detail(log)
