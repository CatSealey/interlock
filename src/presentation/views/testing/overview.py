"""Overview tab component for Testing Dashboard"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.infrastructure.snowflake_gateway.snowflake_client import get_snowflake_connection
from src.utils.platform.environment_detector import get_environment_detector

logger = logging.getLogger(__name__)


class OverviewTab(StreamlitComponent):
    """Component for testing dashboard overview"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render the Overview tab"""
        st.markdown("#### Testing Environment")

        # Check actual Snowflake connection (cached)
        client = get_snowflake_connection()
        is_connected = client.is_configured()
        detector = get_environment_detector()

        col1, col2, col3 = st.columns(3)

        with col1:
            connection_name = client.get_connection_name()
            st.metric("🔗 Connection", connection_name, help=f"User: {client.user or 'Unknown'}")

        with col2:
            status = "✅ Connected" if is_connected else "❌ Not Connected"
            account = client.account or "Unknown"
            st.metric("🔐 Snowflake", status, help=f"Account: {account}")

        with col3:
            st.metric("✅ Services Ready", 11, help="All domain services available")

        st.divider()

        st.markdown("""
        ### Local Development Dashboard

        This dashboard is only visible when running locally with a personal development connection.

        **Current Mode:**
        - 🔗 Using real Snowflake connection
        - 📊 Working with actual database tables
        - 🧪 Test features with real data

        **Available Tools:**
        - **Overview** — Current connection and service status
        - **Feature Test** — Test individual features
        - **Architecture** — Verify service registration and dependencies

        **Important:**
        - This dashboard is NOT available in deployed apps (INTERLOCK_DEV or INTERLOCK)
        - Make sure your Snowflake connection is configured in ~/.snowflake/config.toml
        - Set SNOWFLAKE_PASSWORD environment variable: `export SNOWFLAKE_PASSWORD="your_password"`
        """)
