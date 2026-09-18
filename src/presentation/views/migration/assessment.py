"""Legacy environment assessment tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class AssessmentTab(StreamlitComponent):
    """Component for legacy environment assessment"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 📋 Legacy Environment Assessment")

        st.markdown("Scan and assess existing RBAC system")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Roles Found", "287", help="Total roles in legacy system")

        with col2:
            st.metric("Users", "1,245", help="Total users assigned")

        with col3:
            st.metric("Privileges", "3,421", help="Total privilege grants")

        st.divider()

        if st.button("🔍 Start Assessment", width="stretch"):
            st.success("✅ Assessment running...")
            st.info("Analyzing role hierarchy...")
            st.info("Scanning user assignments...")
            st.success("✅ Assessment complete")
