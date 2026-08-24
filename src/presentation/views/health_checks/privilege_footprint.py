"""Privilege Footprint tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class PrivilegeFootprintTab(StreamlitComponent):
    """Component for monitoring high-privilege footprint"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the Privilege Footprint tab"""
        st.markdown("#### High-Privilege Footprint Tracker")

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
            accountadmin_limit = st.session_state.get("privilege_accountadmin_limit", 5)

            with st.spinner("Scanning privilege distribution..."):
                result = health_service.scan_privilege_footprint(
                    scan_id="privilege_check", accountadmin_limit=accountadmin_limit)

                if result.is_success() and result.value:
                    violations = result.value
                    st.warning(f"⚠️ Found {len(violations)} privilege violations")
                    for violation in violations:
                        st.write(f"  • {violation}")
                else:
                    st.success("✅ No privilege violations found")

        except AppError:
            st.error("❌ Error scanning privilege distribution")
            logger.exception("Privilege footprint scan error")
