"""Future Grants Alignment tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class FutureGrantsTab(StreamlitComponent):
    """Component for verifying future grants alignment"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render the Future Grants tab"""
        st.header("Future Grants Alignment Verification")

        st.info("""
        What This Scan Does:
        - Verifies FUTURE GRANTS are configured on all databases
        - Checks that new objects follow naming conventions
        - Flags databases without governance policies
        """)

        if st.button("Verify Future Grants", key="health_scan_future_grants_btn"):
            self._verify_future_grants()
        else:
            st.info("Click the button above to verify future grants configuration")

    def _verify_future_grants(self) -> None:
        """Verify future grants configuration"""
        try:
            health_service = self.container.get("health_check_service")

            with st.spinner("Verifying future grants..."):
                result = health_service.verify_future_grants()

                if result.compliant_databases:
                    st.success(f"✅ {len(result.compliant_databases)} databases are compliant")

                if result.non_compliant_databases:
                    st.warning(f"⚠️ {len(result.non_compliant_databases)} databases need configuration")
                    for db in result.non_compliant_databases:
                        st.write(f"  • {db}")

        except Exception as e:
            st.error(f"❌ Error verifying: {str(e)}")
            logger.exception("Future grants verification error")
