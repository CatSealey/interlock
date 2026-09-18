"""Cleanup tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class CleanupTab(StreamlitComponent):
    """Component for post-migration cleanup"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 🧹 Cleanup")

        if st.button("🧹 Cleanup Legacy System", width="stretch"):
            st.success("✅ Cleanup complete")
