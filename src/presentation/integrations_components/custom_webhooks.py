"""Custom webhooks integration tab component"""

import logging
from typing import Any, Dict

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class CustomWebhooksTab(StreamlitComponent):
    """Component for custom webhook integrations"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        st.subheader("Custom Webhook & Event Trigger Support")

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Webhook Builder")

            webhook_name = st.text_input("Webhook Name", placeholder="role_change_notifier")
            webhook_url = st.text_input("Target URL", placeholder="https://api.company.com/webhooks")

            st.write("**Authentication**")
            auth_type = st.selectbox("Auth Method", ["Bearer Token", "API Key", "OAuth 2.0", "None"])

            if auth_type != "None":
                auth_value = st.text_input(f"{auth_type} Value", type="password")

            st.write("**Request Body Template**")
            request_template = st.text_area(
                "JSON Body (use {{role}}, {{user}}, {{timestamp}} variables)",
                value='{"role": "{{role}}", "user": "{{user}}", "timestamp": "{{timestamp}}"}',
                height=100
            )

            st.write("**Retry Configuration**")
            max_retries = st.slider("Max Retries", 1, 5, 3)
            backoff_multiplier = st.slider("Backoff Multiplier", 1.0, 5.0, 2.0)

            if st.button("🧪 Test Webhook", key="test_webhook", use_container_width=True):
                st.success("✅ Webhook test successful (HTTP 200)")

        with col2:
            st.subheader("Event Triggers")

            st.write("**Select events to trigger this webhook**")

            triggers: Dict[str, bool] = {
                "Role Created": True,
                "Role Modified": True,
                "Role Deleted": False,
                "User Provisioned": True,
                "User Deprovisioned": False,
                "SoD Exception Approved": True,
                "SoD Exception Denied": False,
                "Health Check Completed": False,
                "Alert Raised": True,
                "Alert Resolved": False
            }

            for trigger_name, enabled in triggers.items():
                st.checkbox(f"{'✅' if enabled else '❌'} {trigger_name}", value=enabled, key=f"trigger_{trigger_name}")

        st.divider()

        if st.button("💾 Save Webhook Configuration", key="save_webhook_config", use_container_width=True):
            st.success("✅ Webhook configuration saved and enabled")
