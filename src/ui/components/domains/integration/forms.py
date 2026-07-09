"""Integration management form components (SOLID-compliant refactor)

Architecture:
- Renderers: Render form fields (SRP)
- Components: Orchestrate renderers + validation (DIP)

Benefits:
- ✓ Single responsibility: form rendering separate from validation
- ✓ Dependency injection: renderers are injectable
- ✓ Testable: can mock renderers without Streamlit
"""

from typing import Any, Optional
import streamlit as st
from src.ui.components.core.base import BaseComponent
from src.ui.components.domains.integration.renderers import (
    FormRenderer,
    IntegrationFormRenderer,
)
from src.domain.contracts.integrations import IntegrationDTO


class IntegrationForm(BaseComponent):
    """Form for creating integrations - dependency injection pattern."""

    def __init__(
        self,
        key_prefix: str = "integration_form",
        renderer: Optional[FormRenderer] = None,
    ):
        super().__init__(key_prefix)
        self.renderer = renderer or IntegrationFormRenderer()

    def render(self) -> Optional[IntegrationDTO]:
        """Render complete form."""
        with st.form(f"{self.key_prefix}_form"):
            form_data = self.renderer.render_form(
                name_key=self._get_key("name"),
                type_key=self._get_key("type"),
                url_key=self._get_key("url"),
                auth_key=self._get_key("auth_method"),
                description_key=self._get_key("description"),
                status_key=self._get_key("status"),
            )

            col1, col2 = st.columns(2)
            with col1:
                submitted = st.form_submit_button("✅ Create Integration", use_container_width=True)
            with col2:
                st.form_submit_button("❌ Cancel", use_container_width=True)

            if submitted and form_data:
                # Defensive validation: ensure required fields are present and non-empty
                if (form_data.get("integration_name") and
                    form_data.get("integration_type") and
                    form_data.get("endpoint_url") and
                    form_data.get("authentication_method") and
                    form_data.get("status")):
                    return IntegrationDTO(
                        integration_name=str(form_data["integration_name"]),
                        integration_type=str(form_data["integration_type"]),
                        endpoint_url=str(form_data["endpoint_url"]),
                        description=str(form_data["description"]) if form_data.get("description") else None,
                        authentication_method=str(form_data["authentication_method"]),
                        status=str(form_data["status"]),
                    )
                else:
                    st.error("Please fill in all required fields")

        return None
