"""Network Perimeter tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class NetworkPerimeterTab(StreamlitComponent):
    """Component for monitoring network perimeter and data sharing"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render the Network Perimeter tab"""
        st.header("Network Perimeter & Data Share Monitor")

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
                result = health_service.scan_network_perimeter()

                col1, col2 = st.columns(2)

                with col1:
                    st.metric("Public Data Shares", result.public_shares_count)

                with col2:
                    st.metric("External Accounts", result.external_accounts_count)

                if result.issues:
                    st.warning("⚠️ Network exposure issues found:")
                    for issue in result.issues:
                        st.write(f"  • {issue}")

        except Exception as e:
            st.error(f"❌ Error auditing: {str(e)}")
            logger.exception("Network perimeter audit error")
