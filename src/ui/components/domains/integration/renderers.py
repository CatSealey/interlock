"""Integration rendering layer - abstractions for different render strategies (OCP + DIP)."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Union
import streamlit as st
from src.domain.contracts.integrations import IntegrationDTO, IntegrationLogDTO


class TableRenderer(ABC):
    """Abstract renderer for tables."""

    @abstractmethod
    def render_table(self, data: List[Dict[str, str]]) -> None:
        """Render table with data."""
        pass


class StreamlitTableRenderer(TableRenderer):
    """Render tables using Streamlit."""

    def __init__(self, use_container_width: bool = True) -> None:
        self.use_container_width = use_container_width

    def render_table(self, data: List[Dict[str, str]]) -> None:
        """Render table using st.dataframe."""
        st.dataframe(
            data=data,
            width='stretch' if self.use_container_width else 'content',
            hide_index=True,
        )


class DetailRenderer(ABC):
    """Abstract renderer for detail views."""

    @abstractmethod
    def render_detail(self, item: Union[IntegrationDTO, IntegrationLogDTO]) -> None:
        """Render detail view for an item."""
        pass


class IntegrationDetailRenderer(DetailRenderer):
    """Render integration detail views."""

    def render_detail(self, integration: IntegrationDTO) -> None:
        """Render integration details."""
        st.subheader(f"🔌 {integration.integration_name}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Type", integration.integration_type)
        with col2:
            st.metric("Status", integration.status)
        with col3:
            st.metric("Health", integration.health_status)

        st.markdown(f"**Endpoint:** {integration.endpoint_url}")
        st.markdown(f"**Authentication:** {integration.authentication_method}")

        if integration.description:
            st.markdown(f"**Description:** {integration.description}")


class IntegrationLogDetailRenderer(DetailRenderer):
    """Render integration log detail views."""

    def render_detail(self, log: IntegrationLogDTO) -> None:
        """Render log entry details."""
        st.subheader(f"📋 {log.integration_name} - {log.action}")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Status", log.status)
        with col2:
            st.metric("Integration", log.integration_name)

        if log.details:
            st.markdown(f"**Details:** {log.details}")

        if log.error_message:
            st.error(f"**Error:** {log.error_message}")


class FormRenderer(ABC):
    """Abstract renderer for forms."""

    @abstractmethod
    def render_form(self, **kwargs) -> Dict[str, Union[str, None]]:
        """Render form and return submitted data."""
        pass


class IntegrationFormRenderer(FormRenderer):
    """Render integration creation form."""

    def render_form(self, **kwargs) -> Dict[str, Any]:
        """Render integration form fields."""
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Integration Details")

            integration_name = st.text_input(
                "Integration Name",
                placeholder="my-snowflake-api",
                help="Unique identifier for the integration",
                key=kwargs.get("name_key", "integration_name"),
            )

            integration_type = st.selectbox(
                "Integration Type",
                options=["REST_API", "DATABASE", "MESSAGE_QUEUE", "WEBHOOK", "CUSTOM"],
                help="Category of integration",
                key=kwargs.get("type_key", "integration_type"),
            )

            endpoint_url = st.text_input(
                "Endpoint URL",
                placeholder="https://api.example.com/v1",
                help="URL where the integration is hosted",
                key=kwargs.get("url_key", "endpoint_url"),
            )

            authentication_method = st.selectbox(
                "Authentication Method",
                options=["API_KEY", "OAUTH2", "SERVICE_ACCOUNT", "BASIC_AUTH", "NONE"],
                help="How to authenticate with the integration",
                key=kwargs.get("auth_key", "auth_method"),
            )

        with col2:
            st.subheader("Configuration")

            description = st.text_area(
                "Description",
                placeholder="Purpose and details of this integration",
                height=100,
                key=kwargs.get("description_key", "description"),
            )

            status = st.selectbox(
                "Status",
                options=["ACTIVE", "INACTIVE", "MAINTENANCE", "DEPRECATED"],
                help="Current status of the integration",
                key=kwargs.get("status_key", "status"),
            )

        return {
            "integration_name": integration_name,
            "integration_type": integration_type,
            "endpoint_url": endpoint_url,
            "authentication_method": authentication_method,
            "description": description,
            "status": status,
        }
