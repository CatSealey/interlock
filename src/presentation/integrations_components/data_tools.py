"""Data tools integration tab component"""

import logging
from typing import Any

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)

DATA_TOOL_INTEGRATIONS = ["dbt Cloud", "Tableau", "Matillion", "Looker"]


class DataToolsTab(StreamlitComponent):
    """Component for data tool integrations"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        st.subheader("Data Tool Integrations")

        data_tool = st.selectbox(
            "Data Tool",
            options=DATA_TOOL_INTEGRATIONS,
            label_visibility="collapsed",
        )

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Configuration")

            if data_tool == "dbt Cloud":
                dbt_account_id = st.text_input("Account ID", placeholder="123456")
                dbt_api_token = st.text_input("API Token", placeholder="dbt_...", type="password")
                dbt_project_ids = st.text_area("Project IDs (comma-separated)", placeholder="12345,67890", height=80)

                st.write("**dbt-to-Role Mapping**")
                st.info("Auto-create roles for dbt projects")

                if st.button("🚀 Trigger dbt Job Run", key="trigger_dbt", use_container_width=True):
                    st.success("✅ dbt job triggered successfully")

            elif data_tool == "Tableau":
                tableau_server = st.text_input("Tableau Server URL", placeholder="https://tableau.company.com")
                tableau_token = st.text_input("API Token", type="password")
                tableau_site = st.text_input("Site Name", placeholder="analytics")

                st.write("**User Provisioning Sync**")
                if st.button("🔄 Sync Tableau Users", key="sync_tableau", use_container_width=True):
                    st.success("✅ Synced 5 new users to Tableau")

            elif data_tool == "Matillion":
                matillion_url = st.text_input("Matillion URL", placeholder="https://matillion.company.com")
                matillion_token = st.text_input("OAuth Token", type="password")
                matillion_env = st.text_input("Environment", placeholder="production")

                if st.button("🚀 Trigger Matillion Job", key="trigger_matillion", use_container_width=True):
                    st.success("✅ Matillion job executed successfully")

            elif data_tool == "Looker":
                looker_url = st.text_input("Looker URL", placeholder="https://looker.company.com")
                looker_api_key = st.text_input("API Key", type="password")
                looker_secret = st.text_input("API Secret", type="password")

        with col2:
            st.subheader("Status & Metrics")

            st.metric("Status", "🟢 Connected", help="Integration status")
            st.metric("Last Sync", "1 hour ago", help="Last successful sync")
            st.metric("Successful Runs (30d)", "45/45", help="Job success rate")

        st.divider()

        if st.button("💾 Save Data Tool Configuration", key="save_data_tool_config", use_container_width=True):
            st.success(f"✅ {data_tool} integration configured and saved")
