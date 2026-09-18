"""Reconciliation & Drift Detection tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol
from src.presentation.views.rbac.base import RBACComponent
from src.presentation.views.rbac.components.recon_metrics import ReconMetrics
from src.presentation.views.rbac.components.recon_analysis import ReconAnalysis
from src.infrastructure.provider_config import provider_display_name
from src.domain.core.exceptions import AppError

PROVIDER_NAME = provider_display_name()

logger = logging.getLogger(__name__)


class ReconciliationDriftTab(RBACComponent):
    """Component for detecting drift between the control layer and live provider state"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)
        self.metrics = ReconMetrics(container)
        self.analysis = ReconAnalysis(container)

    def render(self) -> None:
        """Render the Reconciliation & Drift Detection tab"""
        st.markdown("#### ⚖️ Reconciliation & Drift Analysis")
        st.markdown(
            f"Compare the InterLock control table (intent) against the actual {
                PROVIDER_NAME} environment (reality).")

        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button(
                "🔍 Run Full Reconciliation", key="run_reconciliation_btn",
                type="primary", use_container_width=True):
                self._execute_reconciliation()

        with col2:
            if st.button("♻️ Sync Control Table", key="sync_control_btn", use_container_width=True):
                st.info("Sync logic is being integrated into the RBACService layer.")

    def _execute_reconciliation(self) -> None:
        """Execute reconciliation check"""
        try:
            recon_service = self.container.get("reconciliation_service")
            with st.spinner("Analyzing environment..."):
                result = recon_service.check_drift()

            self.metrics.render(result)
            self.analysis.render(result)

        except AppError as e:
            logger.exception("Reconciliation error")
            st.error(f"❌ Reconciliation failed: {str(e)}")
