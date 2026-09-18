"""Auto-Revoke & Guardrails tab component"""

import logging

import streamlit as st

from src.presentation.base_component import ContainerProtocol
from src.presentation.views.rbac.base import RBACComponent
from src.presentation.views.rbac.components.guardrail_status import GuardrailStatus
from src.presentation.views.rbac.components.guardrail_actions import GuardrailActions

logger = logging.getLogger(__name__)


class AutoRevokeGuardrailsTab(RBACComponent):
    """Component for autonomous auto-revoke protection with safety guardrails"""

    def __init__(self, container: ContainerProtocol) -> None:
        """Initialize the component."""
        super().__init__(container)
        self.status = GuardrailStatus(container)
        self.actions = GuardrailActions(container)

    def render(self) -> None:
        """Render the Auto-Revoke & Guardrails tab"""
        st.markdown("#### 🤖 Self-Healing & Guardrails")
        st.markdown("Configure autonomous protection mechanisms to automatically remediate security drift.")

        enable_auto_revoke = st.toggle(
            "Activate Autonomous Protection Daemon",
            help="When enabled, InterLock will automatically drop roles and revoke grants that are not defined in the control layer.",
            key="enable_auto_revoke_toggle",
        )

        self.status.render(enable_auto_revoke)
        
        if enable_auto_revoke:
            self.actions.render()

