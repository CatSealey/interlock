"""Future Grants Alignment tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class FutureGrantsTab(StreamlitComponent):
    """Component for verifying future grants alignment"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the Future Grants tab"""
        st.markdown("#### Future Grants Alignment Verification")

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
                result = health_service.scan_future_grants(scan_id="future_grants_check")

                if result.is_success() and result.value:
                    violations = result.value
                    st.warning(f"⚠️ Found {len(violations)} future grants issues")
                    for violation in violations:
                        st.write(f"  • {violation}")
                else:
                    st.success("✅ Future grants are properly configured")

        except AppError:
            st.error("❌ Error verifying future grants")
            logger.exception("Future grants verification error")
