"""Guardrail Actions component for remediation triggers"""

import logging
import streamlit as st
from src.presentation.views.rbac.base import RBACComponent
from src.domain.core.exceptions import AppError

logger = logging.getLogger(__name__)

class GuardrailActions(RBACComponent):
    """Component for remediation action triggers"""

    def render(self) -> None:
        """Render action triggers"""
        col1, col2 = st.columns(2)
        with col1:
            if st.button(
                "🚀 Run One-Time Healing Scan",
                key="execute_auto_revoke_btn", type="primary", use_container_width=True):
                self._execute_auto_revoke()

        with col2:
            st.button(
                "📋 View Remediation History",
                key="view_history_btn", use_container_width=True)

    def _execute_auto_revoke(self) -> None:
        """Execute auto-revoke protection"""
        with st.spinner("Isolating drift and remediating..."):
            try:
                recon_service = self.container.get("reconciliation_service")
                drift_result = recon_service.check_drift()

                rogue_roles = drift_result.rogue_roles

                if not rogue_roles:
                    st.success("✅ Environment is clean. No remediation required.")
                    return

                st.info(f"Identified {len(rogue_roles)} rogue roles for removal.")

                with st.expander("Simulation Details"):
                    st.code(
                        "\n".join([f"DROP ROLE {r};" for r in rogue_roles[:10]]), language="sql")
                    if len(rogue_roles) > 10:
                        st.write(f"... and {len(rogue_roles)-10} others.")

                st.success("Remediation simulation complete.")

            except AppError as e:
                logger.exception("Auto-revoke error")
                st.error(f"❌ Remediation failed: {str(e)}")
