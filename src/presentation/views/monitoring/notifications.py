"""Notifications monitoring tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class NotificationsTab(StreamlitComponent):
    """Component for notification configuration"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        st.markdown("#### 📮 Alert Notifications")

        st.markdown("### Notification Channels")
        st.checkbox("📧 Email Alerts", value=True)
        st.checkbox("💬 Slack Notifications", value=True)
        st.checkbox("📱 SMS Alerts", value=False)
        st.checkbox("🔔 In-App Notifications", value=True)
