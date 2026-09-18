"""Data ingestion monitoring tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class DataIngestionTab(StreamlitComponent):
    """Component for data ingestion monitoring"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### 📥 Data Ingestion & Processing")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Records Ingested", "1.2M", "+50K ↑")

        with col2:
            st.metric("Pipeline Success", "100%")

        with col3:
            st.metric("Last Run", "2 min ago")

        st.markdown("### Ingestion Jobs")
        jobs = {
            "Job": ["Audit Log Sync", "Role Snapshot", "Privilege Scan"],
            "Status": ["✅ Success", "✅ Success", "⏳ Running"],
            "Records": ["450K", "125K", "3.2K"],
            "Time": ["15 min ago", "1 hour ago", "in progress"]
        }
        st.dataframe(jobs, width="stretch", hide_index=True)
