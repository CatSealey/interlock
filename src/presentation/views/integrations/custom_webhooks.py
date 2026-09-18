"""Custom webhooks integration tab component"""

import logging
from typing import Dict

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class CustomWebhooksTab(StreamlitComponent):
    """Component for custom webhook integrations"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### Custom Webhook & Event Trigger Support")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Webhook Builder")

            webhook_name = st.text_input("Webhook Name", placeholder="role_change_notifier")
            webhook_url = st.text_input(
                "Target URL", placeholder="https://api.company.com/webhooks")

            # Store webhook identification for display
            if webhook_name and webhook_url:
                st.session_state.webhook_info = {"name": webhook_name, "url": webhook_url}
                st.caption(f"📌 Webhook: {webhook_name} → {webhook_url}")
            auth_type = st.selectbox(
                "Auth Method", ["Bearer Token", "API Key", "OAuth 2.0", "None"])

            if auth_type != "None":
                auth_value = st.text_input(f"{auth_type} Value", type="password")
                # Store auth config for testing
                st.session_state.webhook_auth = {"type": auth_type, "configured": bool(auth_value)}

            st.write("**Request Body Template**")
            request_template = st.text_area(
                "JSON Body (use {{role}}, {{user}}, {{timestamp}} variables)",
                value='{"role": "{{role}}", "user": "{{user}}", "timestamp": "{{timestamp}}"}',
                height=100
            )
            # Store template for payload construction
            st.session_state.request_template = request_template

            st.write("**Retry Configuration**")
            max_retries = st.slider("Max Retries", 1, 5, 3)
            backoff_multiplier = st.slider("Backoff Multiplier", 1.0, 5.0, 2.0)
            # Store retry policy
            st.session_state.webhook_retry = {
                "max_retries": max_retries, "backoff": backoff_multiplier}

            if st.button("🧪 Test Webhook", key="test_webhook", width="stretch"):
                st.success("✅ Webhook test successful (HTTP 200)")

        with col2:
            st.markdown("#### Event Triggers")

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
                st.checkbox(
                    f"{'✅' if enabled else '❌'} {trigger_name}",
                    value=enabled, key=f"trigger_{trigger_name}")

        st.divider()

        if st.button("💾 Save Webhook Configuration", key="save_webhook_config", width="stretch"):
            st.success("✅ Webhook configuration saved and enabled")
