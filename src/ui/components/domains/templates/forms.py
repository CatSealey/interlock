"""Templates form components (SOLID-compliant refactor)

Architecture:
- Renderers: Render form fields (SRP)
- Components: Orchestrate renderers + validation (DIP)

Benefits:
- ✓ Single responsibility: form rendering separate from validation
- ✓ Dependency injection: renderers are injectable
- ✓ Testable: can mock renderers without Streamlit
"""

from typing import Optional, Dict, Any
import streamlit as st
from src.ui.components.core.base import BaseComponent
from src.ui.components.domains.templates.renderers import (
    FormRenderer,
    TemplateFormRenderer,
    ComplianceDocumentExportFormRenderer,
)


class TemplateForm(BaseComponent):
    """Form for creating/editing governance templates - dependency injection pattern."""

    def __init__(
        self,
        key_prefix: str = "template",
        renderer: Optional[FormRenderer] = None,
    ):
        super().__init__(key_prefix)
        self.renderer = renderer or TemplateFormRenderer()

    def render(self) -> Optional[Dict[str, Any]]:
        """Render complete form."""
        with st.form(f"{self.key_prefix}_form"):
            form_data = self.renderer.render_form(
                template_name_key=self._get_key("name"),
                template_type_key=self._get_key("type"),
                category_key=self._get_key("category"),
                sectors_key=self._get_key("sectors"),
                frameworks_key=self._get_key("frameworks"),
                description_key=self._get_key("description"),
                content_key=self._get_key("content"),
            )

            col1, col2 = st.columns(2)
            with col1:
                submitted = st.form_submit_button("✅ Create Template", use_container_width=True)
            with col2:
                st.form_submit_button("❌ Cancel", use_container_width=True)

            if submitted and form_data:
                if form_data["template_name"] and form_data["content"]:
                    return {
                        "template_id": "",  # Will be generated
                        "template_name": form_data["template_name"],
                        "template_type": form_data["template_type"],
                        "category": form_data["category"],
                        "content": form_data["content"],
                        "description": form_data["description"] if form_data["description"] else None,
                        "sectors": form_data["sectors"],
                        "frameworks": form_data["frameworks"],
                    }

        return None


class ComplianceDocumentExportForm(BaseComponent):
    """Form for exporting compliance documents - dependency injection pattern."""

    def __init__(
        self,
        key_prefix: str = "doc_export",
        renderer: Optional[FormRenderer] = None,
    ):
        super().__init__(key_prefix)
        self.renderer = renderer or ComplianceDocumentExportFormRenderer()

    def render(self) -> Optional[Dict[str, Any]]:
        """Render complete form."""
        with st.form(f"{self.key_prefix}_form"):
            form_data = self.renderer.render_form(
                template_id_key=self._get_key("template_id"),
                document_type_key=self._get_key("format"),
                sector_key=self._get_key("sector"),
                framework_key=self._get_key("framework"),
            )

            col1, col2 = st.columns(2)
            with col1:
                submitted = st.form_submit_button("📥 Generate & Export", use_container_width=True)
            with col2:
                st.form_submit_button("❌ Cancel", use_container_width=True)

            if submitted and form_data:
                if form_data["template_id"] and form_data["document_type"]:
                    return {
                        "template_id": form_data["template_id"],
                        "document_type": form_data["document_type"],
                        "sector": form_data["sector"],
                        "framework": form_data["framework"],
                    }

        return None
