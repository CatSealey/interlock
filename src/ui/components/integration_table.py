"""Integration management table components"""

from typing import List, Optional
import streamlit as st
import pandas as pd
from src.ui.components.base import BaseTable
from src.domain.contracts.integrations import IntegrationDTO, IntegrationLogDTO


class IntegrationTable(BaseTable):
    """Table for displaying integrations"""

    def __init__(self, integrations: List[IntegrationDTO], key_prefix: str = "integration_table"):
        super().__init__(integrations, key_prefix)

    def _render_table(self):
        """Render integrations table with filtering"""
        st.subheader("Integrations")

        # Filters
        col1, col2, col3 = st.columns(3)

        with col1:
            search_name = st.text_input(
                "🔍 Search by name",
                placeholder="Filter integrations...",
                key=self._get_key("search"),
            )

        with col2:
            type_filter = st.multiselect(
                "Filter by type",
                options=list(set(i.integration_type for i in self.data)),
                key=self._get_key("type_filter"),
            )

        with col3:
            status_filter = st.multiselect(
                "Filter by status",
                options=list(set(i.status for i in self.data)),
                key=self._get_key("status_filter"),
            )

        # Filter data
        filtered_data = self.data

        if search_name:
            filtered_data = [
                i for i in filtered_data
                if search_name.lower() in i.integration_name.lower()
            ]

        if type_filter:
            filtered_data = [i for i in filtered_data if i.integration_type in type_filter]

        if status_filter:
            filtered_data = [i for i in filtered_data if i.status in status_filter]

        # Display table
        if not filtered_data:
            st.info("No integrations match the current filters")
        else:
            # Create dataframe
            df = pd.DataFrame([
                {
                    "Name": i.integration_name,
                    "Type": i.integration_type,
                    "Endpoint": i.endpoint_url,
                    "Auth Method": i.authentication_method,
                    "Status": i.status,
                    "Health": i.health_status,
                    "Description": i.description or "—",
                }
                for i in filtered_data
            ])

            st.dataframe(df, use_container_width=True, hide_index=True)

            # Display count
            st.caption(f"Showing {len(filtered_data)} of {len(self.data)} integrations")

    def render(self):
        """Render complete table"""
        self._render_table()


class IntegrationLogTable(BaseTable):
    """Table for displaying integration activity logs"""

    def __init__(self, logs: List[IntegrationLogDTO], key_prefix: str = "integration_log_table"):
        super().__init__(logs, key_prefix)

    def _render_table(self):
        """Render logs table with filtering"""
        st.subheader("Activity Log")

        # Filters
        col1, col2, col3 = st.columns(3)

        with col1:
            integration_filter = st.multiselect(
                "Filter by integration",
                options=list(set(l.integration_name for l in self.data)),
                key=self._get_key("integration_filter"),
            )

        with col2:
            action_filter = st.multiselect(
                "Filter by action",
                options=list(set(l.action for l in self.data)),
                key=self._get_key("action_filter"),
            )

        with col3:
            status_filter = st.multiselect(
                "Filter by status",
                options=list(set(l.status for l in self.data)),
                key=self._get_key("status_filter"),
            )

        # Filter data
        filtered_data = self.data

        if integration_filter:
            filtered_data = [
                l for l in filtered_data
                if l.integration_name in integration_filter
            ]

        if action_filter:
            filtered_data = [l for l in filtered_data if l.action in action_filter]

        if status_filter:
            filtered_data = [l for l in filtered_data if l.status in status_filter]

        # Display table
        if not filtered_data:
            st.info("No activity logs match the current filters")
        else:
            # Create dataframe
            df = pd.DataFrame([
                {
                    "Integration": l.integration_name,
                    "Action": l.action,
                    "Status": l.status,
                    "Details": l.details or "—",
                    "Error": l.error_message or "—",
                }
                for l in filtered_data
            ])

            st.dataframe(df, use_container_width=True, hide_index=True)

            # Display count
            st.caption(f"Showing {len(filtered_data)} of {len(self.data)} log entries")

    def render(self):
        """Render complete table"""
        self._render_table()
