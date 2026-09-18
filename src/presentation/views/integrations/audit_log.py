"""Integration audit and logging tab component"""

import logging
from datetime import datetime, timedelta

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class AuditLogTab(StreamlitComponent):
    """Component for integration audit and logging"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### Integration Audit & Logging")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Audit Events")

            audit_data = {
                "TIMESTAMP": ["2026-06-05 10:30", "2026-06-05 10:15", "2026-06-05 09:45"],
                "EVENT": ["Credential accessed", "Integration called", "Token rotated"],
                "INTEGRATION": ["Slack", "dbt Cloud", "Azure Entra"],
                "WHO": ["admin@company.com", "service-account", "system"],
                "STATUS": ["✅ Success", "✅ Success", "✅ Success"]
            }

            st.dataframe(audit_data, width="stretch", hide_index=True)

        with col2:
            st.markdown("#### Audit Filters")

            event_type = st.selectbox(
                "Event Type",
                options=[
                    "All", "Credential accessed", "Integration called",
                    "Token rotated", "Configuration changed"],
                label_visibility="collapsed",
                key="audit_event_type_select"
            )
            # Store filter selection
            st.session_state.audit_event_filter = event_type

            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=30)
            date_range = st.date_input(
                "Date Range",
                value=(start_date, end_date),
                key="audit_date_range_input"
            )
            # Store date filter selection
            st.session_state.audit_date_filter = date_range

            st.write("**Summary**")
            st.metric("Total Events", "847", help="Total audit events")
            st.metric("Success Rate", "99.8%", help="Successful operations")
