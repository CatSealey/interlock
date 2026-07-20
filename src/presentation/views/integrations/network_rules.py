"""Network rules and external access tab component"""

import logging
from typing import Any, List

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class NetworkRulesTab(StreamlitComponent):
    """Component for network rules and external access"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        st.markdown("#### Network Rules & External Access Configuration")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### External Access Rules")

            st.write("**Allowed Destinations**")

            destinations = st.text_area(
                "IP Ranges/Domains (one per line)",
                value="api.slack.com\napi.dbt.com\ntableau.company.com\napi.okta.com",
                height=100
            )

            st.write("**Port Restrictions**")

            st.multiselect(
                "Allowed Ports",
                options=[80, 443, 3306, 5432, 8443],
                default=[443],
                key="ports"
            )

            st.write("**Protocol Restrictions**")

            st.multiselect(
                "Allowed Protocols",
                options=["HTTP", "HTTPS", "SSH", "SFTP"],
                default=["HTTPS"],
                key="protocols"
            )

        with col2:
            st.markdown("#### Rate Limiting & Rules")

            rate_limit = st.slider(
                "Rate Limit (requests/min per destination)",
                min_value=10,
                max_value=1000,
                value=100
            )

            st.write("**Active Network Rules**")

            rules_data = {
                "RULE_NAME": ["slack_api_access", "dbt_api_access", "tableau_api_access"],
                "DESTINATION": ["api.slack.com", "api.dbt.com", "tableau.company.com"],
                "PORTS": ["443", "443", "443"],
                "PROTOCOL": ["HTTPS", "HTTPS", "HTTPS"],
                "STATUS": ["✅ Active", "✅ Active", "✅ Active"]
            }

            st.dataframe(rules_data, width="stretch", hide_index=True)

        st.divider()

        if st.button("💾 Save Network Rules", key="save_network_rules", width="stretch"):
            st.success("✅ Network rules updated and applied")
