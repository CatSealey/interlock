"""Resource Auditor tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class ResourceAuditorTab(StreamlitComponent):
    """Component for auditing compute resources and wastage"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the Resource Auditor tab"""
        st.markdown("#### Compute Resource & Wastage Auditor")

        st.info("""
        What This Scan Does:
        - Identifies over-provisioned warehouses
        - Finds unused databases and schemas
        - Recommends right-sizing
        """)

        if st.button("Audit Resources", key="health_scan_resources_btn"):
            self._audit_resources()
        else:
            st.info("Click the button above to audit compute resources")

    def _audit_resources(self) -> None:
        """Audit compute resources"""
        try:
            health_service = self.container.get("health_check_service")

            with st.spinner("Auditing resources..."):
                result = health_service.scan_resource_usage(scan_id="resource_check")

                if result.is_success() and result.value:
                    violations = result.value
                    st.warning(f"⚠️ Found {len(violations)} resource optimization opportunities")
                    for violation in violations:
                        st.write(f"  • {violation}")
                else:
                    st.success("✅ Resources are optimized")

        except AppError:
            st.error("❌ Error auditing resources")
            logger.exception("Resource audit error")
