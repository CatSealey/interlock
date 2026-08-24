"""Access history monitoring tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class AccessHistoryTab(StreamlitComponent):
    """Component for access history monitoring"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 👤 Access History & Changes")

        st.markdown("### Recent Access Changes")
        history = {
            "User": ["john.doe", "jane.smith", "bob.jones"],
            "Action": ["Role Added", "Role Removed", "Permission Granted"],
            "Details": ["ANALYST__READ_ONLY", "ADMIN__FULL_ACCESS", "SCHEMA_MODIFY"],
            "Time": ["5 min ago", "30 min ago", "2 hours ago"]
        }
        st.dataframe(history, width="stretch", hide_index=True)
