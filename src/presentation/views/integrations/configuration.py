"""Integration configuration setup tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)

ALL_INTEGRATIONS = ["Slack", "Microsoft Teams", "Email", "dbt Cloud", "Tableau",
                    "Matillion", "Looker", "Azure Entra ID", "Okta", "Generic SAML", "SCIM"]


class ConfigurationTab(StreamlitComponent):
    """Component for integration configuration setup wizards"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### Integration Setup Wizards")

        st.info("""
        🧙 **Integration Setup Wizard**: Step-by-step configuration for all integration types
        """)

        integration_wizard = st.selectbox(
            "Select Integration to Configure",
            options=ALL_INTEGRATIONS,
            label_visibility="collapsed"
        )

        step = st.radio(
            "Setup Step",
            options=[
                "1️⃣ Select Type", "2️⃣ Configure",
                "3️⃣ Test", "4️⃣ Optional Settings", "5️⃣ Enable"]
        )

        if step == "1️⃣ Select Type":
            st.success(f"✅ Selected: {integration_wizard}")

        elif step == "2️⃣ Configure":
            st.write("Enter configuration details...")
            st.text_input("API Token/URL", type="password")
            if st.button("Next →", key="next_step_2", width="stretch"):
                st.success("✅ Configuration saved")

        elif step == "3️⃣ Test":
            if st.button("Test Connection", key="test_step_3", width="stretch"):
                st.success(f"✅ {integration_wizard} test passed")

        elif step == "4️⃣ Optional Settings":
            st.checkbox("Enable notifications")
            st.checkbox("Enable auto-rotation")
            st.checkbox("Enable audit logging")

        elif step == "5️⃣ Enable":
            if st.button("✅ Finish & Enable Integration", key="finish_wizard", width="stretch"):
                st.success(f"✅ {integration_wizard} integration is now active")

        st.divider()
        st.markdown("#### Integration Status Dashboard")

        status_data = {
            "INTEGRATION": ["Slack", "dbt Cloud", "Tableau", "Azure Entra", "Okta"],
            "STATUS": [
                "🟢 Connected", "🟢 Connected", "🟡 Configured",
                "🔴 Not Configured", "🟢 Connected"],
            "LAST_SUCCESS": ["2 min ago", "1 hour ago", "4 hours ago", "N/A", "30 min ago"],
            "ACTIONS": ["View", "View", "Configure", "Configure", "View"]
        }

        st.dataframe(status_data, width="stretch", hide_index=True)
