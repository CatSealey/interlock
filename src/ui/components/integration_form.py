"""Integration management form components"""

from typing import Optional
import streamlit as st
from src.ui.components.base import BaseForm
from src.domain.contracts.integrations import IntegrationDTO
from src.domain.integrations.models import IntegrationType, IntegrationStatus


class IntegrationForm(BaseForm):
    """Form for creating new integrations"""

    def __init__(self, key_prefix: str = "integration_creator"):
        super().__init__(key_prefix)

    def _render_fields(self) -> Optional[IntegrationDTO]:
        """Render form fields for integration creation"""
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Integration Details")

            integration_name = st.text_input(
                "Integration Name",
                placeholder="my-snowflake-api",
                help="Unique identifier for the integration",
                key=self._get_key("name"),
            )

            integration_type = st.selectbox(
                "Integration Type",
                options=[e.value for e in IntegrationType],
                help="Category of integration",
                key=self._get_key("type"),
            )

            endpoint_url = st.text_input(
                "Endpoint URL",
                placeholder="https://api.example.com/v1",
                help="URL where the integration is hosted",
                key=self._get_key("url"),
            )

            authentication_method = st.selectbox(
                "Authentication Method",
                options=["API_KEY", "OAUTH2", "SERVICE_ACCOUNT", "BASIC_AUTH"],
                help="How to authenticate with the integration",
                key=self._get_key("auth_method"),
            )

        with col2:
            st.subheader("Configuration")

            description = st.text_area(
                "Description",
                placeholder="Purpose and details of this integration",
                height=100,
                key=self._get_key("description"),
            )

            status = st.selectbox(
                "Status",
                options=[e.value for e in IntegrationStatus],
                help="Current status of the integration",
                key=self._get_key("status"),
            )

        if st.form_submit_button("✅ Create Integration", use_container_width=True):
            return IntegrationDTO(
                integration_name=integration_name,
                integration_type=integration_type,
                endpoint_url=endpoint_url,
                description=description if description else None,
                authentication_method=authentication_method,
                status=status,
            )

        return None

    def render(self) -> Optional[IntegrationDTO]:
        """Render complete form"""
        return self.render_form(f"{self.key_prefix}_form")
