"""Resource Auditor tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class ResourceAuditorTab(StreamlitComponent):
    """Component for auditing compute resources and wastage"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render the Resource Auditor tab"""
        st.header("Compute Resource & Wastage Auditor")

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
                result = health_service.scan_resource_usage()

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric("Over-Provisioned Warehouses", result.over_provisioned_count)

                with col2:
                    st.metric("Unused Databases", result.unused_databases_count)

                with col3:
                    st.metric("Potential Savings", f"${result.estimated_savings}k/mo")

        except Exception as e:
            st.error(f"❌ Error auditing: {str(e)}")
            logger.exception("Resource audit error")
