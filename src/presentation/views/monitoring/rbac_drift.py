"""RBAC Drift Detection tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)


class RBACDriftTab(StreamlitComponent):
    """Component for monitoring RBAC drift"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)

    def render(self) -> None:
        """Render the RBAC Drift tab"""
        st.markdown("#### 🔄 RBAC Drift Detection & Monitoring")
        st.markdown("Monitor for unauthorized role assignments outside the control layer")

        if st.button("🔍 Detect Drift", key="monitoring_detect_drift_btn"):
            self._detect_drift()
        else:
            st.info("Click to scan for RBAC drift")

    def _detect_drift(self) -> None:
        """Detect RBAC drift"""
        try:
            drift_service = self.container.get("rbac_drift_service")

            with st.spinner("Detecting drift..."):
                result = drift_service.run_drift_scan()

                if not result.success:
                    st.error(f"❌ Drift scan failed: {result.error_message}")
                    return

                findings = result.value or []
                col1, col2 = st.columns(2)

                with col1:
                    st.metric("Drift Findings", len(findings))

                with col2:
                    critical_count = sum(
                        1 for f in findings if f.risk_severity == "CRITICAL"
                    )
                    st.metric("Critical Findings", critical_count)

                if findings:
                    st.warning(f"⚠️ Found {len(findings)} drift findings")

        except AppError as e:
            st.error(f"❌ Error detecting drift: {str(e)}")
            logger.exception("RBAC drift detection error")
