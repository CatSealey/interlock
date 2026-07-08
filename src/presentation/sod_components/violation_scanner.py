"""Violation Scanner tab component"""

import logging
from typing import Any

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class ViolationScannerTab(StreamlitComponent):
    """Component for scanning and detecting SoD violations"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render the Violation Scanner tab"""
        st.header("Segregation of Duties Violation Scanner")
        st.markdown("Scan for direct and indirect SoD violations across your roles")

        if st.button("🔍 Scan for Violations", key="sod_scan_btn"):
            self._execute_scan()
        else:
            st.info("Click the button above to scan for violations")

    def _execute_scan(self) -> None:
        """Execute violation scan"""
        try:
            sod_service = self.container.get("sod_service")

            with st.spinner("Scanning for violations..."):
                result = sod_service.scan_violations()

                if result.violations:
                    st.warning(f"⚠️ Found {len(result.violations)} violations")

                    for violation in result.violations:
                        with st.expander(f"❌ {violation.get('description', 'Violation')}"):
                            st.write(f"**Role 1**: {violation.get('role_a')}")
                            st.write(f"**Role 2**: {violation.get('role_b')}")
                            st.write(f"**Risk Level**: {violation.get('risk_level')}")
                            st.write(f"**User**: {violation.get('user_name')}")

                            if st.button("View Details", key=f"violation_{violation.get('id')}"):
                                st.json(violation)
                else:
                    st.success("✅ No SoD violations detected")

        except Exception as e:
            st.error(f"❌ Error scanning violations: {str(e)}")
            logger.exception("Violation scan error")
