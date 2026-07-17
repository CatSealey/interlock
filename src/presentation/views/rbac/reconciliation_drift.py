"""Reconciliation & Drift Detection tab component"""

import logging
from typing import Any

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent

logger = logging.getLogger(__name__)


class ReconciliationDriftTab(StreamlitComponent):
    """Component for detecting drift between control layer and actual Snowflake state"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render the Reconciliation & Drift Detection tab"""
        st.markdown("#### Detect Drift Between Control Layer & Actual Snowflake")

        if st.button("🔍 Run Reconciliation", key="run_reconciliation_btn"):
            self._execute_reconciliation()

    def _execute_reconciliation(self) -> None:
        """Execute reconciliation check"""
        with st.spinner("Scanning roles for drift..."):
            try:
                recon_service = self.container.get("reconciliation_service")
                result = recon_service.check_drift()

                self._display_metrics(result)
                self._display_drift_results(result)

            except Exception as e:
                st.error(f"❌ Error running reconciliation: {str(e)}")
                logger.exception("Reconciliation error")

    def _display_metrics(self, result: Any) -> None:
        """Display reconciliation metrics"""
        col1, col2, col3 = st.columns(3)
        col1.metric("Control Roles", result.total_control)
        col2.metric("Actual Roles", result.total_actual)
        col3.metric("Compliance Score", f"{result.compliance_score:.1f}%")

    def _display_drift_results(self, result: Any) -> None:
        """Display detailed drift results"""
        st.markdown("### Reconciliation Details")

        if result.missing_roles:
            st.warning(f"⚠️ Missing Roles ({len(result.missing_roles)})")
            st.markdown("Defined in control layer but not in Snowflake:")
            for role in result.missing_roles:
                st.write(f"  • {role}")

        if result.rogue_roles:
            st.error(f"❌ Rogue Roles ({len(result.rogue_roles)})")
            st.markdown("In Snowflake but not in control layer:")
            for role in result.rogue_roles:
                st.write(f"  • {role}")

        if result.aligned_roles:
            st.success(f"✅ Aligned Roles ({len(result.aligned_roles)})")
            if len(result.aligned_roles) <= 10:
                for role in result.aligned_roles:
                    st.write(f"  • {role}")
            else:
                st.write(f"All {len(result.aligned_roles)} roles are in sync")

        self._display_overall_status(result)

    def _display_overall_status(self, result: Any) -> None:
        """Display overall compliance status"""
        if result.compliance_score == 100:
            st.success("✅ Complete alignment - no drift detected")
        elif result.compliance_score >= 80:
            st.warning(f"⚠️ Minor drift detected - {result.compliance_score:.1f}% aligned")
        else:
            st.error(f"❌ Significant drift - only {result.compliance_score:.1f}% aligned")
