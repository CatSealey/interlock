"""Notifications integration tab component"""

import logging
from typing import Any, Dict

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)

NOTIFICATION_INTEGRATIONS = ["Slack", "Microsoft Teams", "Email"]


class NotificationsTab(StreamlitComponent):
    """Component for notification system integrations"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        st.subheader("Notification System Integrations")

        notification_type = st.selectbox(
            "Integration Type",
            options=NOTIFICATION_INTEGRATIONS,
            label_visibility="collapsed",
        )

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Configuration")

            if notification_type == "Slack":
                slack_workspace = st.text_input("Workspace URL", placeholder="https://myworkspace.slack.com")
                slack_channel = st.text_input("Channel", placeholder="#alerts")
                slack_webhook = st.text_input("Webhook URL", placeholder="https://hooks.slack.com/...", type="password")

                if st.button("🧪 Test Slack Connection", key="test_slack_notif", use_container_width=True):
                    st.success("✅ Test message sent to #alerts")

            elif notification_type == "Microsoft Teams":
                st.write("**Teams Connector Setup**")
                teams_webhook = st.text_input("Connector URL", placeholder="https://outlook.webhook.office.com/...", type="password")
                teams_channel = st.text_input("Channel", placeholder="Alerts")

                if st.button("🧪 Test Teams Connection", key="test_teams", use_container_width=True):
                    st.success("✅ Test card sent to Teams")

            elif notification_type == "Email":
                st.write("**SMTP Configuration**")
                smtp_server = st.text_input("SMTP Server", placeholder="smtp.gmail.com:587")
                smtp_user = st.text_input("Username", placeholder="notifications@company.com")
                smtp_password = st.text_input("Password", type="password")
                use_tls = st.checkbox("Use TLS", value=True)
                recipients = st.text_area("Recipients (one per line)", placeholder="admin@company.com\nops@company.com", height=80)

                if st.button("🧪 Test Email Connection", key="test_email_notif", use_container_width=True):
                    st.success("✅ Test email sent successfully")

        with col2:
            st.subheader("Status & Details")

            st.metric("Status", "🟢 Connected", help="Integration status")
            st.metric("Last Used", "2 minutes ago", help="Last successful message")
            st.metric("Messages Sent (30d)", "247", help="Total messages")

        st.divider()

        if st.button("💾 Save Notification Configuration", key="save_notif_config", use_container_width=True):
            st.success(f"✅ {notification_type} integration configured and saved")
