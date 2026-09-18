"""Credentials integration tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class CredentialsTab(StreamlitComponent):
    """Component for credential storage and rotation"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### Credential Storage & Rotation Management")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Active Credentials")

            credential_data = {
                "CREDENTIAL_NAME": [
                    "slack_webhook", "dbt_api_token", "tableau_api_key", "okta_token"],
                "TYPE": ["Webhook", "API Token", "API Token", "API Token"],
                "CREATED": ["2026-04-15", "2026-03-20", "2026-05-01", "2026-02-10"],
                "EXPIRES": ["2026-07-15", "2026-06-20", "2026-08-01", "2026-05-10"],
                "STATUS": ["✅ Active", "✅ Active", "⚠️ 35 days", "🔴 EXPIRED"],
                "LAST_ROTATED": ["2026-06-01", "2026-05-15", "2026-05-01", "2026-02-10"]
            }

            st.dataframe(credential_data, width="stretch", hide_index=True)

        with col2:
            st.markdown("#### Credential Rotation")

            st.warning("⚠️ okta_token expires in 5 days - rotate now")

            selected_cred = st.selectbox(
                "Select Credential to Rotate",
                options=["slack_webhook", "dbt_api_token", "tableau_api_key", "okta_token"],
                label_visibility="collapsed"
            )

            if st.button("🔄 Rotate Selected Credential", key="rotate_cred", width="stretch"):
                st.success(f"✅ {selected_cred} rotated successfully")
                st.info("📝 Old credential revoked, new credential installed")
                st.info("⏰ Auto-rotation scheduled in 90 days")

        st.divider()
        st.markdown("#### Credential Access Log")

        access_log = {
            "CREDENTIAL": ["slack_webhook", "dbt_api_token", "tableau_api_key"],
            "ACCESSED_BY": ["admin@company.com", "service-account", "admin@company.com"],
            "WHEN": ["2026-06-05 10:30", "2026-06-05 09:15", "2026-06-04 14:30"],
            "ACTION": ["Read for test", "Read for job trigger", "Rotate"],
            "STATUS": ["✅ Success", "✅ Success", "✅ Success"]
        }

        st.dataframe(access_log, width="stretch", hide_index=True)
