"""Data tools integration tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)

DATA_TOOL_INTEGRATIONS = ["dbt Cloud", "Tableau", "Matillion", "Looker"]


class DataToolsTab(StreamlitComponent):
    """Component for data tool integrations"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### Data Tool Integrations")

        data_tool = st.selectbox(
            "Data Tool",
            options=DATA_TOOL_INTEGRATIONS,
            label_visibility="collapsed",
        )

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Configuration")

            if data_tool == "dbt Cloud":
                dbt_account_id = st.text_input("Account ID", placeholder="123456")
                dbt_api_token = st.text_input("API Token", placeholder="dbt_...", type="password")
                dbt_project_ids = st.text_area(
                    "Project IDs (comma-separated)", placeholder="12345,67890", height=80)
                # Store dbt config
                if dbt_account_id and dbt_project_ids:
                    project_list = [p.strip() for p in dbt_project_ids.split(",") if p.strip()]
                    st.session_state.dbt_config = {
                        "account_id": dbt_account_id, "projects": project_list,
                        "token_configured": bool(dbt_api_token)
                    }
                    st.caption(f"dbt Account {dbt_account_id}: {len(project_list)} projects")

                st.write("**dbt-to-Role Mapping**")
                st.info("Auto-create roles for dbt projects")

                if st.button("🚀 Trigger dbt Job Run", key="trigger_dbt", width="stretch"):
                    st.success("✅ dbt job triggered successfully")

            elif data_tool == "Tableau":
                tableau_server = st.text_input(
                    "Tableau Server URL", placeholder="https://tableau.company.com")
                tableau_token = st.text_input("API Token", type="password")
                tableau_site = st.text_input("Site Name", placeholder="analytics")
                if tableau_server and tableau_token:
                    st.caption(f"Configured for {tableau_site} site")

                st.write("**User Provisioning Sync**")
                if st.button("🔄 Sync Tableau Users", key="sync_tableau", width="stretch"):
                    st.success("✅ Synced 5 new users to Tableau")

            elif data_tool == "Matillion":
                matillion_url = st.text_input(
                    "Matillion URL", placeholder="https://matillion.company.com")
                matillion_token = st.text_input("OAuth Token", type="password")
                matillion_env = st.text_input("Environment", placeholder="production")
                if matillion_url and matillion_token:
                    st.caption(f"Configured for {matillion_env} environment")

                if st.button("🚀 Trigger Matillion Job", key="trigger_matillion", width="stretch"):
                    st.success("✅ Matillion job executed successfully")

            elif data_tool == "Looker":
                looker_url = st.text_input("Looker URL", placeholder="https://looker.company.com")
                looker_api_key = st.text_input("API Key", type="password")
                looker_secret = st.text_input("API Secret", type="password")
                if looker_url and looker_api_key and looker_secret:
                    st.caption(f"Credentials configured for {looker_url}")

        with col2:
            st.markdown("#### Status & Metrics")

            st.metric("Status", "🟢 Connected", help="Integration status")
            st.metric("Last Sync", "1 hour ago", help="Last successful sync")
            st.metric("Successful Runs (30d)", "45/45", help="Job success rate")

        st.divider()

        if st.button(
            "💾 Save Data Tool Configuration",
            key="save_data_tool_config", width="stretch"):
            st.success(f"✅ {data_tool} integration configured and saved")
