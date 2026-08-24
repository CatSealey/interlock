"""Alert monitoring tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class AlertMonitoringTab(StreamlitComponent):
    """Component for alert monitoring"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 🔔 Alert Monitoring")

        st.metric("Active Alerts", "5", "+1 ↑")

        st.markdown("### Recent Alerts")
        alerts = {
            "Alert": ["Drift Detected", "Privilege Escalation", "Failed Audit"],
            "Severity": ["🔴 High", "🔴 High", "🟡 Medium"],
            "Created": ["2 min", "5 min", "30 min"],
            "Status": ["⚠️ New", "🔍 Investigating", "✅ Acknowledged"]
        }
        st.dataframe(alerts, width="stretch", hide_index=True)
