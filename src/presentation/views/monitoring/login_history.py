"""Login history monitoring tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class LoginHistoryTab(StreamlitComponent):
    """Component for login history monitoring"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 🔐 Login History & Sessions")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Active Sessions", "47")

        with col2:
            st.metric("Failed Logins (24h)", "3")

        st.markdown("### Recent Logins")
        logins = {
            "User": ["john.doe", "jane.smith", "service-account"],
            "Login Time": ["2 min ago", "15 min ago", "1 hour ago"],
            "Status": ["✅ Success", "✅ Success", "✅ Success"],
            "IP": ["10.0.1.50", "10.0.2.75", "10.0.3.100"]
        }
        st.dataframe(logins, width="stretch", hide_index=True)
