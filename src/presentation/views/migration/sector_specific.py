"""Sector-specific tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class SectorSpecificTab(StreamlitComponent):
    """Component for sector-specific migration"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 🏢 Sector-Specific Migration")

        sector = st.selectbox("Select sector", ["Finance", "Healthcare", "Technology"])
        st.info(f"Migrating {sector} specific roles and policies")
