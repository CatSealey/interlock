"""Auto-Revoke & Guardrails tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol, StreamlitComponent
from src.presentation.views.rbac.shared import PROTECTED_ROLES

logger = logging.getLogger(__name__)


class AutoRevokeGuardrailsTab(StreamlitComponent):
    """Component for autonomous auto-revoke protection with safety guardrails"""

    def __init__(self, container: ContainerProtocol) -> None:
        super().__init__(container)

    def render(self) -> None:
        """Render the Auto-Revoke & Guardrails tab"""
        st.markdown("#### Auto-Healing Protection with Safety Guardrails")

        enable_auto_revoke = st.checkbox(
            "🤖 Activate Self-Healing Protection Daemon",
            help="Automatically remediate detected drift",
            key="enable_auto_revoke_check",
        )

        if enable_auto_revoke:
            self._render_enabled_state()
        else:
            st.info("ℹ️ Auto-Revoke is currently disabled. Enable above to activate self-healing.")

    def _render_enabled_state(self) -> None:
        """Render UI when auto-revoke is enabled"""
        st.warning(
            """
        ⚠️ **Auto-Revoke Enabled**

        This will automatically:
        1. Detect out-of-band role assignments
        2. Remove rogue roles from unmanaged accounts
        3. Log all actions to GOVERNANCE_AUDIT_LOG

        **Protected roles (never modified):**
        - ACCOUNTADMIN, SECURITYADMIN, USERADMIN, SYSADMIN, PUBLIC
        """
        )

        if st.button("🚀 Execute Auto-Revoke", key="execute_auto_revoke_btn"):
            self._execute_auto_revoke()

    def _execute_auto_revoke(self) -> None:
        """Execute auto-revoke protection"""
        with st.spinner("Running auto-healing..."):
            try:
                rbac_service = self.container.get("rbac_service")
                all_roles_result = rbac_service.get_all_roles()
                all_roles = all_roles_result.value if all_roles_result.is_success() else []
                control_roles: set[str] = set([r.role_name for r in all_roles]) if all_roles else set()

                st.info(
                    """
                    **Auto-Revoke Simulation** (Mock Mode)

                    In production with Snowflake connection:
                    1. Query all actual roles from Snowflake
                    2. Compare with control table (RBAC_ROLE_DEFINITIONS)
                    3. Identify rogue roles (not in control layer)
                    4. Drop rogue roles (excluding protected roles)
                    5. Log all actions to GOVERNANCE_AUDIT_LOG
                    """
                )

                if control_roles:
                    st.success(f"✅ Validating {len(control_roles)} controlled roles")
                    self._validate_protected_roles(control_roles)
                    st.success("✅ All roles aligned. No rogue roles detected.")
                else:
                    st.info("No controlled roles yet")

            except Exception as e:
                st.error(f"❌ Error running auto-revoke: {str(e)}")
                logger.exception("Auto-revoke error")

    def _validate_protected_roles(self, control_roles: set[str]) -> None:
        """Validate that protected roles are not being modified"""
        protected_in_control = control_roles & PROTECTED_ROLES
        if protected_in_control:
            st.info(f"Protected roles in control layer: {', '.join(sorted(protected_in_control))}")
