"""Privilege Footprint tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class PrivilegeFootprintTab(StreamlitComponent):
    """Component for monitoring high-privilege footprint"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render the Privilege Footprint tab"""
        st.header("High-Privilege Footprint Tracker")

        st.info("""
        What This Scan Does:
        - Counts ACCOUNTADMIN role assignments
        - Flags users with multiple high-privilege roles
        - Recommends role consolidation
        """)

        if st.button("Scan Privilege Distribution", key="health_scan_privilege_btn"):
            self._scan_privilege_distribution()
        else:
            st.info("Click the button above to analyze privilege distribution")

    def _scan_privilege_distribution(self) -> None:
        """Scan privilege distribution"""
        try:
            health_service = self.container.get("health_check_service")

            with st.spinner("Scanning privilege distribution..."):
                result = health_service.scan_privilege_footprint()

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric("ACCOUNTADMIN Users", result.accountadmin_count)

                with col2:
                    st.metric("High-Privilege Roles", result.high_privilege_count)

                with col3:
                    st.metric("Risk Score", f"{result.risk_score}/100")

        except Exception as e:
            st.error(f"❌ Error scanning: {str(e)}")
            logger.exception("Privilege footprint scan error")
