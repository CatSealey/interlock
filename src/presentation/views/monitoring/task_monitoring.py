"""Task monitoring tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class TaskMonitoringTab(StreamlitComponent):
    """Component for Snowflake task execution monitoring"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### ⚙️ Task Monitoring & Execution")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Active Tasks")
            active_tasks = {
                "Task Name": ["governance_audit", "role_reconciliation", "privilege_drift"],
                "Status": ["✅ Running", "✅ Running", "⏸️ Paused"],
                "Next Run": ["5 min", "30 min", "2 hours"],
                "Last Run": ["Success", "Success", "Failed"]
            }
            st.dataframe(active_tasks, width="stretch", hide_index=True)

        with col2:
            st.markdown("### Task Statistics")
            st.metric("Total Tasks", 12)
            st.metric("Success Rate", "97%")
            st.metric("Avg Duration", "2.5 min")
