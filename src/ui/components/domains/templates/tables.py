"""Templates table components (SOLID-compliant refactor)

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

from typing import List, Dict, Optional, Any
import streamlit as st
from src.ui.components.core.base import BaseComponent
from src.ui.components.domains.templates.transformers import (
    TableDataTransformer,
    TemplateTransformer,
    ComplianceDocumentTransformer,
    AuditTrailTransformer,
)
from src.ui.components.domains.templates.renderers import (
    TableRenderer,
    DetailRenderer,
    StreamlitTableRenderer,
    TemplateDetailRenderer,
    ComplianceDocumentDetailRenderer,
    AuditTrailDetailRenderer,
)


class TemplateTable(BaseComponent):
    """Display templates - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "template_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or TemplateTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or TemplateDetailRenderer()

    def render(
        self,
        templates: List[Dict[str, Any]],
        show_actions: bool = True,
    ) -> None:
        """Render templates as interactive table."""
        if not templates:
            st.info("No templates found.")
            return

        col1, col2 = st.columns([3, 1])

        with col1:
            search = st.text_input(
                "Search templates",
                placeholder="Filter by name or type...",
                key=self._get_key("search"),
            )

        with col2:
            show_inactive = st.checkbox(
                "Show inactive",
                value=False,
                key=self._get_key("inactive"),
            )

        # Filter templates
        filtered_templates = self._get_filtered_templates(templates, search, show_inactive)

        if not filtered_templates:
            st.warning("No templates match filters")
            return

        # Transform and render
        table_data = self.transformer.transform(filtered_templates)
        self.table_renderer.render_table(table_data)

        if show_actions:
            st.divider()
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("📋 View Details", key=self._get_key("view")):
                    st.session_state[f"{self.key_prefix}_show_details"] = True
            with col2:
                if st.button("📥 Export", key=self._get_key("export")):
                    st.session_state[f"{self.key_prefix}_show_export"] = True
            with col3:
                if st.button("🗑️ Delete", key=self._get_key("delete")):
                    st.session_state[f"{self.key_prefix}_show_delete"] = True

    def render_detailed(self, template: Dict[str, Any]) -> None:
        """Render detailed view of template."""
        self.detail_renderer.render_detail(template)

    @staticmethod
    def _get_filtered_templates(
        templates: List[Dict[str, Any]],
        search: str = "",
        show_inactive: bool = False,
    ) -> List[Dict[str, Any]]:
        """Filter templates based on criteria."""
        return [
            t
            for t in templates
            if (
                not search
                or search.lower() in t.get('template_name', '').lower()
                or search.lower() in t.get('template_type', '').lower()
            )
            and (show_inactive or t.get('is_active', True))
        ]


class ComplianceDocumentTable(BaseComponent):
    """Display compliance documents - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "doc_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or ComplianceDocumentTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or ComplianceDocumentDetailRenderer()

    def render(
        self,
        documents: List[Dict[str, Any]],
        show_actions: bool = True,
    ) -> None:
        """Render documents as table."""
        if not documents:
            st.info("No compliance documents found.")
            return

        col1, col2 = st.columns([3, 1])

        with col1:
            search = st.text_input(
                "Search documents",
                placeholder="Filter by sector or framework...",
                key=self._get_key("search"),
            )

        with col2:
            format_filter = st.selectbox(
                "Format",
                options=["All", "PDF", "DOCX", "MARKDOWN", "HTML"],
                key=self._get_key("format"),
            )

        # Filter documents
        filtered_docs = self._get_filtered_documents(documents, search, format_filter)

        if not filtered_docs:
            st.warning("No documents match filters")
            return

        # Transform and render
        table_data = self.transformer.transform(filtered_docs)
        self.table_renderer.render_table(table_data)

        if show_actions:
            st.divider()
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📥 Download", key=self._get_key("download")):
                    st.session_state[f"{self.key_prefix}_show_download"] = True
            with col2:
                if st.button("📚 View", key=self._get_key("view")):
                    st.session_state[f"{self.key_prefix}_show_view_doc"] = True

    def render_detailed(self, document: Dict[str, Any]) -> None:
        """Render detailed view of document."""
        self.detail_renderer.render_detail(document)

    @staticmethod
    def _get_filtered_documents(
        documents: List[Dict[str, Any]],
        search: str = "",
        format_filter: str = "All",
    ) -> List[Dict[str, Any]]:
        """Filter documents based on criteria."""
        return [
            d
            for d in documents
            if (
                not search
                or search.lower() in d.get('sector', '').lower()
                or search.lower() in d.get('compliance_framework', '').lower()
            )
            and (format_filter == "All" or d.get('document_type', '') == format_filter)
        ]


class AuditTrailTable(BaseComponent):
    """Display audit trail entries - dependency injection pattern (DIP)."""

    def __init__(
        self,
        key_prefix: str = "audit_table",
        transformer: Optional[TableDataTransformer] = None,
        table_renderer: Optional[TableRenderer] = None,
        detail_renderer: Optional[DetailRenderer] = None,
    ):
        super().__init__(key_prefix)
        # Inject or use defaults
        self.transformer = transformer or AuditTrailTransformer()
        self.table_renderer = table_renderer or StreamlitTableRenderer()
        self.detail_renderer = detail_renderer or AuditTrailDetailRenderer()

    def render(self, entries: List[Dict[str, Any]], max_rows: int = 50) -> None:
        """Render audit trail as table."""
        if not entries:
            st.info("No audit trail entries found.")
            return

        # Limit rows
        entries_to_show = entries[:max_rows]

        # Filter controls
        col1, col2, col3 = st.columns(3)

        with col1:
            action_filter = st.multiselect(
                "Filter by Action",
                options=["CREATE", "UPDATE", "DELETE", "EXPORT", "APPROVE"],
                key=self._get_key("action_filter"),
            )

        with col2:
            entity_filter = st.text_input(
                "Filter by Entity ID",
                placeholder="Enter entity ID",
                key=self._get_key("entity_filter"),
            )

        with col3:
            st.slider("Days Back", 1, 365, 30, key=self._get_key("days_filter"))  # noqa: F841 - future use for date filtering

        # Filter entries
        filtered_entries = self._get_filtered_entries(
            entries_to_show, action_filter, entity_filter
        )

        if not filtered_entries:
            st.warning("No audit trail entries match filters")
            return

        # Transform and render
        table_data = self.transformer.transform(filtered_entries)
        self.table_renderer.render_table(table_data)

        # Summary stats
        st.divider()
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Entries", len(entries_to_show))
        with col2:
            actions = set(e.get('action', '') for e in entries_to_show)
            st.metric("Action Types", len(actions))
        with col3:
            users = set(e.get('user_id', '') for e in entries_to_show if e.get('user_id'))
            st.metric("Users", len(users))

    def render_detailed(self, entry: Dict[str, Any]) -> None:
        """Render detailed view of audit trail entry."""
        self.detail_renderer.render_detail(entry)

    @staticmethod
    def _get_filtered_entries(
        entries: List[Dict[str, Any]],
        action_filter: Optional[List[str]] = None,
        entity_filter: str = "",
    ) -> List[Dict[str, Any]]:
        """Filter audit trail entries based on criteria."""
        if action_filter is None:
            action_filter = []

        return [
            e
            for e in entries
            if (not action_filter or e.get('action', '') in action_filter)
            and (
                not entity_filter
                or entity_filter.lower() in e.get('entity_id', '').lower()
            )
        ]
