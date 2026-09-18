"""Dormancy Sweeper tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class DormancySweeperTab(StreamlitComponent):
    """Component for identifying inactive identities and dormant roles"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the Dormancy Sweeper tab"""
        st.markdown("#### Inactive Identity & Dormancy Sweeper")

        st.info("""
        What This Scan Does:
        - Identifies users inactive for 90+ days (default configurable)
        - Flags roles with zero query execution for 180+ days
        - Highlights credentials for suspension review
        """)

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Scan Results")
            if st.button("Scan Inactive Users", key="health_scan_inactive_btn"):
                self._scan_inactive_users()

        with col2:
            st.markdown("#### Configuration")
            st.number_input(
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
            inactivity_threshold = st.session_state.get("health_inactivity_threshold_input", 90)

            with st.spinner("Scanning for inactive users..."):
                result = health_service.scan_inactive_users(
                    scan_id="dormancy_check", threshold_days=inactivity_threshold)

                if result.is_success() and result.value:
                    st.warning(f"⚠️ Found {len(result.value)} inactive users")
                    for violation in result.value:
                        st.write(f"  • {violation.user_name if hasattr(
                            violation, 'user_name') else violation}")
                else:
                    st.success("✅ No inactive users found")

        except AppError:
            st.error("❌ Error scanning for inactive users")
            logger.exception("Dormancy scan error")
