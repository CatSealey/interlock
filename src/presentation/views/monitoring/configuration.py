"""Configuration monitoring tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class ConfigurationTab(StreamlitComponent):
    """Component for monitoring configuration"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### ⚙️ Monitoring Configuration")

        st.markdown("### Monitoring Settings")
        st.slider("Data Retention (days)", 1, 90, 30)
        st.slider("Alert Threshold (%)", 1, 100, 80)
        st.selectbox("Scan Frequency", ["Hourly", "Daily", "Weekly"])
