"""Monitoring dashboard tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class DashboardTab(StreamlitComponent):
    """Component for overall monitoring dashboard"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 📊 Governance & Observability Dashboard")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("🔄 RBAC Drift", "2 issues", "-1 ↓")

        with col2:
            st.metric("⚠️ Active Alerts", "5", "+1 ↑")

        with col3:
            st.metric("✅ Health Score", "94%", "+2% ↑")

        with col4:
            st.metric("🛡️ Compliance", "96%", "=")

        st.divider()

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 📈 Role Changes (7 days)")
            role_changes = {
                "Date": ["Jun 5", "Jun 4", "Jun 3", "Jun 2", "Jun 1"],
                "Created": [2, 1, 3, 0, 2],
                "Modified": [3, 2, 1, 4, 2],
                "Deleted": [0, 1, 0, 1, 0]
            }
            st.dataframe(role_changes, width="stretch", hide_index=True)

        with col2:
            st.markdown("### 🚨 Recent Alerts")
            alerts = {
                "Alert": ["Drift Detected", "Policy Violation", "Privilege Escalation"],
                "Severity": ["🔴 High", "🟡 Medium", "🔴 High"],
                "Time": ["2 min ago", "15 min ago", "1 hour ago"],
                "Status": ["⚠️ New", "🔍 Investigating", "✅ Resolved"]
            }
            st.dataframe(alerts, width="stretch", hide_index=True)
