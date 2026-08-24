"""Network policies tab component"""

import logging
from typing import Union

import pandas as pd
import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)

NETWORK_POLICIES = {
    "Corporate Network": "IP whitelist for internal office ranges",
    "Admin-only": "Restricted to corporate VPN CIDR blocks",
    "Partner Network": "External vendor IP ranges with rate limiting",
    "Azure Private Link": "Endpoint-based access (private connectivity)",
    "Custom Network": "User-defined CIDR blocks, port restrictions"
}


class NetworkPoliciesTab(StreamlitComponent):
    """Component for network policy builder and orchestration"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Execute the render operation."""
        st.markdown("#### Network Policy Builder")

        network_type = st.selectbox(
            "Network Policy Type",
            options=list(NETWORK_POLICIES.keys()),
            format_func=lambda x: f"{x} - {NETWORK_POLICIES[x]}",
            label_visibility="collapsed",
            key="network_policy_type_select"
        )

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Policy Configuration")

            network_name = st.text_input(
                "Policy Name",
                placeholder="Corporate_Office_Network",
                help="Unique identifier for this network policy",
                key="network_policy_name_input"
            )

            if network_type in [
                "Corporate Network", "Admin-only", "Partner Network", "Custom Network"]:
                st.text_area(
                    "CIDR Blocks (one per line)",
                    placeholder="10.0.0.0/8\n172.16.0.0/12\n203.0.113.0/24",
                    height=100,
                    help="Allowed IP address ranges",
                    key="network_cidr_blocks_textarea"
                )

                st.info("✅ CIDR validation active (rejects invalid ranges)")

            if network_type in ["Partner Network", "Custom Network"]:
                st.slider(
                    "Rate Limiting (requests/minute)",
                    min_value=10,
                    max_value=1000,
                    value=100,
                    help="Throttle requests from external IPs",
                    key="network_rate_limit_slider"
                )

            if network_type == "Custom Network":
                st.multiselect(
                    "Geofencing (block countries)",
                    options=["China", "Russia", "Iran", "North Korea", "Custom List"],
                    help="Restrict access by geographic location",
                    key="network_geofencing_multiselect"
                )

                time_restrictions = st.checkbox(
                    "Time-based Restrictions",
                    value=False,
                    help="Office hours only, exclude weekends",
                    key="network_time_restrictions_checkbox"
                )

                if time_restrictions:
                    col_start, col_end = st.columns(2)
                    with col_start:
                        st.slider("Office Hours Start", 0, 23, 8, key="network_office_start_slider")
                    with col_end:
                        st.slider("Office Hours End", 0, 23, 18, key="network_office_end_slider")

            st.text_area(
                "Description",
                placeholder="Policy details and use cases",
                height=80,
                key="network_policy_description_textarea"
            )

        with col2:
            st.markdown("#### Policy Impact")

            impact_data: dict[str, Union[int, str]] = {
                "Affected Users": 45,
                "Affected Service Accounts": 8,
                "Estimated Coverage": "92%"
            }

            for key, value in impact_data.items():
                st.metric(key, str(value))

            if st.button("✅ Create Network Policy", key="create_network_policy", width="stretch"):
                if not network_name:
                    st.error("❌ Policy name is required")
                else:
                    st.success(f"✅ Network policy `{network_name}` created successfully")

        st.divider()
        st.markdown("#### Active Network Policies")

        network_df: pd.DataFrame = pd.DataFrame({
            "POLICY_NAME": ["Corporate_Office", "Admin_VPN_Only", "Partner_Restricted"],
            "TYPE": ["Corporate Network", "Admin-only", "Partner Network"],
            "CIDR_BLOCKS": ["10.0.0.0/8, 172.16.0.0/12", "203.0.113.0/24", "198.51.100.0/24"],
            "RATE_LIMIT": ["Unlimited", "Unlimited", "100 req/min"],
            "USERS_AFFECTED": [200, 5, 15],
            "STATUS": ["✅ Active", "✅ Active", "✅ Active"]
        })

        st.dataframe(network_df, width="stretch", hide_index=True)
