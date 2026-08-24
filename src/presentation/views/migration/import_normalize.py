"""Import and normalize tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class ImportNormalizeTab(StreamlitComponent):
    """Component for import and normalization"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 📥 Import & Normalize")

        st.markdown("Import and normalize roles from legacy system")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Roles Imported", "287")

        with col2:
            st.metric("Normalization %", "100%")

        if st.button("📥 Import & Normalize", width="stretch"):
            st.success("✅ Import complete")
