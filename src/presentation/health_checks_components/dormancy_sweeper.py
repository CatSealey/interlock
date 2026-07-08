"""Dormancy Sweeper tab component"""

import logging
from typing import Any

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class DormancySweeperTab(StreamlitComponent):
    """Component for identifying inactive identities and dormant roles"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render the Dormancy Sweeper tab"""
        st.header("Inactive Identity & Dormancy Sweeper")

        st.info("""
        What This Scan Does:
        - Identifies users inactive for 90+ days (default configurable)
        - Flags roles with zero query execution for 180+ days
        - Highlights credentials for suspension review
        """)

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Scan Results")
            if st.button("Scan Inactive Users", key="health_scan_inactive_btn"):
                self._scan_inactive_users()

        with col2:
            st.subheader("Configuration")
            inactivity_threshold = st.number_input(
                "Inactivity Threshold (days)",
                min_value=30,
                max_value=365,
                value=90,
                key="health_inactivity_threshold_input",
            )

    def _scan_inactive_users(self) -> None:
        """Scan for inactive users"""
        try:
            health_service = self.container.get("health_check_service")

            with st.spinner("Scanning for inactive users..."):
                result = health_service.scan_dormant_identities()

                if result.inactive_users:
                    st.warning(f"⚠️ Found {len(result.inactive_users)} inactive users")
                    for user in result.inactive_users:
                        st.write(f"  • {user}")
                else:
                    st.success("✅ No inactive users found")

        except Exception as e:
            st.error(f"❌ Error scanning: {str(e)}")
            logger.exception("Dormancy scan error")
