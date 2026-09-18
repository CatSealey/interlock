"""Network Perimeter tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class NetworkPerimeterTab(StreamlitComponent):
    """Component for monitoring network perimeter and data sharing"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the Network Perimeter tab"""
        st.markdown("#### Network Perimeter & Data Share Monitor")

        st.info("""
        What This Scan Does:
        - Detects public data shares
        - Monitors IP whitelisting effectiveness
        - Alerts on cross-account data sharing
        """)

        if st.button("Audit Network Exposure", key="health_scan_network_btn"):
            self._audit_network_exposure()
        else:
            st.info("Click the button above to audit network exposure")

    def _audit_network_exposure(self) -> None:
        """Audit network exposure"""
        try:
            health_service = self.container.get("health_check_service")

            with st.spinner("Auditing network exposure..."):
                result = health_service.scan_network_perimeter(scan_id="network_check")

                if result.is_success() and result.value:
                    violations = result.value
                    st.warning(f"⚠️ Found {len(violations)} network exposure issues")
                    for violation in violations:
                        st.write(f"  • {violation}")
                else:
                    st.success("✅ Network exposure is secure")

        except AppError:
            st.error("❌ Error auditing network exposure")
            logger.exception("Network perimeter audit error")
